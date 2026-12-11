"""Pure, testable helpers for GR02 Streamlit dashboard (no model training)."""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

# The approved five-feature baseline in src/experiment.py (Ch3/Ch4 contract).
BASELINE_FEATURES = [
    "purchase_month_number", "purchase_weekday", "purchase_hour",
    "approval_delay_hours", "customer_state",
]
NUMERIC_FEATURES = BASELINE_FEATURES[:4]
MODEL_OWNERS = {"rf": "Ngọc Lan", "mlp": "Tấn Lên", "dummy": "Trúc Chi"}
# Keep the existing category for frozen-test scoring.
UNKNOWN_CUSTOMER_STATE = "Không rõ"


def sha256_file(path: Path) -> str:
    sha = hashlib.sha256()
    with Path(path).open("rb") as source:
        for part in iter(lambda: source.read(1024 * 1024), b""):
            sha.update(part)
    return sha.hexdigest()


def prepare_eda_data(source: pd.DataFrame) -> pd.DataFrame:
    """Use labeled, one-order-per-row Ch3 data only for historical EDA."""
    required = {"order_id", "is_late", "order_purchase_timestamp", "customer_state"}
    missing = sorted(required - set(source.columns))
    if missing:
        raise ValueError(f"EDA data is missing required columns {missing}")
    df = source.copy()
    if df["order_id"].isna().any() or not df["order_id"].is_unique:
        raise ValueError("EDA data requires a unique, non-missing order_id for each row")
    label = pd.to_numeric(df["is_late"], errors="coerce")
    if label.isna().any() or not label.isin([0, 1]).all():
        raise ValueError("is_late must contain a binary label (0 or 1) for every order")
    df["is_late"] = label.astype(int)
    df["purchase_datetime"] = pd.to_datetime(
        df["order_purchase_timestamp"], errors="coerce"
    )
    if df["purchase_datetime"].notna().sum() == 0:
        raise ValueError("Monthly analysis requires at least one valid purchase timestamp")
    df["purchase_month"] = df["purchase_datetime"].dt.to_period("M").astype("string")
    df["customer_state"] = df["customer_state"].astype("string").fillna(UNKNOWN_CUSTOMER_STATE)
    if "total_price" in df.columns:
        df["total_price"] = pd.to_numeric(df["total_price"], errors="coerce")
    return df


def eda_kpis(df: pd.DataFrame) -> dict:
    n = len(df)
    late = int(df["is_late"].sum())
    return {"orders": n, "late": late, "late_rate": late / n if n else 0.0}


def eda_by_month(df: pd.DataFrame) -> pd.DataFrame:
    monthly = (
        df.dropna(subset=["purchase_month"])
        .groupby("purchase_month", as_index=False)
        .agg(orders=("order_id", "nunique"), late_orders=("is_late", "sum"))
        .sort_values("purchase_month")
    )
    monthly["late_rate"] = monthly["late_orders"] / monthly["orders"]
    return monthly


def eda_by_state(df: pd.DataFrame, min_orders: int = 30) -> pd.DataFrame:
    by_state = (
        df.groupby("customer_state", as_index=False)
        .agg(orders=("order_id", "nunique"), late_orders=("is_late", "sum"))
    )
    by_state = by_state.loc[by_state["orders"] >= min_orders].copy()
    by_state["late_rate"] = by_state["late_orders"] / by_state["orders"]
    return by_state.sort_values(["orders", "customer_state"], ascending=[False, True])


def eda_by_value(df: pd.DataFrame) -> pd.DataFrame:
    if "total_price" not in df.columns:
        return pd.DataFrame(columns=["value_group", "orders", "late_orders", "late_rate"])
    valid = df.loc[df["total_price"].notna()].copy()
    valid["value_group"] = pd.cut(
        valid["total_price"],
        [-np.inf, 50, 100, 200, 500, np.inf],
        labels=["≤50", "50–100", "100–200", "200–500", ">500"],
        right=True,
    )
    grouped = (
        valid.groupby("value_group", observed=True, as_index=False)
        .agg(orders=("order_id", "nunique"), late_orders=("is_late", "sum"))
    )
    grouped["late_rate"] = grouped["late_orders"] / grouped["orders"]
    return grouped


