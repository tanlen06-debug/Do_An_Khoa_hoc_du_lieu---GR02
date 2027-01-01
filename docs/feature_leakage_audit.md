# Kiểm toán rò rỉ dữ liệu (*Leakage Audit*) — DataCo Smart Supply Chain

- **Mốc dự báo ($t_0$):** `order date (DateOrders)` (ngay khi khách đặt đơn).
- **17 đặc trưng được phê duyệt (`SAFE_FEATURES`):** xem chi tiết tại [`reports/tables/feature_registry.csv`](../reports/tables/feature_registry.csv).
- **Biến rò rỉ trực tiếp bị loại bỏ:**
  - `Delivery Status`: ánh xạ 100% sang `Late_delivery_risk` (`Late delivery` ↔ `1`, còn lại ↔ `0`).
  - `Days for shipping (real)`: số ngày vận chuyển thực tế sau giao hàng.
  - `shipping date (DateOrders)`: chỉ dùng kiểm tra **Label Maturity**, cấm đưa vào `X`.
  - `Order Status`: chỉ dùng loại `CANCELED` và `SUSPECTED_FRAUD` khi gán nhãn.
- **Biến đa cộng tuyến / thiếu nặng / thận trọng bị loại:**
  - `Days for shipment (scheduled)`: ánh xạ 1-1 với `Shipping Mode`.
  - `Product Description` (thiếu 100%), `Order Zipcode` (thiếu 86,24%).
  - `Benefit per order`, `Order Profit Per Order`, `Order Item Profit Ratio` (chỉ tiêu lợi nhuận đối soát sau đơn).
- **Kiểm chứng chống leakage bằng Ablation Study:** khi loại `shipping_mode`, cả Logistic Regression (`ROC-AUC = 0,5231`, `MCC = 0,0116`) và Random Forest (`ROC-AUC = 0,5229`, `MCC = -0,0061`) đều quay về mức ngẫu nhiên — khẳng định không tồn tại rò rỉ ẩn trong 16 đặc trưng còn lại.
