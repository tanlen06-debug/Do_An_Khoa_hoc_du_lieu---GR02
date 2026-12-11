"""GR02 Olist Dashboard: retrospective EDA and read-only champion Top-K scoring.

Run from repository root: streamlit run app/app.py
No training, threshold tuning or Test label evaluation takes place here.
"""
from __future__ import annotations

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from dashboard_utils import (
    BASELINE_FEATURES,
    UNKNOWN_CUSTOMER_STATE,
    eda_by_month,
    eda_by_state,
    eda_by_value,
    eda_kpis,
    frozen_test_rows,
    prepare_eda_data,
    rank_top_k,
    scoring_features,
    sha256_file,
    validate_experiment_metadata,
)

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
MODEL_READY = PROCESSED / "orders_model_ready.csv"
CHAMPION_MODEL = ROOT / "models" / "champion.joblib"
EXPERIMENT_METADATA = PROCESSED / "experiment_metadata.json"
SPLIT_METADATA = PROCESSED / "split_metadata.json"
SPLIT_MANIFEST = PROCESSED / "split_manifest.csv"
WHITELIST = PROCESSED / "feature_whitelist.json"
EDA_COLUMN_LABELS = {
    "purchase_month": "Purchase month",
    "customer_state": "Customer state",
    "value_group": "Order value (BRL)",
    "orders": "Orders",
    "late_orders": "Late deliveries",
    "late_rate": "Late delivery rate",
}
RANKING_COLUMN_LABELS = {
    "rank": "Rank",
    "order_id": "Order ID",
    "risk_probability": "Late delivery probability",
    "warning": "Alert status",
}

st.set_page_config(page_title="GR02 | Late Delivery Risk", layout="wide")
st.title("Order Analysis and Late Delivery Risk")
st.caption("Olist Brazil 2016–2018 · Retrospective study at order approval · Group 02")


@st.cache_data(show_spinner=False)
def read_model_ready(path: str, stamp: int) -> pd.DataFrame:
    del stamp
    return prepare_eda_data(pd.read_csv(path, dtype={"order_id": "string"}))


@st.cache_data(show_spinner=False)
def read_manifest(path: str, stamp: int) -> pd.DataFrame:
    del stamp
    return pd.read_csv(path, dtype={"order_id": "string"})


