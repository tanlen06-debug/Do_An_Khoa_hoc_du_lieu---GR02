# Hợp đồng dữ liệu và nhãn — GR02 (DataCo Smart Supply Chain)

**Nguồn:** [DataCo Smart Supply Chain for Big Data Analysis](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis) (Mendeley Data DOI: `10.17632/8gx2fvg2k6.5`), giai đoạn 01/2015–01/2018.

## 1. Cấp dữ liệu (Grain)
- Raw CSV `DataCoSupplyChainDataset.csv` (`encoding="latin1"`) có **180.519 dòng chi tiết sản phẩm × 53 cột**.
- Bảng chuẩn huấn luyện phải có **đúng 1 hàng cho mỗi `order_id`** (**65.752** đơn duy nhất trước khi lọc nhãn, **62.897** đơn hợp lệ sau khi loại hủy/gian lận).
- Kiểm tra `order_consistency_audit.csv` xác nhận **0 xung đột** trên cả 12 trường cấp đơn hàng.

## 2. Mốc dự báo ($t_0$)
- `t0 = order date (DateOrders)`: mọi đặc trưng đưa vào ma trận `X` bắt buộc tồn tại tại thời điểm khách hàng đặt đơn.

## 3. Chính sách nhãn (`is_late`)
- Loại bỏ `CANCELED` và `SUSPECTED_FRAUD` (gán `pd.NA`), vì trong dữ liệu gốc chúng bị gắn `Shipping canceled` và `Late_delivery_risk = 0` chứ không phải giao đúng hạn thực sự.
- Với **62.897 đơn hợp lệ**: `is_late = 1` (**36.048 = 57,31%**) và `is_late = 0` (**26.849 = 42,69%**).

## 4. Whitelist 17 đặc trưng hợp lệ (`SAFE_FEATURES`)
- **11 biến số:** `order_month`, `order_weekday`, `order_hour`, `n_items`, `total_quantity`, `total_sales`, `total_order_value`, `total_discount`, `avg_discount_rate`, `avg_unit_price`, `n_categories`.
- **6 biến phân loại:** `shipping_mode`, `payment_type`, `customer_segment`, `market`, `order_region`, `primary_department`.

## 5. Cấm tuyệt đối đưa vào `X`
- `Delivery Status` (trùng 100% nhãn), `Days for shipping (real)`, `shipping date (DateOrders)` (chỉ dùng kiểm tra Label Maturity), `Order Status` (chỉ dùng lọc nhãn).
- `Days for shipment (scheduled)` (đa cộng tuyến 1-1 với `Shipping Mode`).
- `Benefit per order`, `Order Profit Per Order`, `Order Item Profit Ratio` (đối soát kế toán hậu đơn — loại thận trọng).
- `Product Description` (thiếu 100%), `Order Zipcode` (thiếu 86,24%), toàn bộ thông tin PII/URL/hằng số.
