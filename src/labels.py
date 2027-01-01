"""Nhãn giao trễ ở cấp ngày lịch (Olist cũ) và DataCo Smart Supply Chain.

Không bao giờ đưa đầu ra hàm tạo nhãn hoặc biến trạng thái hậu nghiệm vào ma trận X.
"""

from __future__ import annotations

import pandas as pd


REQUIRED = {
    "order_status",
    "order_approved_at",
    "order_delivered_customer_date",
    "order_estimated_delivery_date",
}

DATACO_EXCLUDED_STATUSES = frozenset({"CANCELED", "SUSPECTED_FRAUD"})


def make_late_label(orders: pd.DataFrame) -> pd.Series:
    """Tạo nhãn nullable Int64: 1=trễ, 0=đúng hạn, NA=chưa xác định.

    Chỉ gán nhãn cho đơn delivered đã phê duyệt, có cả ngày giao thực
    và ngày dự kiến. Không suy luận kết quả cho đơn bị hủy/chưa giao.
    """
    missing = REQUIRED.difference(orders.columns)
    if missing:
        raise ValueError(f"Thiếu cột để tạo nhãn: {sorted(missing)}")
    actual = pd.to_datetime(orders["order_delivered_customer_date"], errors="coerce")
    estimated = pd.to_datetime(orders["order_estimated_delivery_date"], errors="coerce")
    approved = pd.to_datetime(orders["order_approved_at"], errors="coerce")
    eligible = (
        orders["order_status"].eq("delivered")
        & approved.notna() & actual.notna() & estimated.notna()
    )
    labels = pd.Series(pd.NA, index=orders.index, dtype="Int64", name="is_late")
    labels.loc[eligible] = (
        actual.loc[eligible].dt.normalize()
        > estimated.loc[eligible].dt.normalize()
    ).astype("int64")
    return labels


def make_dataco_late_label(orders: pd.DataFrame) -> pd.Series:
    """Tạo nhãn nhị phân nullable Int64 cho dữ liệu cấp đơn hàng DataCo.

    - Loại trừ đơn `CANCELED` và `SUSPECTED_FRAUD` (gán `pd.NA`), vì trong
      DataCo các đơn này có `Delivery Status = Shipping canceled` và bị mã hóa
      `Late_delivery_risk = 0`, không phải giao đúng hạn thực sự.
    - Các đơn hợp lệ còn lại giữ nhãn hồi cứu `Late_delivery_risk` ∈ {0, 1}.
    """
    required = {"order_status", "late_delivery_risk", "order_date", "shipping_date"}
    missing = required.difference(orders.columns)
    if missing:
        raise ValueError(f"Thiếu cột DataCo để tạo nhãn: {sorted(missing)}")
    order_dt = pd.to_datetime(orders["order_date"], errors="coerce")
    ship_dt = pd.to_datetime(orders["shipping_date"], errors="coerce")
    raw_label = pd.to_numeric(orders["late_delivery_risk"], errors="coerce")
    eligible = (
        ~orders["order_status"].isin(DATACO_EXCLUDED_STATUSES)
        & order_dt.notna()
        & ship_dt.notna()
        & raw_label.isin([0, 1])
    )
    labels = pd.Series(pd.NA, index=orders.index, dtype="Int64", name="is_late")
    labels.loc[eligible] = raw_label.loc[eligible].astype("int64")
    return labels