@st.cache_data(show_spinner=False)
def read_json(path: str, stamp: int):
    del stamp
    return json.loads(Path(path).read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def hash_dataset(path: str, stamp: int) -> str:
    del stamp
    return sha256_file(Path(path))


@st.cache_resource(show_spinner=False)
def load_champion(path: str, stamp: int):
    del stamp
    # Load ONLY trusted team-generated local joblib (pickle is unsafe for untrusted files).
    return joblib.load(path)


def cached_json(path: Path):
    return read_json(str(path), path.stat().st_mtime_ns)


def render_eda(df: pd.DataFrame | None) -> None:
    st.subheader("Exploratory Data Analysis")
    if df is None:
        st.warning(
            "The Chapter 3 dataset (data/processed/orders_model_ready.csv) is missing. "
            "Run notebook 03 or obtain the dataset from the team."
        )
        return
    st.caption("The analysis covers labeled orders in the model-ready dataset, with one row per order.")
    months = sorted(df["purchase_month"].dropna().astype(str).unique().tolist())
    states = sorted(df["customer_state"].dropna().unique().tolist())
    left, right = st.columns(2)
    with left:
        if len(months) >= 2:
            month_range = st.select_slider("Purchase month range", options=months,
                                           value=(months[0], months[-1]))
        else:
            month_range = (months[0], months[0]) if months else None
    with right:
        selected_states = st.multiselect(
            "Customer states (leave blank for all)", states,
            format_func=lambda state: "Unknown" if state == UNKNOWN_CUSTOMER_STATE else state,
        )
    filtered = df.copy()
    if month_range:
        filtered = filtered.loc[
            filtered["purchase_month"].notna()
            & filtered["purchase_month"].between(*month_range)
        ]
    if selected_states:
        filtered = filtered.loc[filtered["customer_state"].isin(selected_states)]
    if filtered.empty:
        st.info("No orders match the selected filters.")
        return
    kpis = eda_kpis(filtered)
    c1, c2, c3 = st.columns(3)
    c1.metric("Labeled orders", f"{kpis['orders']:,}")
    c2.metric("Late deliveries", f"{kpis['late']:,}")
    c3.metric("Late delivery rate", f"{kpis['late_rate']:.2%}")

    monthly = eda_by_month(filtered)
    if not monthly.empty:
        st.markdown("#### Orders and late delivery rate by month")
        monthly_chart = monthly.set_index("purchase_month").rename_axis("Purchase month")
        l, r = st.columns(2)
        with l:
            st.line_chart(monthly_chart["orders"].rename("Orders"))
        with r:
            st.line_chart((monthly_chart["late_rate"] * 100).rename("Late delivery rate (%)"))
        with st.expander("View monthly figures"):
            st.dataframe(monthly, column_config=EDA_COLUMN_LABELS, hide_index=True, use_container_width=True)

    state_data = eda_by_state(filtered, min_orders=30)
    st.markdown("#### Late delivery rate by customer state")
    if state_data.empty:
        st.info("No customer state has at least 30 orders under the selected filters.")
    else:
        shown = state_data.head(15).sort_values("late_rate", ascending=False).replace({
            "customer_state": {UNKNOWN_CUSTOMER_STATE: "Unknown"},
        })
        state_rates = shown.set_index("customer_state")["late_rate"].rename_axis("Customer state") * 100
        st.bar_chart(state_rates.rename("Late delivery rate (%)"))
        st.dataframe(shown, column_config=EDA_COLUMN_LABELS, hide_index=True, use_container_width=True)
        st.caption("States need at least 30 orders to appear. Differences in rates do not establish causation.")

    by_value = eda_by_value(filtered)
    if not by_value.empty:
        st.markdown("#### Late delivery rate by order value (BRL)")
        value_rates = by_value.set_index("value_group")["late_rate"].rename_axis("Order value (BRL)") * 100
        st.bar_chart(value_rates.rename("Late delivery rate (%)"))
        with st.expander("View figures by order value"):
            st.dataframe(by_value, column_config=EDA_COLUMN_LABELS, hide_index=True, use_container_width=True)
    st.download_button("Download monthly summary (CSV)",
                       monthly.to_csv(index=False).encode("utf-8-sig"),
                       "gr02_eda_monthly.csv", mime="text/csv")


def render_scoring(df: pd.DataFrame | None) -> None:
    st.subheader("Late Delivery Risk and Top-K Prioritization")
    st.caption("Scoring uses the champion model and threshold selected on the validation set.")
    needed = [CHAMPION_MODEL, EXPERIMENT_METADATA, SPLIT_METADATA, WHITELIST,
              MODEL_READY, SPLIT_MANIFEST]
    missing = [str(p.relative_to(ROOT)) for p in needed if not p.is_file()]
    if missing:
        st.warning(f"Scoring requires these missing Chapter 3 or 4 artifacts ({', '.join(missing)}).")
        return
    if df is None:
        st.warning("The Chapter 3 dataset could not be loaded to verify the champion model.")
        return
    try:
        metadata = cached_json(EXPERIMENT_METADATA)
        split_meta = cached_json(SPLIT_METADATA)
        whitelist = cached_json(WHITELIST)
        if not isinstance(whitelist, list):
            raise ValueError("feature_whitelist.json must contain a JSON array")
        dataset_hash = hash_dataset(str(MODEL_READY), MODEL_READY.stat().st_mtime_ns)
        champion, threshold = validate_experiment_metadata(
            metadata, split_meta, whitelist, dataset_hash
        )
        if whitelist != BASELINE_FEATURES:
            raise ValueError("The feature list does not match the team's baseline")
    except PermissionError as exc:
        st.error(f"Could not verify the champion model ({exc}). Check read permissions for the account running Streamlit.")
        return
    except (OSError, ValueError, TypeError, KeyError) as exc:
        st.error(f"Could not verify the champion model ({exc}).")
        return
    st.success(f"Verified champion model {champion.upper()} and split ID {metadata['split_id']}.")
    st.caption(f"The fixed alert threshold from validation is {threshold:.3f}. "
               "Use K to set how many orders to prioritize based on operating capacity.")

    frozen_test = "Frozen test set (ranking demo)"
    mode = st.radio("Input source", [frozen_test, "New feature CSV (no labels required)"], horizontal=True)
    try:
        if mode == frozen_test:
            manifest = read_manifest(str(SPLIT_MANIFEST), SPLIT_MANIFEST.stat().st_mtime_ns)
            orders = frozen_test_rows(df, manifest, metadata.get("test_n"))
            st.info("Ranking uses features available at order approval. Test labels and metrics are excluded.")
        else:
            uploaded = st.file_uploader("CSV with order_id and the five approved features", type=["csv"])
            if uploaded is None:
                st.info("Upload a CSV with features available at order approval.")
                return
            orders = pd.read_csv(uploaded, dtype={"order_id": "string"})
            extra = [c for c in orders.columns if c not in {"order_id", *whitelist}]
            if extra:
                st.warning(f"Ignoring columns outside the approved feature list ({', '.join(extra[:10])}).")
        x = scoring_features(orders, whitelist)
    except (OSError, ValueError, KeyError) as exc:
        st.error(f"Invalid scoring data ({exc}).")
        return

    try:
        model = load_champion(str(CHAMPION_MODEL), CHAMPION_MODEL.stat().st_mtime_ns)
        classes = np.asarray(model.classes_)
        positive = np.flatnonzero(classes == 1)
        if len(positive) != 1:
            raise ValueError("The champion pipeline must contain exactly one positive class (is_late=1)")
        prob = np.asarray(model.predict_proba(x))[:, int(positive[0])]
    except (Exception,) as exc:
        st.error(f"Could not load the champion model or score orders ({type(exc).__name__}: {exc}).")
        return

    k = (1 if len(orders) == 1 else st.slider(
        "Number of orders to prioritize (K)", min_value=1, max_value=len(orders),
        value=min(100, len(orders)), step=1
    ))
    try:
        ranked = rank_top_k(orders, prob, threshold, k)
    except ValueError as exc:
        st.error(str(exc))
        return
    a, b, c = st.columns(3)
    a.metric("Orders scored", f"{len(orders):,}")
    b.metric("Prioritized orders", f"{len(ranked):,}")
    c.metric("Prioritized at or above threshold", f"{ranked['risk_probability'].ge(threshold).sum():,}")
    st.dataframe(ranked, column_config=RANKING_COLUMN_LABELS, hide_index=True, use_container_width=True)
    st.download_button("Download Top-K orders (CSV)",
                       ranked.to_csv(index=False).encode("utf-8-sig"),
                       "gr02_champion_topk.csv", mime="text/csv")
    st.caption("The model's risk estimates may be uncalibrated.")


try:
    data = read_model_ready(str(MODEL_READY), MODEL_READY.stat().st_mtime_ns) if MODEL_READY.is_file() else None
except (OSError, ValueError, pd.errors.ParserError) as exc:
    st.error(f"Could not read the model-ready dataset ({exc}).")
    data = None

eda_tab, scoring_tab = st.tabs(["📊 Historical Analysis (EDA)", "🎯 Risk Scoring & Top-K"])
with eda_tab:
    render_eda(data)
with scoring_tab:
    render_scoring(data)
st.caption("Academic prototype based on a retrospective simulation.")
