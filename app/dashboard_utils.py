"""Các hàm hỗ trợ thuần, kiểm thử được cho Dashboard Streamlit GR02 (DataCo).

Không huấn luyện mô hình hay chỉnh ngưỡng trong ứng dụng demo.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np
import pandas as pd

from src.experiment import CATEGORY_FEATURES, NUMERIC_FEATURES, PREDICTION_TIME, SAFE_FEATURES

BASELINE_FEATURES = list(SAFE_FEATURES)
MODEL_OWNERS = {
    "dummy": "Trúc Chi",
    "lr": "Nhóm GR02 (bổ sung Toán–ML)",
    "rf": "Ngọc Lan",
    "mlp": "Tấn Lên",
}
UNKNOWN_CATEGORY = "Không rõ"


def sha256_file(path: Path) -> str:
    sha = hashlib.sha256()
    with Path(path).open("rb") as source:
        for part in iter(lambda: source.read(1024 * 1024), b""):
            sha.update(part)
    return sha.hexdigest()


def prepare_eda_data(source: pd.DataFrame) -> pd.DataFrame:
    """Chuẩn hóa dữ liệu cấp đơn hàng DataCo phục vụ EDA hồi cứu."""
    required = {"order_id", "is_late", "order_date", "shipping_mode", "market"}
    missing = sorted(required - set(source.columns))
    if missing:
        raise ValueError(f"Dữ liệu EDA thiếu cột bắt buộc: {missing}")
    df = source.copy()
    if df["order_id"].isna().any() or not df["order_id"].is_unique:
        raise ValueError("Dữ liệu EDA yêu cầu mỗi order_id duy nhất và không rỗng")
    label = pd.to_numeric(df["is_late"], errors="coerce")
    if label.isna().any() or not label.isin([0, 1]).all():
        raise ValueError("is_late phải là nhãn nhị phân 0 hoặc 1 cho mọi đơn hàng")
    df["is_late"] = label.astype(int)
    df["order_datetime"] = pd.to_datetime(df["order_date"], errors="coerce")
    if df["order_datetime"].notna().sum() == 0:
        raise ValueError("Phân tích theo tháng yêu cầu ít nhất một order_date hợp lệ")
    df["order_ym"] = df["order_datetime"].dt.to_period("M").astype("string")
    df["order_hour_num"] = pd.to_numeric(
        df["order_hour"] if "order_hour" in df.columns else df["order_datetime"].dt.hour,
        errors="coerce",
    )
    df["is_afternoon_label"] = np.where(
        df["order_hour_num"] >= 12, "Chiều/Tối (12–23h)", "Sáng (0–11h)"
    )
    for col in ["shipping_mode", "market", "order_region", "primary_department"]:
        if col in df.columns:
            df[col] = df[col].astype("string").fillna(UNKNOWN_CATEGORY)
    if "total_order_value" in df.columns:
        df["total_order_value"] = pd.to_numeric(df["total_order_value"], errors="coerce")
    return df


def eda_kpis(df: pd.DataFrame) -> dict:
    n = len(df)
    late = int(df["is_late"].sum())
    return {"orders": n, "late": late, "on_time": n - late, "late_rate": late / n if n else 0.0}


def eda_by_group(df: pd.DataFrame, column: str, min_orders: int = 1) -> pd.DataFrame:
    if column not in df.columns:
        return pd.DataFrame(columns=[column, "orders", "late_orders", "late_rate"])
    grouped = (
        df.groupby(column, as_index=False)
        .agg(orders=("order_id", "nunique"), late_orders=("is_late", "sum"))
    )
    grouped = grouped.loc[grouped["orders"] >= min_orders].copy()
    grouped["late_rate"] = grouped["late_orders"] / grouped["orders"]
    return grouped.sort_values(["orders", column], ascending=[False, True])


def eda_by_month(df: pd.DataFrame) -> pd.DataFrame:
    monthly = (
        df.dropna(subset=["order_ym"])
        .groupby("order_ym", as_index=False)
        .agg(orders=("order_id", "nunique"), late_orders=("is_late", "sum"))
        .sort_values("order_ym")
    )
    monthly["late_rate"] = monthly["late_orders"] / monthly["orders"]
    return monthly


def eda_by_sla_cutoff(df: pd.DataFrame) -> pd.DataFrame:
    grouped = (
        df.groupby(["shipping_mode", "is_afternoon_label"], as_index=False)
        .agg(orders=("order_id", "nunique"), late_orders=("is_late", "sum"))
    )
    grouped["late_rate"] = grouped["late_orders"] / grouped["orders"]
    return grouped


def validate_experiment_metadata(
    metadata: dict, split_metadata: dict, whitelist: list[str], dataset_sha256: str
) -> tuple[str, float]:
    """Xác thực toàn vẹn giữa mô hình champion, split_id, SHA256 và ngưỡng Validation."""
    champion = metadata.get("champion")
    if champion not in {"lr", "rf", "mlp"}:
        raise ValueError("Champion phải là một trong các mô hình học được: lr, rf hoặc mlp")
    if metadata.get("prediction_time") != PREDICTION_TIME:
        raise ValueError(f"Mốc dự báo phải là {PREDICTION_TIME}")
    if whitelist != BASELINE_FEATURES or metadata.get("features") != whitelist:
        raise ValueError("Danh sách feature whitelist không khớp với metadata mô hình")
    if not split_metadata.get("split_id") or metadata.get("split_id") != split_metadata["split_id"]:
        raise ValueError("split_id trong metadata không khớp với split đã khóa")
    if split_metadata.get("csv_sha256") != dataset_sha256:
        raise ValueError("SHA256 dữ liệu model-ready không khớp với split_metadata.json")
    if metadata.get("split_metadata", {}).get("csv_sha256") != dataset_sha256:
        raise ValueError("SHA256 dữ liệu không khớp với experiment_metadata.json")
    threshold = metadata.get("chosen_threshold")
    from_val = metadata.get("thresholds_from_val", {}).get(champion)
    try:
        threshold = float(threshold)
        from_val = float(from_val)
    except (TypeError, ValueError) as exc:
        raise ValueError("Thiếu ngưỡng tối ưu từ tập Validation") from exc
    if not (np.isfinite(threshold) and 0 <= threshold <= 1 and np.isclose(threshold, from_val, atol=1e-12)):
        raise ValueError("Ngưỡng của champion phải khớp chính xác với ngưỡng chốt trên Validation")
    return champion, threshold


def frozen_test_rows(df: pd.DataFrame, manifest: pd.DataFrame, test_n: int | None) -> pd.DataFrame:
    required = {"order_id", "split"}
    if not required.issubset(manifest.columns):
        raise ValueError("split_manifest.csv thiếu order_id hoặc split")
    if manifest["order_id"].isna().any() or manifest["order_id"].duplicated().any():
        raise ValueError("split_manifest.csv có order_id rỗng hoặc trùng")
    selected = manifest.loc[manifest["split"] == "test", "order_id"].astype(str)
    if selected.empty or (test_n is not None and len(selected) != int(test_n)):
        raise ValueError("Số lượng đơn Test không khớp với metadata")
    available = df.set_index(df["order_id"].astype(str), drop=False)
    missing = selected.loc[~selected.isin(available.index)]
    if len(missing):
        raise ValueError(f"Thiếu {len(missing)} đơn hàng Test trong dữ liệu EDA")
    return available.loc[selected.to_list()].reset_index(drop=True)


def scoring_features(source: pd.DataFrame, whitelist: list[str]) -> pd.DataFrame:
    """Chỉ trích xuất đúng 17 đặc trưng t0 đã duyệt; tuyệt đối không nhận nhãn hay biến hậu nghiệm."""
    required = ["order_id", *whitelist]
    missing = [col for col in required if col not in source.columns]
    if missing:
        raise ValueError(f"Dữ liệu chấm điểm thiếu các cột: {missing}")
    if source.empty or source["order_id"].isna().any() or not source["order_id"].is_unique:
        raise ValueError("Cần ít nhất 1 đơn hàng với order_id duy nhất, không rỗng")
    if whitelist != BASELINE_FEATURES:
        raise ValueError("Danh sách whitelist không khớp với 17 đặc trưng DataCo chuẩn")

    x = source.loc[:, whitelist].copy()
    for name in NUMERIC_FEATURES:
        original = x[name]
        cleaned = pd.to_numeric(original, errors="coerce")
        if (original.notna() & cleaned.isna()).any():
            raise ValueError(f"{name} chứa giá trị không phải số")
        if np.isinf(cleaned.dropna().to_numpy(dtype=float)).any():
            raise ValueError(f"{name} chứa giá trị vô cực")
        x[name] = cleaned

    bounds = [
        ("order_month", 1, 12),
        ("order_weekday", 0, 6),
        ("order_hour", 0, 23),
        ("n_items", 1, None),
        ("total_quantity", 1, None),
        ("total_sales", 0, None),
        ("total_order_value", 0, None),
        ("total_discount", 0, None),
        ("avg_discount_rate", 0, 1),
        ("avg_unit_price", 0, None),
        ("n_categories", 1, None),
    ]
    for col, lo, hi in bounds:
        vals = x[col].dropna()
        if lo is not None and vals.lt(lo).any():
            raise ValueError(f"{col} phải >= {lo}")
        if hi is not None and vals.gt(hi).any():
            raise ValueError(f"{col} phải <= {hi}")

    for col in CATEGORY_FEATURES:
        s = x[col].astype("string").str.strip()
        s = s.mask(s.eq(""))
        x[col] = s.to_numpy(dtype=object, na_value=np.nan)
    return x


def rank_top_k(
    source: pd.DataFrame, probabilities: np.ndarray, threshold: float, k: int
) -> pd.DataFrame:
    """Xếp hạng Top-K đơn rủi ro cao (không kèm nhãn thật y_true)."""
    score = np.asarray(probabilities, dtype=float).ravel()
    if len(score) != len(source) or not len(score):
        raise ValueError("Số xác suất không khớp số lượng đơn hàng")
    if not np.isfinite(score).all() or ((score < 0) | (score > 1)).any():
        raise ValueError("Xác suất phải hữu hạn và nằm trong [0, 1]")
    if not 1 <= int(k) <= len(score):
        raise ValueError("K phải nằm trong [1, số đơn]")

    cols = {"order_id": source["order_id"].astype(str).to_numpy(), "risk_probability": score}
    if "shipping_mode" in source.columns:
        cols["shipping_mode"] = source["shipping_mode"].astype(str).to_numpy()
    if "market" in source.columns:
        cols["market"] = source["market"].astype(str).to_numpy()
    if "order_hour" in source.columns:
        cols["order_hour"] = source["order_hour"].to_numpy()

    ranking = pd.DataFrame(cols).sort_values(
        ["risk_probability", "order_id"], ascending=[False, True], kind="stable"
    ).head(int(k)).reset_index(drop=True)
    ranking.insert(0, "rank", np.arange(1, len(ranking) + 1))
    ranking["warning"] = np.where(
        ranking["risk_probability"] >= threshold, "Cảnh báo giao trễ", "Dưới ngưỡng cảnh báo"
    )
    return ranking
