# Chương 1 · Tổng quan và phát biểu bài toán

**Tên đề tài:** Phân tích dữ liệu đơn hàng và dự đoán nguy cơ giao hàng trễ trong thương mại điện tử  
**Nhóm thực hiện:** Nhóm 02 (GR02)  
**Bộ dữ liệu chính thức:** **DataCo Smart Supply Chain for Big Data Analysis** (Kaggle / Mendeley Data DOI `10.17632/8gx2fvg2k6.5`, giai đoạn 01/2015–01/2018)

---

## 1.1 Bối cảnh bài toán và lý do chuyển đổi dữ liệu

Trong thương mại điện tử và chuỗi cung ứng, giao hàng trễ (*late delivery*) làm giảm mức độ hài lòng của khách hàng, tăng chi phí chăm sóc sau bán và gia tăng tỷ lệ hoàn/hủy đơn. Nếu doanh nghiệp biết sớm xác suất một đơn hàng có nguy cơ giao trễ **ngay tại thời điểm đặt đơn** ($t_0$), bộ phận vận hành có thể ưu tiên kiểm tra và phân bổ nguồn lực cho nhóm đơn rủi ro cao thay vì rà soát dàn trải.

### Vì sao nhóm thay thế bộ dữ liệu Olist cũ bằng DataCo Smart Supply Chain?
Trước đây nhóm thực nghiệm trên bộ dữ liệu Olist (Brazil 2016–2018), tuy nhiên kết quả đánh giá bị giảng viên phản hồi chưa đạt yêu cầu do các giới hạn bản chất của cách thiết kế dữ liệu cũ:

| Tiêu chí | Kết quả Olist cũ (đã thay thế) | Kết quả DataCo mới (chính thức) |
|---|---|---|
| Số đơn hàng hợp lệ | ~96 nghìn (Test: 14.469) | **62.897 đơn hợp lệ** (Test: 9.435) |
| Tỷ lệ lớp giao trễ (`is_late=1`) | **4,28%** trên Test (mất cân bằng rất nặng) | **57,31%** toàn tập / **57,54%** trên Test (cân bằng tốt) |
| Số đặc trưng hợp lệ tại $t_0$ | 5 đặc trưng yếu (không có thông tin gói vận chuyển) | **17 đặc trưng hợp lệ** (có `shipping_mode`, `order_hour`, khu vực, giá trị đơn, thanh toán, ngành hàng) |
| AP của Dummy / RF / MLP (Test) | 0,0428 / 0,0468 / 0,0395 (MLP thua Dummy) | **0,5754 / 0,8561 / 0,8454** (LR: 0,8395) |
| ROC-AUC tốt nhất (Test) | Gần mức ngẫu nhiên (~0,52) | **0,7735** (tiệm cận trần lý thuyết Bayes **0,7747**) |
| MCC tốt nhất (Test, $\tau_{\text{MCC}}$) | Gần 0 | **0,5047** (Random Forest tại $\tau=0{,}55$) |

Nhờ đó, bộ dữ liệu **DataCo Smart Supply Chain** cho phép nhóm giữ nguyên hoàn toàn tên đề tài, duy trì kỷ luật **Temporal Split + kiểm tra Label Maturity + chống rò rỉ dữ liệu**, đồng thời trình bày đầy đủ và thuyết phục trọn bộ các chỉ số đánh giá từ góc độ Toán cho máy học đến ứng dụng vận hành.

---

## 1.2 Phát biểu bài toán (1 dòng = 1 `Order Id`)

- **Đơn vị quan sát (grain):** một đơn hàng duy nhất (`order_id`), sau khi kiểm chứng tính nhất quán và gom nhóm từ **180.519 dòng sản phẩm** về **65.752 đơn hàng**, rồi loại **2.855 đơn** `CANCELED`/`SUSPECTED_FRAUD` để còn **62.897 đơn hàng hợp lệ**.
- **Mốc dự báo ($t_0$):** thời điểm đặt đơn `order date (DateOrders)`. Mọi đặc trưng đầu vào $\mathbf{x}_i \in \mathbb{R}^d$ bắt buộc sẵn có tại $t_0$.
- **Biến mục tiêu ($y_i$):** biến nhị phân hồi cứu `is_late` ∈ `{0, 1}`:
  - $y_i = 1$: đơn hàng có nguy cơ / thực tế giao hàng trễ (`Late_delivery_risk = 1`).
  - $y_i = 0$: đơn hàng hợp lệ không bị trễ (`Late_delivery_risk = 0`).
