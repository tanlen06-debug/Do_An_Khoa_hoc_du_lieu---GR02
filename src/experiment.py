"""Giao thức thực nghiệm dùng chung cho 4 mô hình GR02 (DataCo Smart Supply Chain).

Mô hình:
- DummyClassifier (baseline prior)
- LogisticRegression (tuyến tính, chuẩn hóa L2)
- RandomForestClassifier (tập hợp cây quyết định)
- MLPClassifier (mạng nơ-ron nhiều lớp, chuẩn hóa L2 + early stopping)

Hỗ trợ Temporal Split có kiểm tra Label Maturity, khóa fingerprint SHA256,
bộ chỉ số phân loại + xếp hạng + hiệu chuẩn đầy đủ, Top-K và ECE.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    log_loss,
    matthews_corrcoef,
    precision_score,
    recall_score,
    roc_auc_score,
)

# Bộ đặc trưng an toàn tại mốc đặt đơn t0 = order date (DateOrders) trên DataCo.
NUMERIC_FEATURES = [
    "order_month",
    "order_weekday",
    "order_hour",
    "n_items",
    "total_quantity",
    "total_sales",
    "total_order_value",
    "total_discount",
    "avg_discount_rate",
    "avg_unit_price",
    "n_categories",
]
CATEGORY_FEATURES = [
    "shipping_mode",
    "payment_type",
    "customer_segment",
    "market",
    "order_region",
    "primary_department",
]
SAFE_FEATURES = NUMERIC_FEATURES + CATEGORY_FEATURES
PROTOCOL_VERSION = "gr02-dataco-temporal-v1"
PREDICTION_TIME = "order_date"
THRESHOLDS = np.linspace(0.10, 0.90, 17)
PROB_EPS = 1e-15


def get_shared_splits(
    processed_dir: Path,
    *,
    time_col: str = "order_date",
    outcome_col: str = "shipping_date",
    features: list[str] | None = None,
    protocol_version: str = PROTOCOL_VERSION,
) -> dict:
    """Sử dụng chung một dữ liệu/split theo thời gian cho tất cả mô hình.

    Tạo split_manifest.csv / split_metadata.json ở lần đầu. Sau đó kiểm tra
    fingerprint SHA256 và danh sách order_id; nếu dữ liệu đổi, raise ValueError.
    """
    processed_dir = Path(processed_dir)
    path = processed_dir / "orders_model_ready.csv"
    if not path.exists():
        raise FileNotFoundError(
            "Thiếu orders_model_ready.csv. Hãy chạy pipeline DataCo (src/pipeline_dataco.py) trước."
        )
    used_features = list(SAFE_FEATURES if features is None else features)
    raw_hash = hashlib.sha256(path.read_bytes()).hexdigest()
    df = pd.read_csv(path, dtype={"order_id": "string"})
    must = {"order_id", "is_late", time_col, outcome_col} | set(used_features)
    missing = sorted(must - set(df.columns))
    if missing:
        raise ValueError(f"Thiếu cột dữ liệu chung: {missing}")
    if df["order_id"].isna().any() or df["order_id"].duplicated().any():
        raise ValueError("Dữ liệu sau merge phải có order_id unique, không null")

    df[time_col] = pd.to_datetime(df[time_col], errors="coerce")
    df[outcome_col] = pd.to_datetime(df[outcome_col], errors="coerce")
    df["is_late"] = pd.to_numeric(df["is_late"], errors="coerce")
    df = (
        df.loc[
            df[time_col].notna()
            & df[outcome_col].notna()
            & df["is_late"].isin([0, 1])
        ]
        .sort_values([time_col, "order_id"])
        .reset_index(drop=True)
    )
    if len(df) < 30:
        raise ValueError("Dữ liệu có nhãn quá ít để chia 3 tập")

    a, b = int(len(df) * 0.70), int(len(df) * 0.85)
    raw_train, raw_val, test = df.iloc[:a], df.iloc[a:b], df.iloc[b:]
    validation_start = raw_val[time_col].min()
    test_start = test[time_col].min()

    # Label maturity: không học từ đơn chưa hoàn tất giao hàng tại thời điểm cutoff.
    train = raw_train.loc[raw_train[outcome_col] < validation_start].copy()
    val = raw_val.loc[raw_val[outcome_col] < test_start].copy()
    test = test.copy()

    if min(len(train), len(val), len(test)) <= 0:
        raise ValueError("Một tập bị rỗng sau lọc nhãn trưởng thành; kiểm tra cutoff")
    if train["is_late"].nunique() != 2 or val["is_late"].nunique() != 2:
        raise ValueError("Train/Validation thiếu lớp dương hoặc âm")
    if not (train.order_id.is_unique and val.order_id.is_unique and test.order_id.is_unique):
        raise ValueError("Trùng order_id trong split")
    if (
        set(train.order_id) & set(val.order_id)
        or set(train.order_id) & set(test.order_id)
        or set(val.order_id) & set(test.order_id)
    ):
        raise ValueError("Order xuất hiện ở nhiều tập")

    manifest = pd.concat(
        [
            part[["order_id"]].assign(split=name)
            for name, part in [("train", train), ("validation", val), ("test", test)]
        ],
        ignore_index=True,
    )
    spec = {
        "protocol": protocol_version,
        "prediction_time": time_col,
        "outcome_time": outcome_col,
        "csv_sha256": raw_hash,
        "features": used_features,
        "train_start": train[time_col].min().isoformat(),
        "train_end": train[time_col].max().isoformat(),
        "validation_start": validation_start.isoformat(),
        "validation_end": val[time_col].max().isoformat(),
        "test_start": test_start.isoformat(),
        "test_end": test[time_col].max().isoformat(),
        "n_train": len(train),
        "n_validation": len(val),
        "n_test": len(test),
        "excluded_train_unmatured": len(raw_train) - len(train),
        "excluded_validation_unmatured": len(raw_val) - len(val),
        "train_late_rate": round(float(train["is_late"].mean()), 6),
        "validation_late_rate": round(float(val["is_late"].mean()), 6),
        "test_late_rate": round(float(test["is_late"].mean()), 6),
    }
    split_id = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:20]
    spec["split_id"] = split_id

    manifest_file = processed_dir / "split_manifest.csv"
    metadata_file = processed_dir / "split_metadata.json"
    if manifest_file.exists() != metadata_file.exists():
        raise ValueError("Thiếu một trong hai file split, yêu cầu kiểm tra")
    if metadata_file.exists():
        previous = json.loads(metadata_file.read_text(encoding="utf-8"))
        previous_manifest = pd.read_csv(manifest_file, dtype={"order_id": "string"})
        if previous != spec or not previous_manifest.equals(manifest):
            raise ValueError(
                "Dữ liệu/split đã thay đổi so với bản nhóm chốt. "
                "KHÔNG tự sửa file manifest; hãy kiểm tra phiên bản dữ liệu."
            )
    else:
        processed_dir.mkdir(parents=True, exist_ok=True)
        manifest.to_csv(manifest_file, index=False)
        metadata_file.write_text(
            json.dumps(spec, indent=2, ensure_ascii=False), encoding="utf-8"
        )
    return {"train": train, "val": val, "test": test, "metadata": spec}


def classification_metrics(y_true, y_score, threshold: float) -> dict:
    """Tính trọn bộ chỉ số xếp hạng, hiệu chuẩn và phân loại theo ngưỡng."""
    y = np.asarray(y_true, dtype=int)
    scores = np.asarray(y_score, dtype=float)
    if not np.isfinite(scores).all() or not ((0 <= scores) & (scores <= 1)).all():
        raise ValueError("Xác suất phải trong [0,1]")
    clipped = np.clip(scores, PROB_EPS, 1.0 - PROB_EPS)
    predicted = (scores >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, predicted, labels=[0, 1]).ravel()
    specificity = float(tn / (tn + fp)) if (tn + fp) else 0.0
    both_classes = len(np.unique(y)) == 2
    roc_auc = float(roc_auc_score(y, scores)) if both_classes else float("nan")
    return {
        "ROC_AUC": roc_auc,
        "AP": float(average_precision_score(y, scores)),
        "log_loss": float(log_loss(y, clipped, labels=[0, 1])),
        "brier_score": float(brier_score_loss(y, scores)),
        "accuracy": float(accuracy_score(y, predicted)),
        "balanced_accuracy": float(balanced_accuracy_score(y, predicted)),
        "precision": float(precision_score(y, predicted, zero_division=0)),
        "recall": float(recall_score(y, predicted, zero_division=0)),
        "specificity": specificity,
        "f1": float(f1_score(y, predicted, zero_division=0)),
        "mcc": float(matthews_corrcoef(y, predicted)),
        "TP": int(tp),
        "FP": int(fp),
        "FN": int(fn),
        "TN": int(tn),
        "threshold": float(threshold),
    }


def choose_threshold_on_validation(y_true, y_score) -> dict:
    """Chỉ dùng Validation. Chọn F1 lớn nhất, hòa thì ít FP hơn rồi ngưỡng nhỏ hơn."""
    candidates = [classification_metrics(y_true, y_score, float(t)) for t in THRESHOLDS]
    return sorted(
        candidates, key=lambda item: (-item["f1"], item["FP"], item["threshold"])
    )[0]


def choose_mcc_threshold_on_validation(y_true, y_score) -> dict:
    """Chỉ dùng Validation. Chọn ngưỡng tối ưu hóa MCC để đối chiếu với F1."""
    candidates = [classification_metrics(y_true, y_score, float(t)) for t in THRESHOLDS]
    return sorted(
        candidates, key=lambda item: (-item["mcc"], item["FP"], item["threshold"])
    )[0]


def calibration_bins(y_true, y_score, n_bins: int = 10) -> tuple[pd.DataFrame, float]:
    """Tính bảng reliability curve (equal-width bins) và ECE (Expected Calibration Error)."""
    y = np.asarray(y_true, dtype=int)
    scores = np.asarray(y_score, dtype=float)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    rows = []
    ece = 0.0
    n = len(y)
    for i in range(n_bins):
        lo, hi = edges[i], edges[i + 1]
        if i == n_bins - 1:
            mask = (scores >= lo) & (scores <= hi)
        else:
            mask = (scores >= lo) & (scores < hi)
        cnt = int(mask.sum())
        if cnt == 0:
            rows.append({
                "bin_index": i + 1,
                "bin_low": round(float(lo), 2),
                "bin_high": round(float(hi), 2),
                "count": 0,
                "mean_pred": np.nan,
                "empirical_rate": np.nan,
                "abs_gap": np.nan,
            })
            continue
        mean_pred = float(scores[mask].mean())
        emp_rate = float(y[mask].mean())
        gap = abs(mean_pred - emp_rate)
        ece += (cnt / n) * gap
        rows.append({
            "bin_index": i + 1,
            "bin_low": round(float(lo), 2),
            "bin_high": round(float(hi), 2),
            "count": cnt,
            "mean_pred": mean_pred,
            "empirical_rate": emp_rate,
            "abs_gap": gap,
        })
    return pd.DataFrame(rows), float(ece)


def precision_recall_at_k(y_true, y_score, k: int) -> dict:
    """Tính Precision@K, Recall@K và Lift@K với sắp xếp ổn định."""
    y, score = np.asarray(y_true, dtype=int), np.asarray(y_score, dtype=float)
    if not 1 <= k <= len(y):
        raise ValueError("K nằm trong khoảng 1..N")
    top = np.argsort(-score, kind="stable")[:k]
    tp = int(y[top].sum())
    base_rate = float(y.mean()) if len(y) else 0.0
    p_at_k = tp / k
    lift = (p_at_k / base_rate) if base_rate > 0 else 0.0
    return {
        "K": int(k),
        "fraction_K": k / len(y),
        "TP_at_K": tp,
        "FP_at_K": int(k - tp),
        "Precision_at_K": p_at_k,
        "Recall_at_K": tp / int(y.sum()) if y.sum() else 0.0,
        "Lift_at_K": lift,
    }
