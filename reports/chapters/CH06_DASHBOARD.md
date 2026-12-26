# Chương 6 · Dashboard Demo Streamlit, kiểm thử và kết luận

---

## 6.1 Thiết kế ứng dụng Demo Streamlit (tiếng Việt)

Ứng dụng tại [`app/app.py`](../../app/app.py) tuân thủ nguyên tắc **chỉ đọc artifact đã xác thực** (không huấn luyện lại mô hình hay chỉnh ngưỡng trên Test), gồm **4 tab trực quan**:

1. **📊 Phân tích EDA:** bộ lọc động theo tháng đặt đơn, thị trường, phương thức vận chuyển; KPI tổng hợp; biểu đồ xu hướng theo tháng; biểu đồ tương tác **`Shipping Mode × mốc giờ 12:00`**; biểu đồ theo thị trường & khu vực; nút tải bảng CSV.
2. **📈 Đánh giá 4 mô hình:** bảng tổng hợp đầy đủ các chỉ số trên Frozen Test đối chiếu với **trần lý thuyết Bayes**; 4 biểu đồ (`ROC/PR Curve`, `Calibration Curve`, `Ma trận nhầm lẫn`, `So sánh tổng hợp`) và mục mở rộng xem **Ablation Study**.
3. **🎯 Xếp hạng Top-K:** xác thực `SHA256`, `split_id`, `feature_whitelist.json` và ngưỡng Validation trước khi chấm điểm; hỗ trợ **Frozen Test** hoặc **tải CSV mới (17 đặc trưng $t_0$)**; thanh trượt chọn `K` linh hoạt và tải danh sách ưu tiên CSV.
4. **🧪 Mô phỏng 1 đơn hàng (Demo bảo vệ):** biểu mẫu tương tác nhập trực tiếp thông tin 1 đơn hàng mới tại $t_0$ và so sánh tức thời xác suất dự đoán của cả 4 mô hình (`Dummy`, `Logistic Regression`, `Random Forest`, `MLP`).

---

## 6.2 Kiểm thử tự động & hướng dẫn demo offline

### Khởi chạy tái lập từ đầu
```powershell
# 1. Chạy pipeline trọn gói (Ch3 -> Ch4 -> Ch5 + bảng & biểu đồ)
.venv\Scripts\python.exe src\pipeline_dataco.py

# 2. Chạy bộ kiểm thử hợp đồng & toàn vẹn notebooks
.venv\Scripts\python.exe -m pytest -q

# 3. Khởi chạy Dashboard demo tiếng Việt
.venv\Scripts\streamlit.exe run app\app.py
```

### Nội dung kiểm thử tự động (`pytest`)
- `tests/test_contracts.py`: kiểm tra duy nhất `order_id`, từ chối khóa trùng hoặc rỗng.
- `tests/test_labels.py`: kiểm tra hàm tạo nhãn DataCo loại đúng `CANCELED` và `SUSPECTED_FRAUD`.
- `tests/test_experiment_contract.py`: kiểm tra tính tái lập `split_id`, phát hiện thay đổi dữ liệu, đầy đủ chỉ số `ROC-AUC`, `AP`, `Log-Loss`, `Brier Score`, `Accuracy`, `Balanced Accuracy`, `MCC`, `ECE`, `Precision@K`, `Recall@K`, `Lift@K`.
- `tests/test_dashboard_utils.py`: kiểm tra hàm EDA, xác thực metadata/SHA256, whitelist 17 biến (chặn rò rỉ `delivery_status`), xếp hạng Top-K.
- `tests/test_notebook_integrity.py` & `tests/test_final_presentation_flow.py`: kiểm tra cú pháp Python hợp lệ và không có traceback lỗi trong cả 6 notebook.

---

## 6.3 Kết luận và hướng phát triển