def validate_experiment_metadata(
    metadata: dict, split_metadata: dict, whitelist: list[str], dataset_sha256: str
) -> tuple[str, float]:
    """Reject incompatible champions/splits rather than silently guessing settings."""
    champion = metadata.get("champion")
    if champion not in {"rf", "mlp"}:
        raise ValueError("Champion must be an RF or MLP model selected on the validation set")
    if metadata.get("prediction_time") != "order_approved_at":
        raise ValueError("Prediction time must be order_approved_at")
    if whitelist != BASELINE_FEATURES or metadata.get("features") != whitelist:
        raise ValueError("The feature whitelist and model metadata do not match")
    if metadata.get("model_owners", {}).get(champion) != MODEL_OWNERS[champion]:
        raise ValueError("Could not verify who trained the champion model")
    if not split_metadata.get("split_id") or metadata.get("split_id") != split_metadata["split_id"]:
        raise ValueError("The champion model's split_id does not match the frozen split")
    if split_metadata.get("csv_sha256") != dataset_sha256:
        raise ValueError("The model-ready dataset's SHA256 does not match the frozen split")
    if metadata.get("split_metadata", {}).get("csv_sha256") != dataset_sha256:
        raise ValueError("The dataset's SHA256 does not match experiment_metadata.json")
    # Chapter 4 used forsen_threshold in earlier exports.
    threshold = metadata.get("chosen_threshold", metadata.get("forsen_threshold"))
    from_validation = metadata.get("thresholds_from_val", {}).get(champion)
    try:
        threshold = float(threshold)
        from_validation = float(from_validation)
    except (TypeError, ValueError) as exc:
        raise ValueError("The champion model's threshold from the validation set is missing") from exc
    if not (np.isfinite(threshold) and 0 <= threshold <= 1 and
            np.isclose(threshold, from_validation, atol=1e-12)):
        raise ValueError("The champion model's threshold must match the threshold from the validation set")
    return champion, threshold


def frozen_test_rows(df: pd.DataFrame, manifest: pd.DataFrame, test_n: int | None) -> pd.DataFrame:
    required = {"order_id", "split"}
    if not required.issubset(manifest.columns):
        raise ValueError("split_manifest.csv is missing order_id or split")
    if manifest["order_id"].isna().any() or manifest["order_id"].duplicated().any():
        raise ValueError("split_manifest.csv contains missing or duplicate order_id values")
    selected = manifest.loc[manifest["split"] == "test", "order_id"].astype(str)
    if selected.empty or (test_n is not None and len(selected) != int(test_n)):
        raise ValueError("The number of test orders does not match the metadata")
    available = df.set_index(df["order_id"].astype(str), drop=False)
    missing = selected.loc[~selected.isin(available.index)]
    if len(missing):
        raise ValueError(f"The EDA data is missing {len(missing)} test orders")
    return available.loc[selected.to_list()].reset_index(drop=True)


def scoring_features(source: pd.DataFrame, whitelist: list[str]) -> pd.DataFrame:
    """Select ONLY approved t0 columns; labels and later timestamps never enter X."""
    required = ["order_id", *whitelist]
    missing = [col for col in required if col not in source.columns]
    if missing:
        raise ValueError(f"Scoring data is missing required columns {missing}")
    if source.empty or source["order_id"].isna().any() or not source["order_id"].is_unique:
        raise ValueError("Scoring requires at least one order and a unique, non-missing order_id for each row")
    if whitelist != BASELINE_FEATURES:
        raise ValueError("Only the five approved baseline features are supported")
    x = source.loc[:, whitelist].copy()
    for name in NUMERIC_FEATURES:
        original = x[name]
        cleaned = pd.to_numeric(original, errors="coerce")
        if (original.notna() & cleaned.isna()).any():
            raise ValueError(f"{name} contains non-numeric values")
        if np.isinf(cleaned.dropna().to_numpy(dtype=float)).any():
            raise ValueError(f"{name} contains infinite values")
        x[name] = cleaned
    for col, lower, upper in [
        ("purchase_month_number", 1, 12),
        ("purchase_weekday", 0, 6),
        ("purchase_hour", 0, 23),
    ]:
        if x[col].dropna().lt(lower).any() or x[col].dropna().gt(upper).any():
            raise ValueError(f"{col} contains values outside [{lower}, {upper}]")
    if x["approval_delay_hours"].dropna().lt(0).any():
        raise ValueError("approval_delay_hours must be non-negative")
    state = x["customer_state"].astype("string")
    state = state.mask(state.str.strip().eq(""))
    # The fitted categorical imputer expects NumPy NaN as its missing marker.
    x["customer_state"] = state.to_numpy(dtype=object, na_value=np.nan)
    if x.isna().all(axis=1).any():
        raise ValueError("Each order must have at least one valid feature value")
    return x


def rank_top_k(
    source: pd.DataFrame, probabilities: np.ndarray, threshold: float, k: int
) -> pd.DataFrame:
    """Operational Top-K ranking, with no y_true/label in the output."""
    score = np.asarray(probabilities, dtype=float).ravel()
    if len(score) != len(source) or not len(score):
        raise ValueError("The number of probabilities does not match the number of orders")
    if not np.isfinite(score).all() or ((score < 0) | (score > 1)).any():
        raise ValueError("Probabilities must be finite and within [0, 1]")
    if not 1 <= int(k) <= len(score):
        raise ValueError("K must be between 1 and the number of scored orders")
    ranking = pd.DataFrame({
        "order_id": source["order_id"].astype(str).to_numpy(),
        "risk_probability": score,
    })
    ranking = ranking.sort_values(
        ["risk_probability", "order_id"], ascending=[False, True], kind="stable"
    ).head(int(k)).reset_index(drop=True)
    ranking.insert(0, "rank", np.arange(1, len(ranking) + 1))
    ranking["warning"] = np.where(
        ranking["risk_probability"] >= threshold, "Late delivery alert", "Below threshold"
    )
    return ranking
