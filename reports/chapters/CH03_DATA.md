# Chương 3 · Dữ liệu DataCo, làm sạch, nhãn, EDA và kiểm soát rò rỉ

---

## 3.1 Nguồn và cấu trúc dữ liệu gốc

- **Tên bộ dữ liệu:** *DataCo Smart Supply Chain for Big Data Analysis*
- **Nguồn chính thức:** [Kaggle Mirror](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis) · Nguồn gốc Mendeley Data (`DOI: 10.17632/8gx2fvg2k6.5`).
- **Tệp sử dụng:** `DataCoSupplyChainDataset.csv` (mã hóa `latin1`, dung lượng ~95,9 MB) và từ điển dữ liệu `DescriptionDataCoSupplyChain.csv`.
- **Quy mô gốc:** **180.519 dòng chi tiết sản phẩm × 53 cột**, bao gồm **65.752 `Order Id` duy nhất** trong giai đoạn **01/01/2015 – 31/01/2018** (`shipping date` từ 03/01/2015 – 06/02/2018, không có giá trị thiếu ở các mốc thời gian và nhãn).
- **Thiếu dữ liệu nặng:** `Product Description` thiếu 100% (180.519/180.519), `Order Zipcode` thiếu 86,24% (155.679/180.519), `Customer Lname` thiếu 8 dòng, `Customer Zipcode` thiếu 3 dòng.

Bảng hồ sơ đầy đủ từng cột được lưu tại [raw_column_profile.csv](../tables/raw_column_profile.csv) và [source_manifest.csv](../tables/source_manifest.csv).

---

## 3.2 Kiểm tra nhất quán & gom nhóm về cấp đơn hàng (`Order Id`)

Để tránh rò rỉ khi cùng một đơn hàng có nhiều dòng sản phẩm nằm rải rác giữa Train và Test, nhóm kiểm chứng tính nhất quán trên toàn bộ **12 trường cấp đơn** (`Late_delivery_risk`, `Delivery Status`, `Order Status`, `Shipping Mode`, `Days for shipment (scheduled)`, `order date (DateOrders)`, `shipping date (DateOrders)`, `Order Region`, `Order Country`, `Market`, `Customer Segment`, `Type`).

Kết quả tại [order_consistency_audit.csv](../tables/order_consistency_audit.csv): **0 / 65.752 đơn hàng** có giá trị mâu thuẫn giữa các dòng sản phẩm ở bất kỳ trường nào trong 12 trường trên. Do đó phép gom nhóm về **1 dòng = 1 `order_id`** là chính xác tuyệt đối và bảo toàn thông tin.

---

## 3.3 Chính sách xây dựng nhãn & làm sạch

Đối chiếu bảng `Order Status × Late_delivery_risk` và `Delivery Status × Late_delivery_risk` ([order_status_label_audit.csv](../tables/order_status_label_audit.csv), [delivery_status_label_audit.csv](../tables/delivery_status_label_audit.csv)) cho thấy hai sự thật quan trọng:

1. **`Delivery Status` khớp 100% với nhãn:** toàn bộ dòng `Late delivery` có `Late_delivery_risk = 1`; ba trạng thái còn lại (`Advance shipping`, `Shipping on time`, `Shipping canceled`) có `Late_delivery_risk = 0` → bắt buộc loại khỏi `X`.
2. **Đơn bị hủy và nghi gian lận bị mã hóa thành 0:** toàn bộ đơn `CANCELED` (3.692 dòng sản phẩm) và `SUSPECTED_FRAUD` (4.062 dòng sản phẩm) đều có `Delivery Status = Shipping canceled` và bị gán `Late_delivery_risk = 0`. Theo nguyên tắc khoa học dữ liệu đúng đắn (*không tự gán giao đúng hạn cho đơn chưa từng được giao*), nhóm loại **2.855 đơn hàng** thuộc 2 trạng thái này (`label_exclusions.csv`).

| Bước xử lý | Số dòng | Ghi chú |
|---|---:|---|
| 1. Raw CSV (order-item level) | 180.519 | 53 cột, encoding `latin1`, 0 null ở ngày đặt/giao và nhãn |
| 2. Gom nhóm cấp `Order Id` duy nhất | 65.752 | 0 xung đột giá trị trên 12 trường cấp đơn (54,82% `late=1` thô) |
| 3. Loại `CANCELED` & `SUSPECTED_FRAUD` | **62.897** | Loại 2.855 đơn không giao thành công/nghi gian lận |
| 4. Tập sẵn sàng mô hình hóa | **62.897** | **`is_late = 1`: 36.048 (57,31%) · `is_late = 0`: 26.849 (42,69%)** |

![Phân bố nhãn trước và sau khi lọc](../figures/ch03_label_balance.png)

---

## 3.4 Phân tích khám phá dữ liệu (EDA) — Các phát hiện cốt lõi

### 3.4.1 Phát hiện quan trọng nhất: Tương tác `Shipping Mode × mốc giờ 12:00`
Khi đối chiếu `shipping_mode` với giờ đặt đơn `order_hour` ([eda_sla_cutoff.csv](../tables/eda_sla_cutoff.csv)), nhóm phát hiện **4 quy luật vận hành cốt lõi** ẩn trong DataCo:

