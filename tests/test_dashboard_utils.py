"""Kiểm thử hợp đồng Dashboard Streamlit GR02 (DataCo, không cần file raw lớn)."""

import numpy as np
import pandas as pd
import pytest

from app.dashboard_utils import (
    BASELINE_FEATURES,
    eda_by_group,
    eda_by_month,
    eda_by_sla_cutoff,
    eda_kpis,
    frozen_test_rows,
    prepare_eda_data,
    rank_top_k,
    scoring_features,
    validate_experiment_metadata,
)


def example_data():
    return pd.DataFrame({
        "order_id": ["a", "b", "c", "d"],
        "is_late": [1, 0, 1, 0],
        "order_date": ["2017-01-01 09:00", "2017-01-15 10:00", "2017-02-02 15:00", "2017-02-14 08:00"],
        "order_month": [1, 1, 2, 2],
        "order_weekday": [6, 6, 3, 1],
        "order_hour": [9, 10, 15, 8],
        "n_items": [1, 2, 1, 3],
        "total_quantity": [1, 3, 2, 4],
        "total_sales": [100.0, 200.0, 150.0, 400.0],
        "total_order_value": [90.0, 180.0, 140.0, 360.0],
        "total_discount": [10.0, 20.0, 10.0, 40.0],
        "avg_discount_rate": [0.1, 0.1, 0.067, 0.1],
        "avg_unit_price": [100.0, 66.7, 75.0, 100.0],
        "n_categories": [1, 2, 1, 2],
        "shipping_mode": ["First Class", "Standard Class", "Same Day", "Same Day"],
        "payment_type": ["DEBIT", "CASH", "PAYMENT", "TRANSFER"],
        "customer_segment": ["Consumer", "Corporate", "Home Office", "Consumer"],
        "market": ["Europe", "LATAM", "Pacific Asia", "Europe"],
        "order_region": ["Western Europe", "South America", "Southeast Asia", "Northern Europe"],
        "primary_department": ["Apparel", "Fan Shop", "Technology", "Golf"],
        "delivery_status": ["Late delivery", "Shipping on time", "Late delivery", "Advance shipping"],  # leakage col MUST be ignored
    })


def valid_meta():
    split = {"split_id": "split-dataco", "csv_sha256": "abcdef"}
    experiment = {
        "champion": "rf",
        "prediction_time": "order_date",
        "split_id": "split-dataco",
        "features": BASELINE_FEATURES.copy(),
        "split_metadata": split.copy(),
        "thresholds_from_val": {"rf": 0.45, "lr": 0.50, "mlp": 0.45},
        "chosen_threshold": 0.45,
        "test_n": 2,
    }
    return experiment, split


def test_eda_statistics_are_order_level():
    eda = prepare_eda_data(example_data())
    assert eda_kpis(eda) == {"orders": 4, "late": 2, "on_time": 2, "late_rate": 0.5}
    months = eda_by_month(eda)
    assert months["orders"].tolist() == [2, 2]
    sla = eda_by_sla_cutoff(eda)
    assert int(sla["orders"].sum()) == 4
    assert eda_by_group(eda, "market", min_orders=1)["orders"].sum() == 4
    assert eda_by_group(eda, "market", min_orders=30).empty


def test_eda_rejects_duplicates_and_invalid_labels():
    dup = pd.concat([example_data(), example_data().iloc[[0]]])
    with pytest.raises(ValueError, match="duy nhất"):
        prepare_eda_data(dup)
    bad = example_data()
    bad.loc[0, "is_late"] = 2
    with pytest.raises(ValueError, match="nhị phân"):
        prepare_eda_data(bad)


def test_metadata_validation():
    meta, split = valid_meta()
    assert validate_experiment_metadata(meta, split, BASELINE_FEATURES.copy(), "abcdef") == ("rf", 0.45)
    with pytest.raises(ValueError, match="SHA256"):
        validate_experiment_metadata(meta, split, BASELINE_FEATURES.copy(), "wrong")
    with pytest.raises(ValueError, match="Validation"):
        validate_experiment_metadata({**meta, "chosen_threshold": 0.70}, split, BASELINE_FEATURES.copy(), "abcdef")
    with pytest.raises(ValueError, match="Champion"):
        validate_experiment_metadata({**meta, "champion": "dummy"}, split, BASELINE_FEATURES.copy(), "abcdef")
    with pytest.raises(ValueError, match="whitelist"):
        validate_experiment_metadata({**meta, "features": ["delivery_status"]}, split, BASELINE_FEATURES.copy(), "abcdef")


def test_frozen_test_and_scoring_whitelist():
    source = prepare_eda_data(example_data())
    manifest = pd.DataFrame({"order_id": ["c", "b", "a", "d"], "split": ["test", "validation", "train", "test"]})
    selected = frozen_test_rows(source, manifest, test_n=2)
    assert selected["order_id"].tolist() == ["c", "d"]

    x = scoring_features(source, BASELINE_FEATURES.copy())
    assert x.columns.tolist() == BASELINE_FEATURES
    assert "is_late" not in x and "delivery_status" not in x

    bad = source.copy()
    bad.loc[0, "order_hour"] = 25
    with pytest.raises(ValueError, match="<= 23"):
        scoring_features(bad, BASELINE_FEATURES.copy())


def test_topk_ranking():
    source = example_data()
    result = rank_top_k(source, np.array([0.2, 0.9, 0.9, 0.5]), 0.6, 3)
    assert result["order_id"].tolist() == ["b", "c", "d"]
    assert result["warning"].tolist() == ["Cảnh báo giao trễ", "Cảnh báo giao trễ", "Dưới ngưỡng cảnh báo"]
    assert "is_late" not in result.columns
    assert "delivery_status" not in result.columns