- **Đầu ra mô hình:**
  1. Xác suất hậu nghiệm ước lượng $\hat{p}_i = \hat{P}(y_i = 1 \mid \mathbf{x}_i) \in [0, 1]$.
  2. Nhãn cảnh báo nhị phân $\hat{y}_i(\tau) = \mathbf{1}[\hat{p}_i \ge \tau]$ với ngưỡng $\tau$ **chốt trên tập Validation** (không chỉnh trên Test).
  3. Bảng xếp hạng ưu tiên **Top-K** đơn rủi ro cao nhất phục vụ năng lực vận hành hữu hạn.

---

## 1.3 Mục tiêu và câu hỏi nghiên cứu

1. **RQ1 (Chất lượng dữ liệu & rò rỉ):** Làm thế nào tích hợp dữ liệu từ cấp dòng sản phẩm lên cấp đơn hàng, xử lý đúng các đơn `CANCELED`/`SUSPECTED_FRAUD` và loại bỏ tuyệt đối biến rò rỉ (`Delivery Status`, `Days for shipping (real)`, `shipping date`)?
2. **RQ2 (Tín hiệu đặc trưng & cấu trúc phi tuyến):** Những yếu tố nào tại thời điểm đặt đơn quyết định nguy cơ giao trễ? Tương tác giữa phương thức vận chuyển (`shipping_mode`) và giờ đặt đơn (`order_hour`) ảnh hưởng ra sao đến mô hình tuyến tính và phi tuyến?
3. **RQ3 (So sánh 4 mô hình & trần lý thuyết Bayes):** Khi đánh giá độc lập trên cùng một tập **Frozen Test** theo thời gian, **Logistic Regression**, **Random Forest** và **MLP** vượt **Dummy (Prior)** bao nhiêu trên các chỉ số xếp hạng (`ROC-AUC`, `AP`), hiệu chuẩn (`Log-Loss`, `Brier Score`, `ECE`) và phân loại (`Precision`, `Recall`, `F1`, `Balanced Accuracy`, `MCC`)? Các mô hình tiệm cận **Bayes Limit** đến mức nào?
4. **RQ4 (Lựa chọn ngưỡng & giá trị vận hành):** Vì sao tối ưu `F1` trên dữ liệu có lớp dương chiếm ~57,5% dễ tạo ra *"bẫy ngưỡng thấp"* ($\text{MCC} = 0$)? Ngưỡng $\tau_{\text{MCC}}$ và danh sách ưu tiên **Top-K** mang lại giá trị thực tiễn thế nào?

---

## 1.4 Phạm vi, đóng góp và giới hạn

- **Đóng góp chính:**
  - Thiết kế pipeline tái lập hoàn chỉnh bằng Python (`src/pipeline_dataco.py`), khóa toàn vẹn bằng `SHA256` và `split_id = 5fecbc70414ee4d77635`.
  - Phát hiện và kiểm chứng định lượng cơ chế dữ liệu DataCo: quy tắc **cutoff 12:00** của gói `Same Day`, tình trạng trễ 100% ở `First Class`, và **distribution shift** khi tập Test xuất hiện 5 ngành hàng mới.
  - Đánh giá minh bạch **4 mô hình** kèm **Bootstrap 95% CI** ($B = 1.000$), **Bayes Limit**, **Ablation Study**, **Calibration/ECE** và **Dashboard Streamlit tiếng Việt** có khả năng mô phỏng trực tiếp.
- **Giới hạn cần nêu rõ:** DataCo là bộ dữ liệu chuỗi cung ứng **mô phỏng (simulated)** có công bố học thuật trên Mendeley Data (`DOI: 10.17632/8gx2fvg2k6.5`), không thay thế cho dữ liệu vận hành thực tế có thời tiết, kẹt xe hay năng lực hãng vận chuyển theo thời gian thực. Dashboard hiện là **nguyên mẫu mô phỏng hồi cứu** phục vụ nghiên cứu học thuật.