| Shipping Mode | Số ngày hẹn (`scheduled`) | Số ngày thực tế (`real`) | Tỷ lệ trễ buổi sáng (0–11h) | Tỷ lệ trễ chiều/tối (12–23h) | Tổng số đơn hợp lệ |
|---|---:|---:|---:|---:|---:|
| **First Class** | 1 | Luôn = 2 | **100,00%** | **100,00%** | 9.602 |
| **Same Day** | 0 | Sáng = 0 · Chiều = 1 | **0,00%** | **100,00%** | 3.407 |
| **Second Class** | 2 | Phân bố đều {2,3,4,5,6} | **80,01%** | **79,96%** | 12.256 |
| **Standard Class** | 4 | Phân bố đều {2,3,4,5,6} | **39,60%** | **40,10%** | 37.632 |

![Tỷ lệ giao trễ theo Shipping Mode và mốc giờ 12:00](../figures/ch03_sla_cutoff.png)

![Bước nhảy tỷ lệ giao trễ tại 12:00](../figures/ch03_order_hour.png)

Ý nghĩa cho mô hình hóa:
- Gói **`First Class`** có SLA hứa hẹn 1 ngày nhưng luôn mất 2 ngày → trễ **100%** (lỗi thiết kế SLA).
- Gói **`Same Day`** tuân theo quy tắc **cutoff 12:00**: đặt trước trưa giao trong ngày (**0% trễ**), đặt từ 12:00 trở đi lùi sang hôm sau (**100% trễ**). Đây là quan hệ **tương tác phi tuyến** mà mô hình tuyến tính thuần (Logistic Regression không có biến tương tác) khó nắm bắt trọn vẹn!
- **`Second Class`** và **`Standard Class`** có độ trễ thực tế dao động ngẫu nhiên đều trong tập `{2, 3, 4, 5, 6}` ngày, tạo nên **sai số bất khả giảm Bernoulli** rất rõ ($p(1-p) \approx 0{,}16$ và $0{,}24$).

### 3.4.2 Xu hướng thời gian & phân bố khu vực
- Tỷ lệ giao trễ theo tháng duy trì **rất ổn định quanh ~56,5% – 58,7%** suốt 3 năm 2015–2018 ([eda_monthly.csv](../tables/eda_monthly.csv)).
- Tỷ lệ giao trễ giữa 23 khu vực giao hàng (`Order Region`) dao động nhẹ quanh trung bình **57,3%** (từ ~52,6% ở Canada đến ~60,0% ở Central Africa) ([eda_order_region.csv](../tables/eda_order_region.csv)).
- **Dịch chuyển phân phối (*Distribution Shift*) theo thời gian:** ở giai đoạn Train (2015–03/2017) có đủ 5 thị trường (`Africa, Europe, LATAM, Pacific Asia, USCA`), Validation chỉ có `Europe, LATAM`, còn Test (09/2017–01/2018) chỉ có `Europe, Pacific Asia` và xuất hiện **5 ngành hàng mới chưa từng thấy trong Train** (tiêu biểu `Discs Shop`, `Technology`). Điều này chứng minh sự cần thiết của `OneHotEncoder(handle_unknown="ignore")`.

![Số đơn và tỷ lệ giao trễ theo tháng](../figures/ch03_monthly.png)

![Tỷ lệ giao trễ theo 23 khu vực giao hàng](../figures/ch03_order_region.png)

---

## 3.5 Kỹ thuật đặc trưng và kiểm soát rò rỉ dữ liệu (*Leakage Audit*)

Toàn bộ danh sách kiểm toán 53 cột gốc nằm tại [feature_registry.csv](../tables/feature_registry.csv). Tóm tắt:

- **17 đặc trưng hợp lệ tại $t_0$ (`SAFE_FEATURES`):**
  - **11 biến số:** `order_month`, `order_weekday`, `order_hour`, `n_items`, `total_quantity`, `total_sales`, `total_order_value`, `total_discount`, `avg_discount_rate`, `avg_unit_price`, `n_categories`.
  - **6 biến phân loại:** `shipping_mode`, `payment_type`, `customer_segment`, `market`, `order_region`, `primary_department`.
- **Các nhóm cột BỊ LOẠI tuyệt đối:**
  - *Leakage / hậu nghiệm:* `Delivery Status` (trùng 100% nhãn), `Days for shipping (real)`, `shipping date (DateOrders)` (chỉ dùng kiểm tra Label Maturity), `Order Status` (chỉ dùng lọc nhãn).
  - *Đa cộng tuyến 1-1:* `Days for shipment (scheduled)` (ánh xạ 1-1 với `Shipping Mode`: `Same Day=0, First=1, Second=2, Standard=4`).
  - *Thiếu nặng / rỗng:* `Product Description` (100%), `Order Zipcode` (86,24%).
  - *Thận trọng (`needs_review`):* `Benefit per order`, `Order Profit Per Order`, `Order Item Profit Ratio` (chỉ tiêu lợi nhuận đối soát kế toán).
  - *PII / hằng số / cardinality quá cao:* email, password, tên khách hàng, đường dẫn ảnh, `Product Status` (=0 hằng số), tên thành phố/bang đích.
