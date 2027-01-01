"""Pipeline hoàn chỉnh GR02 trên bộ dữ liệu DataCo Smart Supply Chain.

Thực thi tái lập từ đầu đến cuối:
  Ch3: Kiểm kê raw CSV -> kiểm tra nhất quán cấp Order Id -> làm sạch -> gộp cấp đơn
       -> xây dựng nhãn loại CANCELED/SUSPECTED_FRAUD -> EDA -> leakage audit
  Ch4: Temporal split (70/15/15) + Label Maturity -> huấn luyện & chọn siêu tham số
       cho 4 mô hình (Dummy, Logistic Regression, Random Forest, MLP) trên Train/Val
       -> chốt Champion và ngưỡng trên Validation
  Ch5: Đánh giá độc lập 4 mô hình trên Frozen Test (ROC-AUC, AP, Log-Loss, Brier,
       ECE/Calibration, Precision, Recall, F1, Balanced Accuracy, MCC, Accuracy,
       Specificity, Top-K, Bootstrap 95% CI, Bayes Limit, Ablation, Error Analysis)
       -> xuất bảng CSV và biểu đồ PNG độ phân giải cao.

Chạy từ thư mục gốc repository:
    .venv\\Scripts\\python.exe src/pipeline_dataco.py
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    auc,
    confusion_matrix,
    precision_recall_curve,
    roc_curve,
)
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from src.contracts import assert_unique_orders
from src.experiment import (
    CATEGORY_FEATURES,
    NUMERIC_FEATURES,
    PREDICTION_TIME,
    PROTOCOL_VERSION,
    SAFE_FEATURES,
    calibration_bins,
    choose_mcc_threshold_on_validation,
    choose_threshold_on_validation,
    classification_metrics,
    get_shared_splits,
    precision_recall_at_k,
)
from src.labels import DATACO_EXCLUDED_STATUSES, make_dataco_late_label

RAW_FILE = ROOT / "data" / "raw" / "DataCoSupplyChainDataset.csv"
DESC_FILE = ROOT / "data" / "raw" / "DescriptionDataCoSupplyChain.csv"
PROCESSED_DIR = ROOT / "data" / "processed"
MODELS_DIR = ROOT / "models"
TABLES_DIR = ROOT / "reports" / "tables"
FIGURES_DIR = ROOT / "reports" / "figures"

RANDOM_STATE = 42
MODEL_LABELS = {
    "dummy": "Dummy (Prior)",
    "lr": "Logistic Regression",
    "rf": "Random Forest",
    "mlp": "MLP",
}
MODEL_OWNERS = {
    "dummy": "Trúc Chi",
    "lr": "Nhóm GR02 (bổ sung Toán–ML)",
    "rf": "Ngọc Lan",
    "mlp": "Tấn Lên",
}
MODEL_COLORS = {
    "dummy": "#7f8c8d",
    "lr": "#2563eb",
    "rf": "#059669",
    "mlp": "#dc2626",
}

plt.rcParams.update({
    "figure.dpi": 150,
    "savefig.dpi": 150,
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
})
sns.set_style("whitegrid")


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def build_feature_registry() -> pd.DataFrame:
    """Bảng kiểm tra toàn bộ 53 cột gốc + biến suy xuất (Leakage Audit)."""
    rows = [
        ("order_month", "order date (DateOrders)", "Tại lúc đặt đơn (t0)", "numeric", "include", "Tháng đặt đơn (1–12)"),
        ("order_weekday", "order date (DateOrders)", "Tại lúc đặt đơn (t0)", "numeric", "include", "Thứ trong tuần (0=T2..6=CN)"),
        ("order_hour", "order date (DateOrders)", "Tại lúc đặt đơn (t0)", "numeric", "include", "Giờ đặt đơn (0–23); bắt được mốc cutoff 12:00"),
        ("n_items", "Gom Order Item Id", "Tại lúc đặt đơn (t0)", "numeric", "include", "Số dòng sản phẩm trong đơn"),
        ("total_quantity", "Gom Order Item Quantity", "Tại lúc đặt đơn (t0)", "numeric", "include", "Tổng số lượng sản phẩm"),
        ("total_sales", "Gom Sales", "Tại lúc đặt đơn (t0)", "numeric", "include", "Tổng doanh thu niêm yết của đơn (USD)"),
        ("total_order_value", "Gom Order Item Total", "Tại lúc đặt đơn (t0)", "numeric", "include", "Tổng giá trị sau chiết khấu (USD)"),
        ("total_discount", "Gom Order Item Discount", "Tại lúc đặt đơn (t0)", "numeric", "include", "Tổng tiền chiết khấu (USD)"),
        ("avg_discount_rate", "Gom Order Item Discount Rate", "Tại lúc đặt đơn (t0)", "numeric", "include", "Tỷ lệ chiết khấu trung bình"),
        ("avg_unit_price", "Gom Order Item Product Price", "Tại lúc đặt đơn (t0)", "numeric", "include", "Đơn giá sản phẩm trung bình (USD)"),
        ("n_categories", "Gom Category Name", "Tại lúc đặt đơn (t0)", "numeric", "include", "Số danh mục khác nhau trong đơn"),
        ("shipping_mode", "Shipping Mode", "Tại lúc đặt đơn (t0)", "categorical", "include", "Gói vận chuyển khách chọn khi thanh toán"),
        ("payment_type", "Type", "Tại lúc đặt đơn (t0)", "categorical", "include", "Phương thức thanh toán"),
        ("customer_segment", "Customer Segment", "Tại lúc đặt đơn (t0)", "categorical", "include", "Phân khúc khách hàng"),
        ("market", "Market", "Tại lúc đặt đơn (t0)", "categorical", "include", "Thị trường giao hàng (5 vùng)"),
        ("order_region", "Order Region", "Tại lúc đặt đơn (t0)", "categorical", "include", "Khu vực giao hàng (23 vùng)"),
        ("primary_department", "Gom Department Name (mode)", "Tại lúc đặt đơn (t0)", "categorical", "include", "Ngành hàng chính; kiểm chứng unseen categories ở Test"),
        ("Late_delivery_risk", "Raw CSV", "Hậu nghiệm", "target", "target", "Nhãn mục tiêu nhị phân (1=trễ, 0=đúng hạn)"),
        ("Delivery Status", "Raw CSV", "Hậu nghiệm", "categorical", "exclude_leakage", "Khớp 100% với nhãn Late_delivery_risk"),
        ("Days for shipping (real)", "Raw CSV", "Hậu nghiệm", "numeric", "exclude_leakage", "Số ngày giao thực tế — chỉ biết sau khi giao"),
        ("shipping date (DateOrders)", "Raw CSV", "Hậu nghiệm", "datetime", "exclude_for_maturity", "Chỉ dùng kiểm tra Label Maturity, cấm đưa vào X"),
        ("Order Status", "Raw CSV", "Hậu nghiệm", "categorical", "exclude_label_filter", "Chỉ dùng loại CANCELED/SUSPECTED_FRAUD khi gán nhãn"),
        ("Days for shipment (scheduled)", "Raw CSV", "Tại lúc đặt đơn (t0)", "numeric", "exclude_collinear", "Tương ứng 1-1 với Shipping Mode (0/1/2/4 ngày)"),
        ("Benefit per order / Order Profit Per Order / Order Item Profit Ratio", "Raw CSV", "Đối soát kế toán", "numeric", "exclude_needs_review", "Lợi nhuận đối soát sau đơn, loại thận trọng"),
        ("Product Description", "Raw CSV", "Không có dữ liệu", "empty", "exclude_missing", "Thiếu 100% (180.519/180.519 dòng)"),
        ("Order Zipcode", "Raw CSV", "Thiếu nặng", "numeric", "exclude_missing", "Thiếu 86,24% (155.679/180.519 dòng)"),
        ("Customer Email / Password / Fname / Lname / Street", "Raw CSV", "PII / ẩn danh", "pii", "exclude_pii", "Thông tin định danh/ẩn danh không mang tín hiệu"),
        ("Customer Id / Order Customer Id / Product Image / Product Status", "Raw CSV", "ID / URL / hằng số", "metadata", "exclude_id_const", "Khóa, đường dẫn ảnh hoặc hằng số (Product Status=0)"),
        ("Customer City / State / Zipcode / Country / Latitude / Longitude", "Raw CSV", "Địa lý cửa hàng/KH", "geo", "exclude_redundant", "Dùng Market và Order Region đại diện sạch hơn"),
        ("Order City / Order State / Order Country", "Raw CSV", "Địa lý đích", "geo", "exclude_high_card", "Cardinality cao (hơn 1.000 bang, 3.500 thành phố)"),
        ("Category Id / Department Id / Product Card Id / Product Name / Product Price / Sales per customer", "Raw CSV", "Trùng thông tin", "redundant", "exclude_redundant", "Đã đại diện bởi tổng hợp cấp đơn và primary_department"),
    ]
    return pd.DataFrame(rows, columns=["field", "source", "availability_time", "role_type", "decision", "reason"])


def make_preprocessor(numeric_cols: list[str], cat_cols: list[str]) -> ColumnTransformer:
    num_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    cat_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    return ColumnTransformer([
        ("num", num_pipe, numeric_cols),
        ("cat", cat_pipe, cat_cols),
    ])


def make_rf_preprocessor(numeric_cols: list[str], cat_cols: list[str]) -> ColumnTransformer:
    num_pipe = Pipeline([("imputer", SimpleImputer(strategy="median"))])
    cat_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("ohe", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    return ColumnTransformer([
        ("num", num_pipe, numeric_cols),
        ("cat", cat_pipe, cat_cols),
    ])


def bootstrap_test_ci(y_true: np.ndarray, y_score: np.ndarray, threshold: float,
                      n_boot: int = 1000, seed: int = RANDOM_STATE) -> dict:
    """Tính khoảng tin cậy 95% (percentile bootstrap) cho các chỉ số chính trên Test."""
    rng = np.random.default_rng(seed)
    n = len(y_true)
    keys = ["ROC_AUC", "AP", "log_loss", "brier_score", "accuracy", "balanced_accuracy", "precision", "recall", "f1", "mcc"]
    samples = {k: [] for k in keys}
    for _ in range(n_boot):
        idx = rng.integers(0, n, size=n)
        yb, sb = y_true[idx], y_score[idx]
        if len(np.unique(yb)) < 2:
            continue
        m = classification_metrics(yb, sb, threshold)
        for k in keys:
            samples[k].append(m[k])
    out = {}
    for k in keys:
        arr = np.asarray(samples[k], dtype=float)
        out[f"{k}_ci_low"] = float(np.percentile(arr, 2.5))
        out[f"{k}_ci_high"] = float(np.percentile(arr, 97.5))
    return out


def reset_old_outputs() -> None:
    """Xóa các bảng/hình/mô hình Olist cũ để tránh nhầm lẫn số liệu."""
    for folder in (PROCESSED_DIR, MODELS_DIR, TABLES_DIR, FIGURES_DIR):
        folder.mkdir(parents=True, exist_ok=True)
    for p in PROCESSED_DIR.iterdir():
        if p.name != ".gitkeep" and p.is_file():
            p.unlink()
    cleaned_dir = PROCESSED_DIR / "cleaned"
    if cleaned_dir.exists():
        for p in cleaned_dir.iterdir():
            p.unlink()
        cleaned_dir.rmdir()
    for p in MODELS_DIR.iterdir():
        if p.name != "README.md" and p.is_file():
            p.unlink()
    for p in TABLES_DIR.iterdir():
        if p.name != ".gitkeep" and p.is_file():
            p.unlink()
    for p in FIGURES_DIR.iterdir():
        if p.name != ".gitkeep" and p.is_file():
            p.unlink()


def step1_clean_and_audit() -> tuple[pd.DataFrame, pd.DataFrame, dict]:
    print("[1/5] Đọc và kiểm định DataCo raw CSV...")
    if not RAW_FILE.exists():
        raise FileNotFoundError(f"Không tìm thấy {RAW_FILE}")
    raw = pd.read_csv(RAW_FILE, encoding="latin1")
    raw_hash = sha256_file(RAW_FILE)

    # Raw profile
    prof_rows = []
    for c in raw.columns:
        prof_rows.append({
            "column": c,
            "dtype": str(raw[c].dtype),
            "n_rows": len(raw),
            "n_null": int(raw[c].isna().sum()),
            "null_pct": round(float(raw[c].isna().mean() * 100), 3),
            "n_unique": int(raw[c].nunique(dropna=True)),
            "sample_value": str(raw[c].dropna().iloc[0])[:60] if raw[c].notna().any() else "",
        })
    pd.DataFrame(prof_rows).to_csv(TABLES_DIR / "raw_column_profile.csv", index=False)

    # Data dictionary from DescriptionDataCoSupplyChain.csv
    if DESC_FILE.exists():
        desc = pd.read_csv(DESC_FILE, encoding="latin1")
        desc.to_csv(TABLES_DIR / "data_dictionary.csv", index=False)

    # Consistency check at Order Id grain
    check_cols = [
        "Late_delivery_risk", "Delivery Status", "Order Status", "Shipping Mode",
        "Days for shipment (scheduled)", "order date (DateOrders)",
        "shipping date (DateOrders)", "Order Region", "Order Country",
        "Market", "Customer Segment", "Type",
    ]
    grp = raw.groupby("Order Id")
    consistency = [
        {
            "column": col,
            "unique_orders": int(raw["Order Id"].nunique()),
            "orders_with_multiple_values": int((grp[col].nunique(dropna=False) > 1).sum()),
        }
        for col in check_cols
    ]
    pd.DataFrame(consistency).to_csv(TABLES_DIR / "order_consistency_audit.csv", index=False)
    assert all(r["orders_with_multiple_values"] == 0 for r in consistency), "Phát hiện xung đột cấp Order Id!"

    # Leakage verification: Delivery Status vs Late_delivery_risk
    ct_del = pd.crosstab(raw["Delivery Status"], raw["Late_delivery_risk"], margins=True)
    ct_del.to_csv(TABLES_DIR / "delivery_status_label_audit.csv")
    ct_ord = pd.crosstab(raw["Order Status"], raw["Late_delivery_risk"], margins=True)
    ct_ord.to_csv(TABLES_DIR / "order_status_label_audit.csv")

    # Source manifest
    pd.DataFrame([{
        "dataset": "DataCo Smart Supply Chain for Big Data Analysis",
        "source_kaggle": "https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis",
        "source_mendeley_doi": "10.17632/8gx2fvg2k6.5",
        "filename": RAW_FILE.name,
        "encoding": "latin1",
        "rows": len(raw),
        "columns": raw.shape[1],
        "unique_orders": int(raw["Order Id"].nunique()),
        "sha256": raw_hash,
    }]).to_csv(TABLES_DIR / "source_manifest.csv", index=False)

    # Parse timestamps and aggregate to Order Id level
    work = raw.copy()
    work["order_dt"] = pd.to_datetime(work["order date (DateOrders)"], errors="coerce")
    work["ship_dt"] = pd.to_datetime(work["shipping date (DateOrders)"], errors="coerce")
    work["Shipping Mode"] = work["Shipping Mode"].astype(str).str.strip()
    work["Department Name"] = work["Department Name"].astype(str).str.strip()
    work["Category Name"] = work["Category Name"].astype(str).str.strip()
    work["Order Region"] = work["Order Region"].astype(str).str.strip()
    work["Market"] = work["Market"].astype(str).str.strip()
    work["Customer Segment"] = work["Customer Segment"].astype(str).str.strip()
    work["Type"] = work["Type"].astype(str).str.strip()
    work["Order Status"] = work["Order Status"].astype(str).str.strip()
    work["Delivery Status"] = work["Delivery Status"].astype(str).str.strip()

    orders_all = work.groupby("Order Id", as_index=False).agg(
        order_date=("order_dt", "first"),
        shipping_date=("ship_dt", "first"),
        late_delivery_risk=("Late_delivery_risk", "first"),
        delivery_status=("Delivery Status", "first"),
        order_status=("Order Status", "first"),
        shipping_mode=("Shipping Mode", "first"),
        days_scheduled=("Days for shipment (scheduled)", "first"),
        days_real=("Days for shipping (real)", "first"),
        payment_type=("Type", "first"),
        customer_segment=("Customer Segment", "first"),
        market=("Market", "first"),
        order_region=("Order Region", "first"),
        order_country=("Order Country", "first"),
        n_items=("Order Item Id", "count"),
        total_quantity=("Order Item Quantity", "sum"),
        total_sales=("Sales", "sum"),
        total_order_value=("Order Item Total", "sum"),
        total_discount=("Order Item Discount", "sum"),
        avg_discount_rate=("Order Item Discount Rate", "mean"),
        avg_unit_price=("Order Item Product Price", "mean"),
        n_categories=("Category Name", "nunique"),
        primary_department=("Department Name", lambda s: s.value_counts().index[0]),
    ).rename(columns={"Order Id": "order_id"})

    orders_all["order_id"] = orders_all["order_id"].astype(str)
    orders_all["order_month"] = orders_all["order_date"].dt.month
    orders_all["order_weekday"] = orders_all["order_date"].dt.dayofweek
    orders_all["order_hour"] = orders_all["order_date"].dt.hour
    orders_all["is_afternoon"] = (orders_all["order_hour"] >= 12).astype(int)
    orders_all["is_late"] = make_dataco_late_label(orders_all)

    assert_unique_orders(orders_all, "order_id")

    # Label exclusions
    excluded = orders_all.loc[orders_all["is_late"].isna()]
    ex_summary = (
        excluded.groupby("order_status", as_index=False)
        .agg(orders=("order_id", "nunique"))
    )
    ex_summary["reason"] = "Không phải giao thành công/đang giao hợp lệ (Shipping canceled trong DataCo)"
    ex_summary.to_csv(TABLES_DIR / "label_exclusions.csv", index=False)

    orders_ready = (
        orders_all.loc[orders_all["is_late"].notna()]
        .copy()
        .sort_values(["order_date", "order_id"])
        .reset_index(drop=True)
    )
    orders_ready["is_late"] = orders_ready["is_late"].astype(int)
    assert_unique_orders(orders_ready, "order_id")

    # Save processed datasets
    orders_all.to_csv(PROCESSED_DIR / "orders_all_status.csv", index=False)
    orders_ready.to_csv(PROCESSED_DIR / "orders_model_ready.csv", index=False)
    (PROCESSED_DIR / "feature_whitelist.json").write_text(
        json.dumps(SAFE_FEATURES, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Cleaning summary table
    cleaning_summary = pd.DataFrame([
        {"step": "1. Raw CSV (order-item level)", "rows": len(raw), "note": "53 cột, encoding latin1, 0 null ở ngày đặt/giao và nhãn"},
        {"step": "2. Gom nhóm cấp Order Id duy nhất", "rows": len(orders_all), "note": "0 xung đột giá trị ở toàn bộ 12 trường cấp đơn"},
        {"step": "3. Loại CANCELED & SUSPECTED_FRAUD", "rows": len(orders_ready), "note": f"Loại {len(excluded):,} đơn bị hủy/nghi gian lận (gắn nhầm late=0 trong raw)"},
        {"step": "4. Kiểm tra khóa duy nhất & nhãn nhị phân", "rows": len(orders_ready), "note": f"Late={int(orders_ready['is_late'].sum()):,} ({orders_ready['is_late'].mean():.2%}) | On-time={int((1 - orders_ready['is_late']).sum()):,}"},
    ])
    cleaning_summary.to_csv(TABLES_DIR / "cleaning_summary.csv", index=False)

    # Feature registry (leakage audit)
    build_feature_registry().to_csv(TABLES_DIR / "feature_registry.csv", index=False)

    # EDA tables
    eda_num = orders_ready[NUMERIC_FEATURES].describe().T.reset_index().rename(columns={"index": "feature"})
    eda_num.to_csv(TABLES_DIR / "eda_numeric_overview.csv", index=False)

    def save_eda(col: str, fname: str) -> pd.DataFrame:
        t = (
            orders_ready.groupby(col, as_index=False)
            .agg(orders=("order_id", "nunique"), late_orders=("is_late", "sum"))
        )
        t["late_rate"] = t["late_orders"] / t["orders"]
        t = t.sort_values("orders", ascending=False)
        t.to_csv(TABLES_DIR / fname, index=False)
        return t

    save_eda("shipping_mode", "eda_shipping_mode.csv")
    save_eda("market", "eda_market.csv")
    save_eda("order_region", "eda_order_region.csv")
    save_eda("payment_type", "eda_payment_type.csv")
    save_eda("customer_segment", "eda_customer_segment.csv")
    save_eda("primary_department", "eda_primary_department.csv")
    save_eda("order_hour", "eda_order_hour.csv").sort_values("order_hour").to_csv(TABLES_DIR / "eda_order_hour.csv", index=False)

    monthly = orders_ready.assign(order_ym=orders_ready["order_date"].dt.to_period("M").astype(str))
    eda_m = (
        monthly.groupby("order_ym", as_index=False)
        .agg(orders=("order_id", "nunique"), late_orders=("is_late", "sum"))
        .sort_values("order_ym")
    )
    eda_m["late_rate"] = eda_m["late_orders"] / eda_m["orders"]
    eda_m.to_csv(TABLES_DIR / "eda_monthly.csv", index=False)

    # Shipping mode x Afternoon (cutoff 12:00 discovery!)
    sla_ct = (
        orders_ready.groupby(["shipping_mode", "is_afternoon"], as_index=False)
        .agg(orders=("order_id", "nunique"), late_orders=("is_late", "sum"),
             days_scheduled=("days_scheduled", "first"),
             days_real_min=("days_real", "min"),
             days_real_max=("days_real", "max"))
    )
    sla_ct["late_rate"] = sla_ct["late_orders"] / sla_ct["orders"]
    sla_ct.to_csv(TABLES_DIR / "eda_sla_cutoff.csv", index=False)

    # Value group EDA
    val_bins = pd.cut(
        orders_ready["total_order_value"],
        [-np.inf, 150, 300, 500, 800, np.inf],
        labels=["≤150", "150–300", "300–500", "500–800", ">800"],
    )
    eda_val = (
        orders_ready.assign(value_group=val_bins)
        .groupby("value_group", observed=True, as_index=False)
        .agg(orders=("order_id", "nunique"), late_orders=("is_late", "sum"))
    )
    eda_val["late_rate"] = eda_val["late_orders"] / eda_val["orders"]
    eda_val.to_csv(TABLES_DIR / "eda_order_value_group.csv", index=False)

    data_manifest = {
        "raw_rows": len(raw),
        "raw_cols": int(raw.shape[1]),
        "raw_sha256": raw_hash,
        "unique_orders_all": len(orders_all),
        "excluded_orders": len(excluded),
        "model_ready_orders": len(orders_ready),
        "late_orders": int(orders_ready["is_late"].sum()),
        "ontime_orders": int((1 - orders_ready["is_late"]).sum()),
        "late_rate": round(float(orders_ready["is_late"].mean()), 6),
        "date_min": orders_ready["order_date"].min().isoformat(),
        "date_max": orders_ready["order_date"].max().isoformat(),
        "features_count": len(SAFE_FEATURES),
        "numeric_features": NUMERIC_FEATURES,
        "category_features": CATEGORY_FEATURES,
        "model_ready_sha256": sha256_file(PROCESSED_DIR / "orders_model_ready.csv"),
    }
    (PROCESSED_DIR / "data_manifest.json").write_text(
        json.dumps(data_manifest, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"    Raw: {len(raw):,} -> Unique orders: {len(orders_all):,} -> Valid: {len(orders_ready):,} (late={data_manifest['late_rate']:.2%})")
    return raw, orders_ready, data_manifest


def step2_split_and_train(orders_ready: pd.DataFrame) -> tuple[dict, dict, dict, dict, dict]:
    print("[2/5] Chia tập Temporal Split (Label Maturity) và huấn luyện 4 mô hình...")
    splits = get_shared_splits(PROCESSED_DIR)
    train_df, val_df, test_df = splits["train"], splits["val"], splits["test"]
    split_meta = splits["metadata"]

    X_tr, y_tr = train_df[SAFE_FEATURES], train_df["is_late"].to_numpy(dtype=int)
    X_va, y_va = val_df[SAFE_FEATURES], val_df["is_late"].to_numpy(dtype=int)
    X_te, y_te = test_df[SAFE_FEATURES], test_df["is_late"].to_numpy(dtype=int)

    # Record temporal shift summary (markets & departments)
    tr_depts = set(train_df["primary_department"].unique())
    va_depts = set(val_df["primary_department"].unique())
    te_depts = set(test_df["primary_department"].unique())
    shift_rows = [
        {"split": "train", "n": len(train_df), "late_rate": float(y_tr.mean()),
         "markets": ", ".join(sorted(train_df["market"].unique())),
         "unseen_depts_vs_train": 0},
        {"split": "validation", "n": len(val_df), "late_rate": float(y_va.mean()),
         "markets": ", ".join(sorted(val_df["market"].unique())),
         "unseen_depts_vs_train": len(va_depts - tr_depts)},
        {"split": "test", "n": len(test_df), "late_rate": float(y_te.mean()),
         "markets": ", ".join(sorted(test_df["market"].unique())),
         "unseen_depts_vs_train": len(te_depts - tr_depts)},
    ]
    pd.DataFrame(shift_rows).to_csv(TABLES_DIR / "temporal_shift_summary.csv", index=False)

    tuning_rows = []
    fitted_models: dict[str, Pipeline] = {}
    val_probs: dict[str, np.ndarray] = {}
    test_probs: dict[str, np.ndarray] = {}
    best_params: dict[str, dict] = {}

    # 1. Dummy baseline (prior)
    dummy = DummyClassifier(strategy="prior")
    dummy.fit(X_tr, y_tr)
    fitted_models["dummy"] = dummy
    val_probs["dummy"] = dummy.predict_proba(X_va)[:, 1]
    test_probs["dummy"] = dummy.predict_proba(X_te)[:, 1]
    best_params["dummy"] = {"strategy": "prior"}
    dm = classification_metrics(y_va, val_probs["dummy"], 0.50)
    tuning_rows.append({"model": "dummy", "params": "strategy=prior", **dm})

    # 2. Logistic Regression (L2 regularization, tuned on Validation AP/LogLoss)
    lr_candidates = []
    for C in [0.05, 0.2, 1.0, 5.0]:
        pipe = Pipeline([
            ("prep", make_preprocessor(NUMERIC_FEATURES, CATEGORY_FEATURES)),
            ("clf", LogisticRegression(C=C, max_iter=1000, solver="lbfgs", random_state=RANDOM_STATE)),
        ])
        pipe.fit(X_tr, y_tr)
        pv = pipe.predict_proba(X_va)[:, 1]
        m = classification_metrics(y_va, pv, 0.50)
        tuning_rows.append({"model": "lr", "params": f"C={C}", **m})
        lr_candidates.append((m["AP"], -m["log_loss"], C, pipe, pv))
    lr_candidates.sort(key=lambda x: (x[0], x[1]), reverse=True)
    _, _, best_c, best_lr, best_lr_pv = lr_candidates[0]
    fitted_models["lr"] = best_lr
    val_probs["lr"] = best_lr_pv
    test_probs["lr"] = best_lr.predict_proba(X_te)[:, 1]
    best_params["lr"] = {"C": best_c, "penalty": "l2", "solver": "lbfgs"}

    # Save Logistic Regression coefficients for Math interpretation
    feat_names = best_lr.named_steps["prep"].get_feature_names_out()
    coefs = best_lr.named_steps["clf"].coef_.ravel()
    coef_df = pd.DataFrame({
        "feature": feat_names,
        "coef": coefs,
        "abs_coef": np.abs(coefs),
        "odds_ratio": np.exp(coefs),
    }).sort_values("abs_coef", ascending=False)
    coef_df.to_csv(TABLES_DIR / "lr_coefficients.csv", index=False)

    # 3. Random Forest (tuned on Validation AP/LogLoss; class_weight=None preserves calibration!)
    rf_candidates = []
    for max_depth in [8, 12, None]:
        for min_leaf in [5, 10, 20]:
            pipe = Pipeline([
                ("prep", make_rf_preprocessor(NUMERIC_FEATURES, CATEGORY_FEATURES)),
                ("clf", RandomForestClassifier(
                    n_estimators=250,
                    max_depth=max_depth,
                    min_samples_leaf=min_leaf,
                    random_state=RANDOM_STATE,
                    n_jobs=-1,
                )),
            ])
            pipe.fit(X_tr, y_tr)
            pv = pipe.predict_proba(X_va)[:, 1]
            m = classification_metrics(y_va, pv, 0.50)
            tuning_rows.append({"model": "rf", "params": f"max_depth={max_depth}, min_samples_leaf={min_leaf}", **m})
            rf_candidates.append((m["AP"], -m["log_loss"], {"max_depth": max_depth, "min_samples_leaf": min_leaf}, pipe, pv))
    rf_candidates.sort(key=lambda x: (x[0], x[1]), reverse=True)
    _, _, best_rf_p, best_rf, best_rf_pv = rf_candidates[0]
    fitted_models["rf"] = best_rf
    val_probs["rf"] = best_rf_pv
    test_probs["rf"] = best_rf.predict_proba(X_te)[:, 1]
    best_params["rf"] = {"n_estimators": 250, **best_rf_p, "class_weight": None}

    rf_names = best_rf.named_steps["prep"].get_feature_names_out()
    rf_imp = pd.DataFrame({
        "feature": rf_names,
        "importance": best_rf.named_steps["clf"].feature_importances_,
    }).sort_values("importance", ascending=False)
    rf_imp.to_csv(TABLES_DIR / "rf_feature_importance.csv", index=False)

    # 4. MLP (L2 + Adam + internal early stopping; tuned on Validation AP/LogLoss)
    mlp_candidates = []
    for layers, alpha in [
        ((32,), 0.001),
        ((64, 32), 0.001),
        ((64, 32), 0.01),
        ((128, 64), 0.01),
    ]:
        pipe = Pipeline([
            ("prep", make_preprocessor(NUMERIC_FEATURES, CATEGORY_FEATURES)),
            ("clf", MLPClassifier(
                hidden_layer_sizes=layers,
                activation="relu",
                alpha=alpha,
                learning_rate_init=0.001,
                batch_size=256,
                max_iter=120,
                early_stopping=True,
                validation_fraction=0.1,
                n_iter_no_change=10,
                random_state=RANDOM_STATE,
            )),
        ])
        pipe.fit(X_tr, y_tr)
        pv = pipe.predict_proba(X_va)[:, 1]
        m = classification_metrics(y_va, pv, 0.50)
        tuning_rows.append({"model": "mlp", "params": f"layers={layers}, alpha={alpha}", **m})
        mlp_candidates.append((m["AP"], -m["log_loss"], {"hidden_layer_sizes": list(layers), "alpha": alpha, "n_iter": int(pipe.named_steps["clf"].n_iter_)}, pipe, pv))
    mlp_candidates.sort(key=lambda x: (x[0], x[1]), reverse=True)
    _, _, best_mlp_p, best_mlp, best_mlp_pv = mlp_candidates[0]
    fitted_models["mlp"] = best_mlp
    val_probs["mlp"] = best_mlp_pv
    test_probs["mlp"] = best_mlp.predict_proba(X_te)[:, 1]
    best_params["mlp"] = {**best_mlp_p, "activation": "relu", "solver": "adam", "early_stopping": True}

    pd.DataFrame(tuning_rows).to_csv(TABLES_DIR / "validation_tuning_log.csv", index=False)

    # Save individual MLP training loss curve
    mlp_clf = best_mlp.named_steps["clf"]
    pd.DataFrame({
        "epoch": np.arange(1, len(mlp_clf.loss_curve_) + 1),
        "train_loss": mlp_clf.loss_curve_,
        "internal_val_score": mlp_clf.validation_scores_ if getattr(mlp_clf, "validation_scores_", None) is not None else np.nan,
    }).to_csv(TABLES_DIR / "mlp_loss_curve.csv", index=False)

    # Threshold selection STRICTLY on Validation
    val_rows = []
    thresholds_f1: dict[str, float] = {}
    thresholds_mcc: dict[str, float] = {}
    val_scores_summary: dict[str, dict] = {}
    for name in ["dummy", "lr", "rf", "mlp"]:
        best_f1 = choose_threshold_on_validation(y_va, val_probs[name])
        best_mcc = choose_mcc_threshold_on_validation(y_va, val_probs[name])
        t050 = classification_metrics(y_va, val_probs[name], 0.50)
        thresholds_f1[name] = best_f1["threshold"]
        thresholds_mcc[name] = best_mcc["threshold"]
        _, ece_v = calibration_bins(y_va, val_probs[name], n_bins=10)
        val_scores_summary[name] = {**best_f1, "ECE": ece_v, "threshold_mcc": best_mcc["threshold"], "f1_at_050": t050["f1"], "mcc_at_050": t050["mcc"]}
        val_rows.append({"model": name, "label": MODEL_LABELS[name], "owner": MODEL_OWNERS[name], **best_f1, "ECE": ece_v, "threshold_mcc": best_mcc["threshold"], "mcc_at_opt_mcc": best_mcc["mcc"]})
    val_df_metrics = pd.DataFrame(val_rows)
    val_df_metrics.to_csv(TABLES_DIR / "model_metrics_val.csv", index=False)

    # Champion selection STRICTLY on Validation (highest AP among non-dummy; tie-break lowest log_loss)
    champion = sorted(
        ["lr", "rf", "mlp"],
        key=lambda m: (val_scores_summary[m]["AP"], -val_scores_summary[m]["log_loss"]),
        reverse=True,
    )[0]

    # Save models
    model_files = {
        "dummy": MODELS_DIR / "dummy_truc_chi.joblib",
        "lr": MODELS_DIR / "logistic_regression.joblib",
        "rf": MODELS_DIR / "ngoc_lan_random_forest.joblib",
        "mlp": MODELS_DIR / "tan_len_mlp.joblib",
    }
    for name, path in model_files.items():
        joblib.dump(fitted_models[name], path)
    joblib.dump(fitted_models[champion], MODELS_DIR / "champion.joblib")

    # Save predictions
    val_pred_out = val_df[["order_id", "order_date", "is_late"]].copy()
    test_pred_out = test_df[["order_id", "order_date", "is_late"]].copy()
    for name in ["dummy", "lr", "rf", "mlp"]:
        val_pred_out[f"prob_{name}"] = val_probs[name]
        test_pred_out[f"prob_{name}"] = test_probs[name]
    val_pred_out.to_csv(PROCESSED_DIR / "val_predictions.csv", index=False)
    test_pred_out.to_csv(PROCESSED_DIR / "test_predictions.csv", index=False)

    exp_meta = {
        "protocol": PROTOCOL_VERSION,
        "prediction_time": PREDICTION_TIME,
        "split_id": split_meta["split_id"],
        "split_metadata": split_meta,
        "features": SAFE_FEATURES,
        "numeric_features": NUMERIC_FEATURES,
        "category_features": CATEGORY_FEATURES,
        "models": ["dummy", "lr", "rf", "mlp"],
        "model_owners": MODEL_OWNERS,
        "best_params": best_params,
        "champion": champion,
        "champion_rule": "Highest Validation AP (tie-break: lowest Validation Log-Loss) among lr/rf/mlp",
        "thresholds_from_val": thresholds_f1,
        "thresholds_mcc_from_val": thresholds_mcc,
        "chosen_threshold": thresholds_f1[champion],
        "chosen_threshold_mcc": thresholds_mcc[champion],
        "test_n": int(len(test_df)),
        "val_summary": val_scores_summary,
    }
    (PROCESSED_DIR / "experiment_metadata.json").write_text(
        json.dumps(exp_meta, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print(f"    Champion (Validation AP): {champion.upper()} | best_params={best_params[champion]} | val_AP={val_scores_summary[champion]['AP']:.4f}")
    return splits, fitted_models, val_probs, test_probs, exp_meta


def step3_evaluate_frozen_test(splits: dict, test_probs: dict, exp_meta: dict) -> dict:
    print("[3/5] Đánh giá độc lập 4 mô hình trên Frozen Test...")
    train_df, test_df = splits["train"], splits["test"]
    y_te = test_df["is_late"].to_numpy(dtype=int)
    thresholds_f1 = exp_meta["thresholds_from_val"]
    thresholds_mcc = exp_meta["thresholds_mcc_from_val"]

    main_rows, t050_rows, mcc_rows, cal_summary, cal_bins_all, ci_rows = [], [], [], [], [], []
    for name in ["dummy", "lr", "rf", "mlp"]:
        scores = test_probs[name]
        m_f1 = classification_metrics(y_te, scores, thresholds_f1[name])
        m_050 = classification_metrics(y_te, scores, 0.50)
        m_mcc = classification_metrics(y_te, scores, thresholds_mcc[name])
        bins_df, ece = calibration_bins(y_te, scores, n_bins=10)
        bins_df.insert(0, "model", name)
        cal_bins_all.append(bins_df)
        cal_summary.append({
            "model": name,
            "label": MODEL_LABELS[name],
            "log_loss": m_f1["log_loss"],
            "brier_score": m_f1["brier_score"],
            "ECE_10bin": ece,
            "mean_pred": float(scores.mean()),
            "actual_rate": float(y_te.mean()),
            "calibration_gap": float(scores.mean() - y_te.mean()),
        })
        main_rows.append({"model": name, "label": MODEL_LABELS[name], "threshold_val": thresholds_f1[name], **m_f1, "ECE": ece, "test_n": len(y_te)})
        t050_rows.append({"model": name, "label": MODEL_LABELS[name], **m_050, "ECE": ece, "test_n": len(y_te)})
        mcc_rows.append({"model": name, "label": MODEL_LABELS[name], "threshold_val_mcc": thresholds_mcc[name], **m_mcc, "ECE": ece, "test_n": len(y_te)})
        ci = bootstrap_test_ci(y_te, scores, thresholds_f1[name], n_boot=1000)
        ci_rows.append({"model": name, "label": MODEL_LABELS[name], **ci})

    metrics_df = pd.DataFrame(main_rows)
    metrics_df.to_csv(TABLES_DIR / "model_metrics.csv", index=False)
    pd.DataFrame(t050_rows).to_csv(TABLES_DIR / "model_metrics_t050.csv", index=False)
    pd.DataFrame(mcc_rows).to_csv(TABLES_DIR / "model_metrics_mcc.csv", index=False)
    pd.DataFrame(cal_summary).to_csv(TABLES_DIR / "calibration_metrics.csv", index=False)
    pd.concat(cal_bins_all, ignore_index=True).to_csv(TABLES_DIR / "calibration_bins.csv", index=False)
    pd.DataFrame(ci_rows).to_csv(TABLES_DIR / "test_bootstrap_ci.csv", index=False)

    # Top-K analysis (fractions & fixed operational capacities)
    topk_rows = []
    n_te = len(y_te)
    k_specs = [
        ("5%", max(1, int(round(0.05 * n_te)))),
        ("10%", max(1, int(round(0.10 * n_te)))),
        ("20%", max(1, int(round(0.20 * n_te)))),
        ("30%", max(1, int(round(0.30 * n_te)))),
        ("50%", max(1, int(round(0.50 * n_te)))),
        ("100 đơn", 100),
        ("500 đơn", 500),
        ("1000 đơn", 1000),
    ]
    for name in ["dummy", "lr", "rf", "mlp"]:
        for k_label, k in k_specs:
            res = precision_recall_at_k(y_te, test_probs[name], k)
            topk_rows.append({"model": name, "label": MODEL_LABELS[name], "k_label": k_label, **res})
    pd.DataFrame(topk_rows).to_csv(TABLES_DIR / "topk_analysis.csv", index=False)

    # Theoretical Bayes Limit estimator using Train P(late | shipping_mode, is_afternoon)
    tr_key = train_df.assign(is_afternoon=(train_df["order_hour"] >= 12).astype(int))
    te_key = test_df.assign(is_afternoon=(test_df["order_hour"] >= 12).astype(int))
    bayes_table = (
        tr_key.groupby(["shipping_mode", "is_afternoon"], as_index=False)["is_late"]
        .mean()
        .rename(columns={"is_late": "bayes_prob"})
    )
    te_bayes = te_key.merge(bayes_table, on=["shipping_mode", "is_afternoon"], how="left")
    p_bayes = te_bayes["bayes_prob"].fillna(train_df["is_late"].mean()).to_numpy()
    bayes_m050 = classification_metrics(y_te, p_bayes, 0.50)
    _, bayes_ece = calibration_bins(y_te, p_bayes, n_bins=10)
    bayes_df = pd.DataFrame([{
        "model": "bayes_empirical",
        "label": "Bayes Limit (shipping_mode × afternoon từ Train)",
        **bayes_m050,
        "ECE": bayes_ece,
        "test_n": len(y_te),
    }])
    bayes_df.to_csv(TABLES_DIR / "bayes_limit.csv", index=False)
    bayes_table.to_csv(TABLES_DIR / "bayes_conditional_probs.csv", index=False)

    # Ablation Study: (a) LR with explicit interaction (shipping_mode × is_afternoon)
    #                 (b) Models WITHOUT shipping_mode (to verify remaining signal)
    tr_ab = tr_key.copy()
    va_ab = splits["val"].assign(is_afternoon=(splits["val"]["order_hour"] >= 12).astype(int))
    te_ab = te_key.copy()
    tr_ab["mode_x_afternoon"] = tr_ab["shipping_mode"] + "_" + tr_ab["is_afternoon"].astype(str)
    va_ab["mode_x_afternoon"] = va_ab["shipping_mode"] + "_" + va_ab["is_afternoon"].astype(str)
    te_ab["mode_x_afternoon"] = te_ab["shipping_mode"] + "_" + te_ab["is_afternoon"].astype(str)

    ab_rows = []
    # (a) LR + interaction
    lr_int = Pipeline([
        ("prep", make_preprocessor(NUMERIC_FEATURES, CATEGORY_FEATURES + ["mode_x_afternoon"])),
        ("clf", LogisticRegression(C=1.0, max_iter=1000, random_state=RANDOM_STATE)),
    ])
    lr_int.fit(tr_ab[SAFE_FEATURES + ["mode_x_afternoon"]], train_df["is_late"].to_numpy(int))
    p_lr_int = lr_int.predict_proba(te_ab[SAFE_FEATURES + ["mode_x_afternoon"]])[:, 1]
    ab_rows.append({"experiment": "LR + tương tác (shipping_mode × afternoon)", **classification_metrics(y_te, p_lr_int, 0.50)})

    # (b) RF & LR without shipping_mode
    no_mode_cat = [c for c in CATEGORY_FEATURES if c != "shipping_mode"]
    for tag, pipe in [
        ("LR (bỏ shipping_mode)", Pipeline([
            ("prep", make_preprocessor(NUMERIC_FEATURES, no_mode_cat)),
            ("clf", LogisticRegression(C=1.0, max_iter=1000, random_state=RANDOM_STATE)),
        ])),
        ("RF (bỏ shipping_mode)", Pipeline([
            ("prep", make_rf_preprocessor(NUMERIC_FEATURES, no_mode_cat)),
            ("clf", RandomForestClassifier(n_estimators=200, max_depth=12, min_samples_leaf=10, random_state=RANDOM_STATE, n_jobs=-1)),
        ])),
    ]:
        pipe.fit(train_df[NUMERIC_FEATURES + no_mode_cat], train_df["is_late"].to_numpy(int))
        p_ab = pipe.predict_proba(test_df[NUMERIC_FEATURES + no_mode_cat])[:, 1]
        ab_rows.append({"experiment": tag, **classification_metrics(y_te, p_ab, 0.50)})

    # Reference main RF/LR/MLP at 0.50
    for row in t050_rows:
        ab_rows.append({"experiment": f"{row['label']} (full 17 features, τ=0.50)", **{k: row[k] for k in ["ROC_AUC", "AP", "log_loss", "brier_score", "accuracy", "balanced_accuracy", "precision", "recall", "specificity", "f1", "mcc", "TP", "FP", "FN", "TN", "threshold"]}})
    ab_rows.append({"experiment": "Bayes Limit (shipping_mode × afternoon)", **{k: bayes_m050[k] for k in ["ROC_AUC", "AP", "log_loss", "brier_score", "accuracy", "balanced_accuracy", "precision", "recall", "specificity", "f1", "mcc", "TP", "FP", "FN", "TN", "threshold"]}})
    pd.DataFrame(ab_rows).to_csv(TABLES_DIR / "ablation_metrics.csv", index=False)

    # Error analysis on Champion (and compare with LR) across segments
    champ = exp_meta["champion"]
    champ_t = thresholds_f1[champ]
    err_df = test_df.copy()
    err_df["is_afternoon"] = np.where(err_df["order_hour"] >= 12, "Chiều/Tối (12–23h)", "Sáng (0–11h)")
    tr_depts = set(train_df["primary_department"].unique())
    err_df["dept_seen_in_train"] = np.where(err_df["primary_department"].isin(tr_depts), "Đã thấy ở Train", "Mới hoàn toàn ở Test")
    err_df["prob_champ"] = test_probs[champ]
    err_df["pred_champ"] = (err_df["prob_champ"] >= champ_t).astype(int)
    err_df["prob_lr"] = test_probs["lr"]
    err_df["pred_lr"] = (err_df["prob_lr"] >= thresholds_f1["lr"]).astype(int)

    seg_rows = []
    for seg_col in ["shipping_mode", "is_afternoon", "market", "dept_seen_in_train"]:
        for val, g in err_df.groupby(seg_col):
            yv = g["is_late"].to_numpy(int)
            pv = g["prob_champ"].to_numpy(float)
            pr = g["pred_champ"].to_numpy(int)
            tn, fp, fn, tp = confusion_matrix(yv, pr, labels=[0, 1]).ravel()
            fpr = float(fp / (fp + tn)) if (fp + tn) else np.nan
            fnr = float(fn / (fn + tp)) if (fn + tp) else np.nan
            seg_rows.append({
                "segment_type": seg_col,
                "segment": str(val),
                "n": int(len(g)),
                "late_orders": int(yv.sum()),
                "late_rate": float(yv.mean()),
                "mean_pred_prob": float(pv.mean()),
                "accuracy": float((yv == pr).mean()),
                "brier_score": float(np.mean((pv - yv) ** 2)),
                "TP": int(tp), "FP": int(fp), "FN": int(fn), "TN": int(tn),
                "FPR": fpr, "FNR": fnr,
            })
    pd.DataFrame(seg_rows).to_csv(TABLES_DIR / "error_analysis_segments.csv", index=False)

    print("\n--- KẾT QUẢ FROZEN TEST (ngưỡng tối ưu F1 từ Validation) ---")
    show_cols = ["model", "threshold_val", "ROC_AUC", "AP", "log_loss", "brier_score", "ECE", "accuracy", "balanced_accuracy", "precision", "recall", "f1", "mcc"]
    print(metrics_df[show_cols].round(4).to_string(index=False))
    print("\n--- BAYES LIMIT (τ=0.50) ---")
    print(bayes_df[["label", "ROC_AUC", "AP", "log_loss", "brier_score", "accuracy", "f1", "mcc"]].round(4).to_string(index=False))
    return {"test_probs": test_probs, "p_bayes": p_bayes, "metrics_df": metrics_df, "cal_summary": cal_summary}


def step4_generate_figures(orders_ready: pd.DataFrame, splits: dict, eval_out: dict, exp_meta: dict) -> None:
    print("[4/5] Vẽ biểu đồ báo cáo (PNG, 150 dpi)...")
    train_df, val_df, test_df = splits["train"], splits["val"], splits["test"]
    y_te = test_df["is_late"].to_numpy(int)
    test_probs = eval_out["test_probs"]
    p_bayes = eval_out["p_bayes"]
    champ = exp_meta["champion"]

    # 1. EDA: Shipping Mode x Afternoon cutoff (THE key discovery!)
    sla = pd.read_csv(TABLES_DIR / "eda_sla_cutoff.csv")
    sla["Khung giờ"] = sla["is_afternoon"].map({0: "Sáng (00:00–11:59)", 1: "Chiều/Tối (12:00–23:59)"})
    fig, ax = plt.subplots(figsize=(8.5, 4.8))
    sns.barplot(data=sla, x="shipping_mode", y="late_rate", hue="Khung giờ",
                order=["First Class", "Second Class", "Same Day", "Standard Class"],
                palette=["#2563eb", "#dc2626"], ax=ax)
    for container in ax.containers:
        ax.bar_label(container, fmt=lambda v: f"{v*100:.1f}%", padding=3, fontsize=9)
    ax.set_ylim(0, 1.15)
    ax.set_ylabel("Tỷ lệ giao hàng trễ")
    ax.set_xlabel("Phương thức vận chuyển (Shipping Mode)")
    ax.set_title("Tỷ lệ giao trễ theo Shipping Mode và mốc giờ đặt đơn (12:00)")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "ch03_sla_cutoff.png")
    plt.close(fig)

    # 2. EDA: Monthly orders and late rate
    eda_m = pd.read_csv(TABLES_DIR / "eda_monthly.csv")
    fig, ax1 = plt.subplots(figsize=(10.5, 4.5))
    x = np.arange(len(eda_m))
    ax1.bar(x, eda_m["orders"], color="#93c5fd", alpha=0.8, label="Số đơn hợp lệ")
    ax1.set_ylabel("Số đơn hàng / tháng", color="#1d4ed8")
    ax1.set_xticks(x[::3])
    ax1.set_xticklabels(eda_m["order_ym"].iloc[::3], rotation=35, ha="right")
    ax2 = ax1.twinx()
    ax2.plot(x, eda_m["late_rate"] * 100, color="#dc2626", marker="o", linewidth=2, markersize=4, label="Tỷ lệ giao trễ (%)")
    ax2.set_ylabel("Tỷ lệ giao trễ (%)", color="#b91c1c")
    ax2.set_ylim(40, 75)
    ax2.spines["top"].set_visible(False)
    ax1.set_title("Số đơn hàng và tỷ lệ giao trễ theo tháng (DataCo 01/2015–01/2018)")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "ch03_monthly.png")
    plt.close(fig)

    # 3. EDA: Order hour late rate curve
    eda_h = pd.read_csv(TABLES_DIR / "eda_order_hour.csv")
    fig, ax = plt.subplots(figsize=(9, 4.2))
    ax.plot(eda_h["order_hour"], eda_h["late_rate"] * 100, marker="o", color="#0f766e", linewidth=2.2)
    ax.axvline(12, color="#dc2626", linestyle="--", linewidth=1.6, label="Mốc 12:00 (cutoff Same Day)")
    ax.set_xticks(range(0, 24))
    ax.set_xlabel("Giờ đặt đơn trong ngày (order_hour)")
    ax.set_ylabel("Tỷ lệ giao trễ (%)")
    ax.set_title("Biến thiên tỷ lệ giao trễ theo giờ đặt đơn (bước nhảy tại 12:00)")
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "ch03_order_hour.png")
    plt.close(fig)

    # 4. EDA: Order region late rate
    eda_r = pd.read_csv(TABLES_DIR / "eda_order_region.csv").sort_values("late_rate", ascending=True)
    fig, ax = plt.subplots(figsize=(9, 6.5))
    ax.barh(eda_r["order_region"], eda_r["late_rate"] * 100, color="#3b82f6", alpha=0.85)
    ax.axvline(orders_ready["is_late"].mean() * 100, color="#dc2626", linestyle="--", label=f"Trung bình ({orders_ready['is_late'].mean()*100:.1f}%)")
    ax.set_xlabel("Tỷ lệ giao trễ (%)")
    ax.set_title("Tỷ lệ giao trễ theo 23 khu vực giao hàng (Order Region)")
    ax.set_xlim(45, 65)
    ax.legend()
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "ch03_order_region.png")
    plt.close(fig)

    # 5. EDA: Target balance before vs after excluding CANCELED/SUSPECTED_FRAUD
    orders_all = pd.read_csv(PROCESSED_DIR / "orders_all_status.csv")
    fig, axes = plt.subplots(1, 2, figsize=(9.2, 4.0))
    c_raw = orders_all["late_delivery_risk"].value_counts().sort_index()
    axes[0].bar(["Đúng hạn (0)", "Trễ (1)"], [c_raw[0], c_raw[1]], color=["#16a34a", "#dc2626"])
    for i, v in enumerate([c_raw[0], c_raw[1]]):
        axes[0].text(i, v + 500, f"{v:,}\n({v/c_raw.sum()*100:.1f}%)", ha="center", fontsize=9)
    axes[0].set_ylim(0, 44000)
    axes[0].set_title("Toàn bộ 65.752 đơn (raw)")

    c_val = orders_ready["is_late"].value_counts().sort_index()
    axes[1].bar(["Đúng hạn (0)", "Trễ (1)"], [c_val[0], c_val[1]], color=["#16a34a", "#dc2626"])
    for i, v in enumerate([c_val[0], c_val[1]]):
        axes[1].text(i, v + 500, f"{v:,}\n({v/c_val.sum()*100:.1f}%)", ha="center", fontsize=9)
    axes[1].set_ylim(0, 44000)
    axes[1].set_title("62.897 đơn hợp lệ (đã loại hủy/gian lận)")
    fig.suptitle("Phân bố nhãn giao trễ trước và sau khi lọc tính hợp lệ nhãn", fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "ch03_label_balance.png")
    plt.close(fig)

    # 6. Temporal Split timeline
    fig, ax = plt.subplots(figsize=(10, 3.6))
    for label, part, color in [
        (f"Train\n({len(train_df):,} đơn | {train_df['is_late'].mean()*100:.1f}% trễ)", train_df, "#2563eb"),
        (f"Validation\n({len(val_df):,} đơn | {val_df['is_late'].mean()*100:.1f}% trễ)", val_df, "#f59e0b"),
        (f"Test (frozen)\n({len(test_df):,} đơn | {test_df['is_late'].mean()*100:.1f}% trễ)", test_df, "#dc2626"),
    ]:
        monthly_cnt = part["order_date"].dt.to_period("M").value_counts().sort_index()
        dates = monthly_cnt.index.to_timestamp()
        ax.bar(dates, monthly_cnt.values, width=24, color=color, alpha=0.85, label=label)
    ax.axvline(pd.to_datetime(exp_meta["split_metadata"]["validation_start"]), color="#111827", linestyle="--", linewidth=1.2)
    ax.axvline(pd.to_datetime(exp_meta["split_metadata"]["test_start"]), color="#111827", linestyle="--", linewidth=1.2)
    ax.set_ylabel("Số đơn / tháng")
    ax.set_title("Chia tập theo thời gian (70/15/15) có kiểm soát Label Maturity")
    ax.legend(loc="upper left", fontsize=8.5, ncol=3)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "temporal_split.png")
    plt.close(fig)

    # 7. MLP training loss curve
    loss_df = pd.read_csv(TABLES_DIR / "mlp_loss_curve.csv")
    fig, ax1 = plt.subplots(figsize=(8.0, 4.2))
    ax1.plot(loss_df["epoch"], loss_df["train_loss"], color="#dc2626", linewidth=2, label="Train Log-Loss (L2)")
    ax1.set_xlabel("Epoch")
    ax1.set_ylabel("Hàm mất mát (Loss)", color="#b91c1c")
    if loss_df["internal_val_score"].notna().any():
        ax2 = ax1.twinx()
        ax2.plot(loss_df["epoch"], loss_df["internal_val_score"], color="#2563eb", linestyle="--", linewidth=1.8, label="Internal Val Accuracy")
        ax2.set_ylabel("Internal Val Accuracy", color="#1d4ed8")
        ax2.spines["top"].set_visible(False)
    ax1.set_title("Đường cong hội tụ quá trình huấn luyện MLP")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "mlp_training_loss.png")
    plt.close(fig)

    # 8. ROC & PR Curves on Frozen Test (4 models + Bayes Limit!)
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.8))
    for name in ["dummy", "lr", "rf", "mlp"]:
        scores = test_probs[name]
        fpr, tpr, _ = roc_curve(y_te, scores)
        roc_a = auc(fpr, tpr)
        axes[0].plot(fpr, tpr, color=MODEL_COLORS[name], linewidth=2.0, label=f"{MODEL_LABELS[name]} (AUC={roc_a:.3f})")
        p, r, _ = precision_recall_curve(y_te, scores)
        ap_val = float(pd.read_csv(TABLES_DIR / "model_metrics.csv").set_index("model").loc[name, "AP"])
        axes[1].plot(r, p, color=MODEL_COLORS[name], linewidth=2.0, label=f"{MODEL_LABELS[name]} (AP={ap_val:.3f})")

    # Add Bayes Limit reference
    fpr_b, tpr_b, _ = roc_curve(y_te, p_bayes)
    axes[0].plot(fpr_b, tpr_b, color="#111827", linestyle=":", linewidth=2.0, label=f"Bayes Limit (AUC={auc(fpr_b, tpr_b):.3f})")
    pb, rb, _ = precision_recall_curve(y_te, p_bayes)
    ap_b = float(pd.read_csv(TABLES_DIR / "bayes_limit.csv").loc[0, "AP"])
    axes[1].plot(rb, pb, color="#111827", linestyle=":", linewidth=2.0, label=f"Bayes Limit (AP={ap_b:.3f})")

    axes[0].plot([0, 1], [0, 1], color="#9ca3af", linestyle="--", linewidth=1)
    axes[0].set_xlabel("False Positive Rate (FPR)")
    axes[0].set_ylabel("True Positive Rate (Recall)")
    axes[0].set_title("Đường cong ROC (Frozen Test)")
    axes[0].legend(fontsize=8.5, loc="lower right")

    axes[1].set_xlabel("Recall")
    axes[1].set_ylabel("Precision")
    axes[1].set_title("Đường cong Precision–Recall (Frozen Test)")
    axes[1].set_ylim(0.5, 1.03)
    axes[1].legend(fontsize=8.5, loc="lower left")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "roc_pr_curves_test.png")
    plt.close(fig)

    # 9. Calibration (Reliability Diagram) on Frozen Test
    cal_df = pd.read_csv(TABLES_DIR / "calibration_bins.csv")
    cal_sum = pd.read_csv(TABLES_DIR / "calibration_metrics.csv").set_index("model")
    fig, ax = plt.subplots(figsize=(7.2, 5.4))
    ax.plot([0, 1], [0, 1], color="#111827", linestyle="--", linewidth=1.3, label="Hiệu chuẩn hoàn hảo (y = x)")
    for name in ["lr", "rf", "mlp"]:
        sub = cal_df.loc[(cal_df["model"] == name) & (cal_df["count"] >= 20)]
        ece = cal_sum.loc[name, "ECE_10bin"]
        brier = cal_sum.loc[name, "brier_score"]
        ax.plot(sub["mean_pred"], sub["empirical_rate"], marker="o", linewidth=2.0,
                color=MODEL_COLORS[name], label=f"{MODEL_LABELS[name]} (Brier={brier:.3f}, ECE={ece:.3f})")
    ax.set_xlabel("Xác suất dự đoán trung bình trong bin")
    ax.set_ylabel("Tỷ lệ giao trễ thực tế trong bin")
    ax.set_title("Đường cong hiệu chuẩn xác suất (Reliability Diagram — Test)")
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "calibration_curve_test.png")
    plt.close(fig)

    # 10. Confusion matrices (all 4 models on Frozen Test, Validation threshold)
    fig, axes = plt.subplots(1, 4, figsize=(14.5, 3.6))
    t_map = exp_meta["thresholds_from_val"]
    for ax, name in zip(axes, ["dummy", "lr", "rf", "mlp"]):
        pred = (test_probs[name] >= t_map[name]).astype(int)
        cm = confusion_matrix(y_te, pred, labels=[0, 1])
        sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", cbar=False, ax=ax,
                    xticklabels=["Dự đoán 0", "Dự đoán 1"], yticklabels=["Thật 0", "Thật 1"])
        ax.set_title(f"{MODEL_LABELS[name]}\n(τ={t_map[name]:.2f})")
    fig.suptitle("Ma trận nhầm lẫn trên Frozen Test (ngưỡng chốt từ Validation)", fontweight="bold")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "confusion_matrices_test.png")
    plt.close(fig)

    # 11. Top-K Precision & Lift chart
    topk = pd.read_csv(TABLES_DIR / "topk_analysis.csv")
    fracs = ["5%", "10%", "20%", "30%", "50%"]
    tk_f = topk[topk["k_label"].isin(fracs)].copy()
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.4))
    for name in ["dummy", "lr", "rf", "mlp"]:
        sub = tk_f[tk_f["model"] == name].set_index("k_label").loc[fracs]
        axes[0].plot(fracs, sub["Precision_at_K"] * 100, marker="o", color=MODEL_COLORS[name], linewidth=2, label=MODEL_LABELS[name])
        axes[1].plot(fracs, sub["Lift_at_K"], marker="o", color=MODEL_COLORS[name], linewidth=2, label=MODEL_LABELS[name])
    axes[0].set_ylabel("Precision@K (%)")
    axes[0].set_xlabel("Tỷ lệ đơn ưu tiên rà soát (K/N)")
    axes[0].set_title("Precision@K trên Frozen Test")
    axes[0].set_ylim(50, 103)
    axes[0].legend(fontsize=8.5)
    axes[1].axhline(1.0, color="#6b7280", linestyle="--", linewidth=1)
    axes[1].set_ylabel("Lift@K (gấp bao nhiêu lần ngẫu nhiên)")
    axes[1].set_xlabel("Tỷ lệ đơn ưu tiên rà soát (K/N)")
    axes[1].set_title("Lift@K trên Frozen Test")
    axes[1].legend(fontsize=8.5)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "topk_test.png")
    plt.close(fig)

    # 12. Feature importance (RF) & Logistic Regression top coefficients
    rf_imp = pd.read_csv(TABLES_DIR / "rf_feature_importance.csv").head(15).sort_values("importance")
    lr_coef = pd.read_csv(TABLES_DIR / "lr_coefficients.csv").head(15).sort_values("coef")
    fig, axes = plt.subplots(1, 2, figsize=(13.5, 5.2))
    axes[0].barh(rf_imp["feature"].str.replace("num__", "").str.replace("cat__", ""), rf_imp["importance"], color="#059669")
    axes[0].set_title("Top 15 đặc trưng quan trọng — Random Forest (Gini)")
    axes[0].set_xlabel("Mức giảm độ hỗn tạp Gini chuẩn hóa")
    colors_lr = ["#dc2626" if v > 0 else "#2563eb" for v in lr_coef["coef"]]
    axes[1].barh(lr_coef["feature"].str.replace("num__", "").str.replace("cat__", ""), lr_coef["coef"], color=colors_lr)
    axes[1].axvline(0, color="#111827", linewidth=1)
    axes[1].set_title("Top 15 hệ số hồi quy — Logistic Regression (đỏ: tăng trễ)")
    axes[1].set_xlabel("Trọng số β (log-odds)")
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "feature_importance_and_lr_coefs.png")
    plt.close(fig)

    # 13. Metrics comparison bar chart
    mdf = eval_out["metrics_df"]
    compare_cols = ["ROC_AUC", "AP", "accuracy", "balanced_accuracy", "f1", "mcc"]
    col_vi = ["ROC-AUC", "AP", "Accuracy", "Balanced Acc", "F1-score", "MCC"]
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    x = np.arange(len(compare_cols))
    w = 0.2
    for idx, name in enumerate(["dummy", "lr", "rf", "mlp"]):
        vals = mdf.loc[mdf["model"] == name, compare_cols].to_numpy().ravel()
        bars = ax.bar(x + (idx - 1.5) * w, vals, w, color=MODEL_COLORS[name], label=MODEL_LABELS[name])
    ax.set_xticks(x)
    ax.set_xticklabels(col_vi)
    ax.set_ylim(-0.05, 1.05)
    ax.axhline(0, color="#111827", linewidth=0.8)
    ax.set_title("So sánh 4 mô hình trên Frozen Test (ngưỡng chốt từ Validation)")
    ax.legend(ncol=4, loc="upper right", fontsize=9)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / "model_comparison_test.png")
    plt.close(fig)

    print(f"    Đã tạo {len(list(FIGURES_DIR.glob('*.png')))} biểu đồ PNG trong reports/figures/.")


def step5_verify_artifacts() -> None:
    print("[5/5] Xác thực nhất quán artifact bàn giao...")
    meta = json.loads((PROCESSED_DIR / "experiment_metadata.json").read_text(encoding="utf-8"))
    split_meta = json.loads((PROCESSED_DIR / "split_metadata.json").read_text(encoding="utf-8"))
    assert meta["split_id"] == split_meta["split_id"]
    assert sha256_file(PROCESSED_DIR / "orders_model_ready.csv") == split_meta["csv_sha256"]
    assert (MODELS_DIR / "champion.joblib").exists()
    print(f"    OK! split_id={meta['split_id']} | champion={meta['champion']} | test_n={meta['test_n']}")


def main() -> None:
    reset_old_outputs()
    _, orders_ready, _ = step1_clean_and_audit()
    splits, _, _, test_probs, exp_meta = step2_split_and_train(orders_ready)
    eval_out = step3_evaluate_frozen_test(splits, test_probs, exp_meta)
    step4_generate_figures(orders_ready, splits, eval_out, exp_meta)
    step5_verify_artifacts()
    print("\nHOÀN TẤT PIPELINE DATACO THÀNH CÔNG!")


if __name__ == "__main__":
    main()
