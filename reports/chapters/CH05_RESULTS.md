
# CH05 RESULTS – Kết quả, đánh giá và thảo luận

**Phụ trách:** Vĩnh Chi  
**Trạng thái:** Đã tổng hợp kết quả thực nghiệm Chương 5; cần đối chiếu lần cuối với notebook và các tệp bàn giao trước khi tạo PR.

## 5.1 Kết quả trên tập Test

- **Mục tiêu:** Kiểm chứng và so sánh Dummy Classifier, Random Forest (RF), Multi-Layer Perceptron (MLP) trên cùng tập Test đã khóa gồm **14,469 đơn**, trong đó **619 đơn giao trễ (4.28%)**.
- **Phương pháp:** Đối chiếu `split_id`, nhãn và thứ tự `order_id`; nạp các mô hình đã huấn luyện để tính lại `predict_proba(X_test)`. Giữ nguyên ngưỡng từ Validation, không huấn luyện lại hay chọn ngưỡng theo Test. **MLP là Champion theo AP Validation** (MLP **0.065428**; RF **0.064839**), ngưỡng **0.10**.
- **Bằng chứng:** `reports/tables/model_metrics.csv`; Hình 5.3 (bảng chỉ số), Hình 5.4 (ma trận nhầm lẫn), Hình 5.5 (đường Precision–Recall); Code Cell 3, 5, 7–9 của notebook Chương 5.

| Mô hình | AP Test | Precision | Recall | F1 | TP | FP | FN | TN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dummy | 0.042781 | 0 | 0 | 0 | 0 | 0 | 619 | 13.850 |
| RF | **0.046804** | **0.050000** | **0.229402** | **0.082105** | 142 | 2.698 | 477 | 11.152 |
| MLP | 0.039463 | 0.036244 | 0.213247 | 0.061957 | 132 | 3.510 | 487 | 10.340 |

**Nhận xét:** RF có các chỉ số tốt hơn MLP trên Test, dù MLP được chọn làm Champion từ Validation. MLP bỏ sót **487** đơn giao trễ và tạo **3.510** cảnh báo sai, cho thấy khả năng phát hiện lớp giao trễ còn thấp.

## 5.2 Phân tích lỗi theo nhóm

- **Mục tiêu:** Xác định những phân khúc mà **MLP Champion** thường bỏ sót đơn trễ (FN) hoặc cảnh báo sai (FP).
- **Phương pháp:** Nối dự đoán với đặc trưng theo `order_id`; thống kê TP, FP, FN, TN và FPR/FNR theo `customer_state`, nhóm giá trị hàng (`order_value_group` tạo từ `total_price`), nhóm khối lượng (`weight_group` tạo từ `avg_weight_g`) và nhóm người bán (`seller_group` tạo từ `seller_count`).
- **Bằng chứng:** `reports/tables/error_analysis_segments.csv`; Hình 5.8–5.11; Code Cell 12.
- **Kết quả chính:** Bang **São Paulo (SP)** có **371 FN**, chiếm **76.18%** tổng FN của MLP. Nhóm giá trị hàng **trên 149 BRL** có **1.004 FP**, FPR **29.23%**. FNR của bốn nhóm khối lượng dao động **74.83–82.43%**. Nhóm nhiều người bán gồm **242 đơn**, không có đơn giao trễ thực tế nên không tính được Recall/FNR.

**Nhận xét:** Sai số không phân bố đồng đều giữa các nhóm. Các thống kê này mang tính mô tả, chưa chứng minh mối quan hệ nhân quả.

## 5.3 Ý nghĩa vận hành

- **Mục tiêu:** Đánh giá khả năng ưu tiên kiểm tra các đơn có xác suất giao trễ cao nhất khi nguồn lực xử lý có hạn.
- **Phương pháp:** Xếp hạng xác suất của RF, MLP và Dummy; đánh giá **Top-K** tại **K = 50, 100, 200, 500** bằng Precision@K, Recall@K và Lift@K.
- **Bằng chứng:** `reports/tables/topk_analysis.csv`; Hình 5.12–5.13; Code Cell 15.

| K | TP RF | TP MLP | TP Dummy | Precision@K MLP | Recall@K MLP |
|---:|---:|---:|---:|---:|---:|
| 50 | 4 | 4 | 0 | 8.0% | 0.65% |
| 100 | 7 | 6 | 2 | 6.0% | 0.97% |
| 200 | 14 | 9 | 2 | 4.5% | 1.45% |
| 500 | 24 | **26** | 4 | 5.2% | 4.20% |

**Nhận xét:** RF tốt hơn tại K = 100 và 200; MLP phát hiện nhiều đơn trễ hơn tại K = 500. Tuy nhiên, Top-500 của MLP có **474 FP**, chỉ phát hiện **26/619** đơn trễ nên chủ yếu phù hợp để **hỗ trợ xếp thứ tự ưu tiên**, chưa thể thay thế quy trình kiểm tra vận hành.

## 5.4 Thảo luận hạn chế

- **Dữ liệu:** Mất cân bằng lớp (chỉ **4.28%** đơn trễ trên Test); dữ liệu Olist là dữ liệu lịch sử Brazil giai đoạn **2016–2018**.
- **Mô hình:** AP Test thấp; MLP Champion trên Validation nhưng RF tốt hơn trên Test; MLP có nhiều FP và FN.
- **Đặc trưng và phân nhóm:** Chỉ sử dụng đặc trưng hợp lệ tại thời điểm `order_approved_at`; hiệu quả không đồng đều giữa các nhóm, chưa xác định được nguyên nhân gây lỗi.
- **Vận hành:** Top-K chưa tính chi phí kiểm tra, thiệt hại do giao trễ hay tác động của can thiệp thực tế; chưa đủ bằng chứng khẳng định hiệu quả triển khai.

**Kết luận ngắn:** Chương 5 đã kiểm chứng độc lập kết quả trên tập Test và đánh giá khả năng hỗ trợ ưu tiên đơn hàng. Các hạn chế là cơ sở để trình bày **kết luận và hướng phát triển tại mục 6.3**, tránh lặp nội dung ở Chương 5.

---

**Nguồn đối chiếu:** Báo cáo Word Chương 5; notebook `05_VINH_CHI_chuong_5.ipynb`; các bảng CSV và hình đã dẫn ở trên. Các lỗi gõ và nhầm số liệu rõ ràng trong bản Word được chuẩn hóa theo các bảng kết quả hiển thị trong chính báo cáo.

**Phân công:** Vĩnh Chi kiểm chứng độc lập; RF – Ngọc Lan, MLP – Tấn Lên, Dummy – Trúc Chi. Không fit mô hình mới hoặc điều chỉnh ngưỡng theo Test.