### Kết luận chính
1. Việc chuyển từ Olist sang **DataCo Smart Supply Chain** (62.897 đơn hợp lệ, 17 đặc trưng sạch tại $t_0$, cân bằng lớp 57,3%/42,7%) đã **giải quyết triệt để** hạn chế mất cân bằng nghiêm trọng và thiếu tín hiệu dự báo của bộ dữ liệu cũ.
2. **Random Forest** là mô hình **Champion** (được chọn trước khi mở Test theo `val_AP = 0,8566`), đạt trên Frozen Test: **`ROC-AUC = 0,7735`**, **`AP = 0,8561`**, **`Log-Loss = 0,5183`**, **`Brier = 0,1783`**, và tại ngưỡng $\tau_{\text{MCC}} = 0{,}55$: **`Accuracy = 72,38%`**, **`Balanced Accuracy = 74,77%`**, **`Precision = 89,48%`**, **`Specificity = 90,61%`**, **`MCC = 0,5047`** — tiệm cận trần lý thuyết Bayes (**`ROC-AUC = 0,7747`**, **`Accuracy = 72,38%`**).
3. Đồ án đã liên kết chặt chẽ **Toán cho máy học** với thực nghiệm: tối ưu hóa lồi L2 + Odds Ratio của Logistic Regression, Gini & Bayes Limit, *proper scoring rules* (`Log-Loss`, `Brier Score`, `ECE`), chứng minh bẫy ngưỡng `F1` vs `MCC`, giải thích tương tác phi tuyến qua **Ablation Study**, và **Bootstrap 95% CI**.
4. **Hiệu quả vận hành minh họa (Top-K):** ưu tiên rà soát 10% đơn có điểm rủi ro cao nhất đạt **Precision 100,0% (944/944)**; rà soát 20% đạt **Precision 97,24% (1.835/1.887, Lift 1,69×)**.

### Khuyến nghị vận hành & hướng mở rộng
- **Rà soát ngay SLA của gói `First Class` và mốc cutoff 12:00 của `Same Day`**, bởi hai chính sách này trực tiếp gây ra 100% đơn trễ ở `First Class` và 100% đơn trễ sau trưa ở `Same Day`.
- **Hiệu chuẩn sau huấn luyện (Platt Scaling / Isotonic Regression):** giảm ECE của Random Forest từ `0,0446` xuống mức thấp hơn nữa nếu cần tính chi phí kỳ vọng chính xác theo xác suất.
- **Mở rộng dữ liệu thực tế & mô hình:** tích hợp thêm dữ liệu log truy cập (`tokenized_access_logs.csv`), bổ sung **Gradient Boosting (LightGBM/XGBoost)**, và xây dựng thêm mô hình dự đoán rủi ro `SUSPECTED_FRAUD` / `CANCELED` riêng biệt.

---

## 6.4 Biểu đồ tổng hợp Chương 6 FINAL & nhận xét tính hợp lý

Toàn bộ kết quả kiểm chứng độc lập, bảng số liệu và **17 biểu đồ trực quan** được tích hợp và chạy thực tế trong notebook [`notebooks/06_FINAL_tong_hop_do_an.ipynb`](../../notebooks/06_FINAL_tong_hop_do_an.ipynb):

![Đối chiếu AP và ΔAP giữa Olist cũ và DataCo mới](../figures/ch06_olist_vs_dataco.png)

![Chứng minh bẫy ngưỡng F1 vs MCC trên Validation](../figures/ch06_threshold_sweep_val.png)

![Thí nghiệm Ablation và giới hạn Bayes trên Frozen Test](../figures/ch06_ablation_and_bayes.png)

![Phân tích sai số và độ bền vững của Random Forest trước 5 ngành hàng mới](../figures/ch06_error_analysis_segments.png)

**Nhận xét tổng hợp về tính hợp lý và phù hợp với đồ án thực tế KHDL & AI:**
- **Hợp lý & đáp ứng đầy đủ rubric:** kiểm soát rò rỉ nghiêm ngặt (0 xung đột cấp `Order Id`, loại `CANCELED`/`SUSPECTED_FRAUD`, tách bạch `t0`, khóa `SHA256` & Label Maturity), đầy đủ 4 mô hình (`Dummy`, `LR`, `RF`, `MLP`), trọn bộ 4 nhóm chỉ số đánh giá (+ Bootstrap 95% CI, Bayes Limit, Ablation, Top-K) và demo Streamlit tiếng Việt tách biệt hoàn toàn huấn luyện.
- **Minh bạch về giới hạn DataCo:** vì DataCo là dữ liệu *mô phỏng*, quy luật `First Class` trễ 100%, `Same Day` cutoff 12:00 và phân bố đều `{2..6}` ngày ở `Second/Standard Class` khiến phần lớn tín hiệu tập trung vào `shipping_mode × order_hour` (bỏ `shipping_mode` thì `ROC-AUC ≈ 0,523`). Việc nhóm **chủ động chứng minh** cơ chế này bằng Bayes Limit và Ablation Study (thay vì báo cáo ảo 99% do rò rỉ nhãn) là điểm mạnh học thuật cốt lõi khi bảo vệ trước giảng viên.
