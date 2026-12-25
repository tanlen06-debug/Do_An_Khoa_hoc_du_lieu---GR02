"""Kiểm thử chia tập đồng nhất DataCo và bộ chỉ số đầy đủ bằng dữ liệu tổng hợp."""
import numpy as np
import pandas as pd
import pytest

from src.experiment import (
    SAFE_FEATURES,
    calibration_bins,
    choose_mcc_threshold_on_validation,
    choose_threshold_on_validation,
    classification_metrics,
    get_shared_splits,
    precision_recall_at_k,
)


def _synthetic_dataco(n: int = 90) -> pd.DataFrame:
    dates = pd.date_range("2017-01-01", periods=n, freq="3D")
    return pd.DataFrame({
        "order_id": [f"id{i:03}" for i in range(n)],
        "is_late": [i % 2 for i in range(n)],
        "order_date": dates,
        "shipping_date": dates + pd.Timedelta(days=1),
        "order_month": dates.month,
        "order_weekday": dates.dayofweek,
        "order_hour": [i % 24 for i in range(n)],
        "n_items": np.ones(n, dtype=int),
        "total_quantity": np.ones(n, dtype=int) * 2,
        "total_sales": np.linspace(50, 500, n),
        "total_order_value": np.linspace(45, 450, n),
        "total_discount": np.linspace(5, 50, n),
        "avg_discount_rate": np.full(n, 0.1),
        "avg_unit_price": np.linspace(25, 225, n),
        "n_categories": np.ones(n, dtype=int),
        "shipping_mode": ["Standard Class" if i % 2 == 0 else "First Class" for i in range(n)],
        "payment_type": ["DEBIT"] * n,
        "customer_segment": ["Consumer"] * n,
        "market": ["Europe"] * n,
        "order_region": ["Western Europe"] * n,
        "primary_department": ["Apparel"] * n,
    })


def test_split_replay_and_change_detection(tmp_path):
    df = _synthetic_dataco(90)
    source = tmp_path / "orders_model_ready.csv"
    df.to_csv(source, index=False)
    first = get_shared_splits(tmp_path)
    second = get_shared_splits(tmp_path)
    assert first["metadata"]["split_id"] == second["metadata"]["split_id"]
    assert set(first["train"].order_id).isdisjoint(first["val"].order_id)
    assert set(first["val"].order_id).isdisjoint(first["test"].order_id)
    assert all(col in df.columns for col in SAFE_FEATURES)
    df.loc[0, "shipping_mode"] = "Same Day"
    df.to_csv(source, index=False)
    with pytest.raises(ValueError, match="đã thay đổi"):
        get_shared_splits(tmp_path)


def test_full_metrics_calibration_and_topk():
    y = [1, 0, 1, 0]
    score = [0.95, 0.2, 0.6, 0.1]
    result = classification_metrics(y, score, threshold=0.5)
    assert result["TP"] == 2 and result["FP"] == 0
    assert result["FN"] == 0 and result["TN"] == 2
    assert result["ROC_AUC"] == pytest.approx(1.0)
    assert result["AP"] == pytest.approx(1.0)
    assert result["accuracy"] == pytest.approx(1.0)
    assert result["balanced_accuracy"] == pytest.approx(1.0)
    assert result["mcc"] == pytest.approx(1.0)
    assert result["log_loss"] > 0 and result["brier_score"] < 0.1
    assert 0.1 <= choose_threshold_on_validation(y, score)["threshold"] <= 0.9
    assert 0.1 <= choose_mcc_threshold_on_validation(y, score)["threshold"] <= 0.9

    bins_df, ece = calibration_bins(y, score, n_bins=5)
    assert len(bins_df) == 5
    assert 0.0 <= ece <= 1.0

    k = precision_recall_at_k(y, score, 2)
    assert k["Precision_at_K"] == pytest.approx(1.0)
    assert k["Recall_at_K"] == pytest.approx(1.0)
    assert k["Lift_at_K"] == pytest.approx(2.0)
