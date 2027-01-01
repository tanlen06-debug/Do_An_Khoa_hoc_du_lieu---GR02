# Đề cương 6 chương — GR02 (DataCo Smart Supply Chain)

## Chương 1 — Tấn Lên
- **1.1** Bối cảnh bài toán và lý do chuyển từ Olist sang DataCo
- **1.2** Phát biểu bài toán (cấp `Order Id`, mốc $t_0 = \text{order date}$, nhãn `is_late`)
- **1.3** Mục tiêu và 4 câu hỏi nghiên cứu (RQ1–RQ4)
- **1.4** Phạm vi, đóng góp và giới hạn

## Chương 2 — Ngọc Lan
- **2.1** Khung học có giám sát và giới hạn Bayes bất khả giảm
- **2.2** Cơ sở toán học 4 mô hình: Dummy, Logistic Regression (L2), Random Forest, MLP
- **2.3** Cơ sở toán học 4 nhóm chỉ số: Xếp hạng (ROC-AUC, AP), Hiệu chuẩn (Log-Loss, Brier, ECE), Phân loại (Precision, Recall, F1, Balanced Acc, MCC), Vận hành (Top-K, Lift) và Bootstrap 95% CI

## Chương 3 — Lam Linh
- **3.1** Nguồn và cấu trúc dữ liệu DataCo (180.519 dòng × 53 cột)
- **3.2** Kiểm tra nhất quán và gom nhóm cấp `Order Id` (65.752 đơn)
- **3.3** Chính sách nhãn (loại `CANCELED`/`SUSPECTED_FRAUD` → 62.897 đơn hợp lệ)
- **3.4** EDA & phát hiện quy luật `Shipping Mode × cutoff 12:00`, dịch chuyển phân phối
- **3.5** Feature engineering (17 đặc trưng $t_0$) và Leakage Audit

## Chương 4 — Trúc Chi
- **4.1** Temporal Split (70/15/15) có kiểm soát Label Maturity (`split_id = 5fecbc70414ee4d77635`)
- **4.2** Tiền xử lý `Train-only` và chống rò rỉ
- **4.3** Tinh chỉnh siêu tham số và chọn Champion (`Random Forest`) trên Validation
- **4.4** Phân tích lựa chọn ngưỡng $\tau_{\text{F1}}$ vs $\tau_{\text{MCC}}$ trên Validation

## Chương 5 — Vĩnh Chi
- **5.1** Kết quả tổng thể 4 mô hình trên Frozen Test (+ Bootstrap 95% CI, Calibration/ECE, Bayes Limit)
- **5.2** So sánh 3 thiết lập ngưỡng ($\tau_{\text{F1}}$, $\tau_{\text{MCC}}$, $\tau=0{,}50$)
- **5.3** Ablation Study (LR + tương tác, bỏ `shipping_mode`) và diễn giải đặc trưng
- **5.4** Giá trị vận hành Top-K & Lift@K
- **5.5** Phân tích lỗi theo nhóm & kiểm tra Distribution Shift
- **5.6** Hạn chế và thiên lệch mẫu

## Chương 6 — Tấn Lên
- **6.1** Thiết kế Dashboard Streamlit 4 tab tiếng Việt
- **6.2** Kiểm thử tự động (`pytest`) và hướng dẫn tái lập/demo offline
- **6.3** Kết luận và khuyến nghị vận hành

## Phụ lục — Tấn Lên
Bản đồ artifact, tài liệu tham khảo và công bố sử dụng AI minh bạch.
