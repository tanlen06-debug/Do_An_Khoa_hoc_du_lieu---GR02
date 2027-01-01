"""Dashboard Demo GR02 — DataCo Smart Supply Chain (Tiếng Việt).

Chạy từ thư mục gốc repository:
    streamlit run app/app.py

Chỉ phục vụ phân tích EDA hồi cứu, xem kết quả đánh giá độc lập, xếp hạng Top-K
và mô phỏng dự đoán từng đơn hàng (không huấn luyện lại mô hình trong app).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP_DIR = Path(__file__).resolve().parent
for _p in (ROOT, APP_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import joblib
import numpy as np
import pandas as pd
import streamlit as st

from dashboard_utils import (
    BASELINE_FEATURES,
    eda_by_group,
    eda_by_month,
    eda_by_sla_cutoff,
    eda_kpis,
    frozen_test_rows,
    prepare_eda_data,
    rank_top_k,
    scoring_features,
    sha256_file,
    validate_experiment_metadata,
)

PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "reports" / "tables"
FIGURES = ROOT / "reports" / "figures"
MODELS = ROOT / "models"

MODEL_READY = PROCESSED / "orders_model_ready.csv"
CHAMPION_MODEL = MODELS / "champion.joblib"
EXPERIMENT_METADATA = PROCESSED / "experiment_metadata.json"
SPLIT_METADATA = PROCESSED / "split_metadata.json"
SPLIT_MANIFEST = PROCESSED / "split_manifest.csv"
WHITELIST = PROCESSED / "feature_whitelist.json"

MODEL_DISPLAY = {
    "dummy": "Dummy (Prior)",
    "lr": "Logistic Regression",
    "rf": "Random Forest",
    "mlp": "MLP (Mạng nơ-ron)",
}

st.set_page_config(page_title="GR02 | Dự đoán giao hàng trễ DataCo", layout="wide")
st.title("Phân tích đơn hàng & Dự đoán nguy cơ giao hàng trễ")
st.caption("Nhóm GR02 · Dữ liệu DataCo Smart Supply Chain (01/2015–01/2018) · Mốc dự báo: thời điểm đặt đơn (t₀)")


@st.cache_data(show_spinner=False)
def read_model_ready(path: str, stamp: int) -> pd.DataFrame:
    del stamp
    return prepare_eda_data(pd.read_csv(path, dtype={"order_id": "string"}))


@st.cache_data(show_spinner=False)
def read_csv_cached(path: str, stamp: int) -> pd.DataFrame:
    del stamp
    return pd.read_csv(path)


@st.cache_data(show_spinner=False)
def read_json_cached(path: str, stamp: int):
    del stamp
    return json.loads(Path(path).read_text(encoding="utf-8"))


@st.cache_data(show_spinner=False)
def hash_file_cached(path: str, stamp: int) -> str:
    del stamp
    return sha256_file(Path(path))


@st.cache_resource(show_spinner=False)
def load_model(path: str, stamp: int):
    del stamp
    return joblib.load(path)


def render_eda(df: pd.DataFrame | None) -> None:
    st.subheader("Phân tích khám phá dữ liệu (EDA hồi cứu)")
    if df is None:
        st.warning("Chưa có `data/processed/orders_model_ready.csv`. Hãy chạy `python src/pipeline_dataco.py`.")
        return

    months = sorted(df["order_ym"].dropna().astype(str).unique().tolist())
    markets = sorted(df["market"].dropna().unique().tolist())
    modes = sorted(df["shipping_mode"].dropna().unique().tolist())

    c_f1, c_f2, c_f3 = st.columns([2, 1.5, 1.5])
    with c_f1:
        month_range = st.select_slider(
            "Khoảng tháng đặt đơn", options=months, value=(months[0], months[-1])
        )
    with c_f2:
        sel_markets = st.multiselect("Thị trường (để trống = tất cả)", markets)
    with c_f3:
        sel_modes = st.multiselect("Phương thức vận chuyển", modes)

    filtered = df.loc[df["order_ym"].between(*month_range)].copy()
    if sel_markets:
        filtered = filtered.loc[filtered["market"].isin(sel_markets)]
    if sel_modes:
        filtered = filtered.loc[filtered["shipping_mode"].isin(sel_modes)]
    if filtered.empty:
        st.info("Không có đơn hàng nào khớp bộ lọc.")
        return

    kpis = eda_kpis(filtered)
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Đơn hàng hợp lệ", f"{kpis['orders']:,}")
    m2.metric("Đơn giao trễ", f"{kpis['late']:,}")
    m3.metric("Đơn đúng hạn", f"{kpis['on_time']:,}")
    m4.metric("Tỷ lệ giao trễ", f"{kpis['late_rate']:.2%}")

    st.markdown("#### 1. Xu hướng theo tháng")
    monthly = eda_by_month(filtered)
    l, r = st.columns(2)
    with l:
        st.line_chart(monthly.set_index("order_ym")["orders"].rename("Số đơn"))
    with r:
        st.line_chart((monthly.set_index("order_ym")["late_rate"] * 100).rename("Tỷ lệ trễ (%)"))

    st.markdown("#### 2. Tương tác Shipping Mode × mốc giờ 12:00 (Phát hiện cốt lõi)")
    sla = eda_by_sla_cutoff(filtered)
    pivot_sla = sla.pivot(index="shipping_mode", columns="is_afternoon_label", values="late_rate") * 100
    st.bar_chart(pivot_sla)
    st.dataframe(sla.assign(late_rate=lambda d: (d["late_rate"] * 100).round(2)),
                 hide_index=True, use_container_width=True)

    st.markdown("#### 3. Tỷ lệ giao trễ theo Thị trường & Khu vực")
    c_a, c_b = st.columns(2)
    with c_a:
        by_market = eda_by_group(filtered, "market")
        st.bar_chart((by_market.set_index("market")["late_rate"] * 100).rename("Tỷ lệ trễ (%)"))
    with c_b:
        by_region = eda_by_group(filtered, "order_region", min_orders=30).head(12)
        if not by_region.empty:
            st.bar_chart((by_region.set_index("order_region")["late_rate"] * 100).rename("Tỷ lệ trễ (%)"))

    st.download_button(
        "Tải bảng thống kê theo tháng (CSV)",
        monthly.to_csv(index=False).encode("utf-8-sig"),
        "gr02_dataco_eda_monthly.csv",
        mime="text/csv",
    )


def render_evaluation() -> None:
    st.subheader("Kết quả đánh giá 4 mô hình trên Frozen Test")
    metrics_path = TABLES / "model_metrics.csv"
    bayes_path = TABLES / "bayes_limit.csv"
    ablation_path = TABLES / "ablation_metrics.csv"
    if not metrics_path.exists():
        st.warning("Chưa có bảng `reports/tables/model_metrics.csv`. Hãy chạy `python src/pipeline_dataco.py`.")
        return

    mdf = read_csv_cached(str(metrics_path), metrics_path.stat().st_mtime_ns)
    show = mdf[[
        "label", "threshold_val", "ROC_AUC", "AP", "log_loss", "brier_score",
        "ECE", "accuracy", "balanced_accuracy", "precision", "recall", "f1", "mcc"
    ]].copy()
    show.columns = [
        "Mô hình", "Ngưỡng (Val)", "ROC-AUC", "AP", "Log-Loss", "Brier",
        "ECE", "Accuracy", "Bal. Acc", "Precision", "Recall", "F1", "MCC"
    ]
    st.dataframe(show.style.format({c: "{:.4f}" for c in show.columns[1:]}), hide_index=True, use_container_width=True)

    if bayes_path.exists():
        bdf = read_csv_cached(str(bayes_path), bayes_path.stat().st_mtime_ns)
        b = bdf.iloc[0]
        st.info(
            f"**Mốc tham chiếu ước lượng (từ xác suất có điều kiện tập Train `shipping_mode × afternoon`, τ=0,50):** "
            f"ROC-AUC = **{b['ROC_AUC']:.4f}**, AP = **{b['AP']:.4f}**, "
            f"Log-Loss = **{b['log_loss']:.4f}**, Brier = **{b['brier_score']:.4f}**, "
            f"Accuracy = **{b['accuracy']:.4f}**, F1 = **{b['f1']:.4f}**, MCC = **{b['mcc']:.4f}**."
        )

    cols_img = [
        ("roc_pr_curves_test.png", "Đường cong ROC và Precision–Recall"),
        ("calibration_curve_test.png", "Đường cong hiệu chuẩn xác suất (Calibration)"),
        ("confusion_matrices_test.png", "Ma trận nhầm lẫn của 4 mô hình"),
        ("model_comparison_test.png", "So sánh tổng hợp các chỉ số"),
    ]
    for i in range(0, len(cols_img), 2):
        c1, c2 = st.columns(2)
        for col, (fname, caption) in zip((c1, c2), cols_img[i:i+2]):
            fpath = FIGURES / fname
            if fpath.exists():
                col.image(str(fpath), caption=caption, use_container_width=True)

    if ablation_path.exists():
        with st.expander("Xem bảng thí nghiệm đối chứng (Ablation Study)"):
            adf = read_csv_cached(str(ablation_path), ablation_path.stat().st_mtime_ns)
            st.dataframe(adf[["experiment", "ROC_AUC", "AP", "log_loss", "brier_score", "accuracy", "f1", "mcc"]],
                         hide_index=True, use_container_width=True)


def render_scoring(df: pd.DataFrame | None) -> None:
    st.subheader("Xếp hạng ưu tiên Top-K (Frozen Test hoặc CSV mới)")
    needed = [CHAMPION_MODEL, EXPERIMENT_METADATA, SPLIT_METADATA, WHITELIST, MODEL_READY, SPLIT_MANIFEST]
    missing = [str(p.relative_to(ROOT)) for p in needed if not p.is_file()]
    if missing or df is None:
        st.warning(f"Thiếu artifact để chấm điểm: {', '.join(missing)}")
        return

    metadata = read_json_cached(str(EXPERIMENT_METADATA), EXPERIMENT_METADATA.stat().st_mtime_ns)
    split_meta = read_json_cached(str(SPLIT_METADATA), SPLIT_METADATA.stat().st_mtime_ns)
    whitelist = read_json_cached(str(WHITELIST), WHITELIST.stat().st_mtime_ns)
    dataset_hash = hash_file_cached(str(MODEL_READY), MODEL_READY.stat().st_mtime_ns)
    champion, threshold = validate_experiment_metadata(metadata, split_meta, whitelist, dataset_hash)

    st.success(
        f"Đã xác thực Champion: **{MODEL_DISPLAY.get(champion, champion)}** · "
        f"`split_id={metadata['split_id']}` · ngưỡng Validation `τ = {threshold:.2f}`"
    )

    mode_test = "Tập Frozen Test (demo hồi cứu)"
    mode_csv = "Tải file CSV mới (17 đặc trưng t₀)"
    choice = st.radio("Nguồn dữ liệu đầu vào", [mode_test, mode_csv], horizontal=True)
    if choice == mode_test:
        manifest = read_csv_cached(str(SPLIT_MANIFEST), SPLIT_MANIFEST.stat().st_mtime_ns)
        manifest["order_id"] = manifest["order_id"].astype("string")
        orders = frozen_test_rows(df, manifest, metadata.get("test_n"))
    else:
        up = st.file_uploader("Tải CSV có `order_id` và đủ 17 đặc trưng hợp lệ", type=["csv"])
        if up is None:
            st.info("Vui lòng chọn file CSV.")
            return
        orders = pd.read_csv(up, dtype={"order_id": "string"})

    try:
        x = scoring_features(orders, whitelist)
        model = load_model(str(CHAMPION_MODEL), CHAMPION_MODEL.stat().st_mtime_ns)
        classes = np.asarray(model.classes_)
        pos_idx = int(np.flatnonzero(classes == 1)[0])
        prob = np.asarray(model.predict_proba(x))[:, pos_idx]
    except Exception as exc:
        st.error(f"Lỗi chấm điểm: {exc}")
        return

    k = 1 if len(orders) == 1 else st.slider(
        "Số đơn ưu tiên kiểm tra (K)", min_value=1, max_value=len(orders), value=min(200, len(orders))
    )
    ranked = rank_top_k(orders, prob, threshold, k)
    a, b, c = st.columns(3)
    a.metric("Tổng đơn chấm điểm", f"{len(orders):,}")
    b.metric("Số đơn Top-K hiển thị", f"{len(ranked):,}")
    c.metric("Đơn ≥ ngưỡng cảnh báo trong Top-K", f"{ranked['risk_probability'].ge(threshold).sum():,}")
    st.dataframe(ranked, hide_index=True, use_container_width=True)
    st.download_button(
        "Tải danh sách Top-K (CSV)",
        ranked.to_csv(index=False).encode("utf-8-sig"),
        "gr02_dataco_topk.csv",
        mime="text/csv",
    )


def render_simulator(df: pd.DataFrame | None) -> None:
    st.subheader("Mô phỏng dự đoán rủi ro cho 1 đơn hàng mới (Demo bảo vệ)")
    if not (EXPERIMENT_METADATA.is_file() and MODELS.is_dir()) or df is None:
        st.warning("Chưa đủ mô hình hoặc dữ liệu tham chiếu để chạy mô phỏng.")
        return

    metadata = read_json_cached(str(EXPERIMENT_METADATA), EXPERIMENT_METADATA.stat().st_mtime_ns)
    thresholds = metadata["thresholds_from_val"]

    with st.form("single_order_form"):
        c1, c2, c3 = st.columns(3)
        with c1:
            shipping_mode = st.selectbox("Shipping Mode", sorted(df["shipping_mode"].unique()))
            order_hour = st.slider("Giờ đặt đơn (0–23h)", 0, 23, 14)
            order_month = st.slider("Tháng đặt đơn", 1, 12, 10)
            order_weekday = st.selectbox(
                "Thứ trong tuần", list(range(7)),
                format_func=lambda i: ["Thứ 2", "Thứ 3", "Thứ 4", "Thứ 5", "Thứ 6", "Thứ 7", "CN"][i]
            )
            payment_type = st.selectbox("Hình thức thanh toán", sorted(df["payment_type"].unique()))
        with c2:
            customer_segment = st.selectbox("Phân khúc KH", sorted(df["customer_segment"].unique()))
            market = st.selectbox("Thị trường", sorted(df["market"].unique()))
            order_region = st.selectbox("Khu vực giao hàng", sorted(df["order_region"].unique()))
            primary_department = st.selectbox("Ngành hàng chính", sorted(df["primary_department"].unique()))
        with c3:
            n_items = st.number_input("Số dòng sản phẩm", 1, 10, 2)
            total_quantity = st.number_input("Tổng số lượng", 1, 30, 3)
            avg_unit_price = st.number_input("Đơn giá trung bình (USD)", 1.0, 2000.0, 120.0)
            avg_discount_rate = st.slider("Tỷ lệ chiết khấu TB", 0.0, 0.3, 0.05, 0.01)
            n_categories = st.number_input("Số danh mục trong đơn", 1, 5, 1)
        submitted = st.form_submit_button("Dự đoán nguy cơ giao trễ")

    if submitted:
        total_sales = float(avg_unit_price * total_quantity)
        total_discount = float(total_sales * avg_discount_rate)
        row = pd.DataFrame([{
            "order_id": "DEMO-001",
            "order_month": order_month,
            "order_weekday": order_weekday,
            "order_hour": order_hour,
            "n_items": n_items,
            "total_quantity": total_quantity,
            "total_sales": total_sales,
            "total_order_value": max(0.0, total_sales - total_discount),
            "total_discount": total_discount,
            "avg_discount_rate": avg_discount_rate,
            "avg_unit_price": avg_unit_price,
            "n_categories": n_categories,
            "shipping_mode": shipping_mode,
            "payment_type": payment_type,
            "customer_segment": customer_segment,
            "market": market,
            "order_region": order_region,
            "primary_department": primary_department,
        }])
        x = scoring_features(row, BASELINE_FEATURES)
        model_paths = {
            "dummy": MODELS / "dummy_truc_chi.joblib",
            "lr": MODELS / "logistic_regression.joblib",
            "rf": MODELS / "ngoc_lan_random_forest.joblib",
            "mlp": MODELS / "tan_len_mlp.joblib",
        }
        out_rows = []
        for m, path in model_paths.items():
            if not path.is_file():
                continue
            mdl = load_model(str(path), path.stat().st_mtime_ns)
            pos_idx = int(np.flatnonzero(np.asarray(mdl.classes_) == 1)[0])
            p = float(mdl.predict_proba(x)[0, pos_idx])
            tau = float(thresholds[m])
            out_rows.append({
                "Mô hình": MODEL_DISPLAY[m],
                "Xác suất trễ": f"{p:.2%}",
                "Ngưỡng Validation": f"{tau:.2f}",
                "Kết luận": "Cảnh báo giao trễ" if p >= tau else "Dự kiến đúng hạn",
            })
        st.table(pd.DataFrame(out_rows))
        st.caption("Lưu ý: Đây là mô phỏng hồi cứu dựa trên dữ liệu lịch sử DataCo; không thay thế quyết định vận hành thực tế.")


data = (
    read_model_ready(str(MODEL_READY), MODEL_READY.stat().st_mtime_ns)
    if MODEL_READY.is_file()
    else None
)
tab_eda, tab_eval, tab_topk, tab_sim = st.tabs([
    "📊 Phân tích EDA",
    "📈 Đánh giá 4 mô hình",
    "🎯 Xếp hạng Top-K",
    "🧪 Mô phỏng 1 đơn hàng",
])
with tab_eda:
    render_eda(data)
with tab_eval:
    render_evaluation()
with tab_topk:
    render_scoring(data)
with tab_sim:
    render_simulator(data)
