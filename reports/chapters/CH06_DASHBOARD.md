# Chương 6 · Dashboard Demo Streamlit, kiểm thử và kết luận

---

## 6.1 Thiết kế ứng dụng Demo Streamlit (tiếng Việt)

Ứng dụng tại [`app/app.py`](../../app/app.py) tuân thủ nguyên tắc **chỉ đọc artifact đã xác thực** (không huấn luyện lại mô hình hay chỉnh ngưỡng trên Test), gồm **4 tab trực quan**:

1. **📊 Phân tích EDA:** bộ lọc động theo tháng đặt đơn, thị trường, phương thức vận chuyển; KPI tổng hợp; biểu đồ xu hướng theo tháng; biểu đồ tương tác **`Shipping Mode × mốc giờ 12:00`**; biểu đồ theo thị trường & khu vực; nút tải bảng CSV.
2. **📈 Đánh giá 4 mô hình:** bảng tổng hợp đầy đủ các chỉ số trên Frozen Test đối chiếu với **mốc tham chiếu ước lượng (Train)**; 4 biểu đồ (`ROC/PR Curve`, `Calibration Curve`, `Ma trận nhầm lẫn`, `So sánh tổng hợp`) và mục mở rộng xem **Ablation Study**.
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

### Kết luận chính (đã cập nhật đầy đủ 7 góp ý của Giảng viên)
1. **Chuyển từ Olist sang DataCo (diễn đạt khách quan):** `AP` phụ thuộc tỷ lệ lớp (`4,28%` vs `57,54%`) nên **không so trực tiếp AP thô** để kết luận bài toán tốt hơn; DataCo được chọn để minh họa trọn vẹn quy trình KHDL trên dữ liệu có tín hiệu quan sát được tại $t_0$. **Phạm vi áp dụng:** tại $t_0$ chưa biết trước đơn nào bị hủy (`CANCELED`: `1.367`, `2,08%`) hoặc nghi gian lận (`SUSPECTED_FRAUD`: `1.488`, `2,26%`) — kết quả **chỉ áp dụng cho `95,66%` đơn hợp lệ** ngoài hai nhóm này.
2. **Đối chứng công bằng với Luật đơn giản & `LR + tương tác`:** trên Frozen Test (`n = 9.435`), **`Luật đơn giản`** (*First \| Second \| Same Day ≥ 12h → báo trễ*) đạt **`Accuracy = 72,38%`, `Precision = 89,75%`, `Recall = 58,70%`, `Specificity = 90,91%`, `MCC = 0,5062`, `FP = 364`** — ngang **`Random Forest`** tại $\tau_{\text{MCC}} = 0{,}55$ (**`MCC = 0,5047`, `FP = 376`**, Bootstrap `ΔMCC = −0,0015 [−0,0039; +0,0007]`). Đồng thời, **`LR + tương tác (mode × buổi, C = 1,0)`** đạt **`ROC-AUC = 0,7756`, `AP = 0,8585`, `Log-Loss = 0,5014`, `Brier = 0,1752`**, ngang ngửa **`RF`** (**`0,7735`**, `ΔAUC = +0,0021 [−0,0043; +0,0092]`) nhưng đơn giản và dễ giải thích hơn. Học máy đóng góp thật ở việc **tự phát hiện quy luật**, **xuất xác suất hiệu chuẩn** (`Brier 0,175–0,178 vs 0,276` của luật nhị phân) và **mở rộng khi có thêm dữ liệu thật**.
3. **Mốc tham chiếu ước lượng (không gọi “giới hạn Bayes”):** mốc **`ROC-AUC = 0,7747`, `Accuracy = 72,38%`** là bảng xác suất thực nghiệm ước lượng từ tập **Train (`n = 43.828`)** theo `(shipping_mode × buổi đặt)`, không phải giới hạn lý thuyết tuyệt đối.
4. **Diễn giải trung thực Top-K:** trong `9.435` đơn Test có **`1.708` đơn (`18,10%`)** thuộc hai nhóm chắc chắn trễ (*First Class + Same Day ≥ 12h*), nên **Top 10% đạt 100% là điều dễ đạt** (cả `LR`, `MLP`, `Luật` đều đạt 100%). Trong `7.489` đơn bất định (*Second + Standard*), `LR ≈ 0,652`, `RF ≈ 0,650`, `Luật ≈ 0,650` (riêng `Standard Class`: `AUC ≈ 0,50`).

### Hạn chế dữ liệu & hướng mở rộng
- **Hạn chế dữ liệu có dấu hiệu mô phỏng:** các quy luật `0%/100%` quá sạch và phân phối đều `{2..6}` cho thấy DataCo mang đặc điểm mô phỏng. Do đó **nhóm không khuyến nghị doanh nghiệp thật sửa SLA chỉ dựa trên DataCo**; cần kiểm chứng lại trên dữ liệu vận hành thực tế.
- **Hiệu chuẩn sau huấn luyện (Platt Scaling / Isotonic Regression):** giảm ECE của Random Forest (`0,0446`) nếu cần tính chi phí kỳ vọng chính xác theo xác suất.
- **Mở rộng dữ liệu thực tế:** tích hợp biến tồn kho, thời tiết, đối tác vận chuyển và xây dựng mô hình phát hiện `SUSPECTED_FRAUD` / `CANCELED` riêng biệt.

---

## 6.4 Biểu đồ tổng hợp Chương 6 FINAL & nhận xét tính hợp lý

Toàn bộ kết quả kiểm chứng độc lập, bảng số liệu (bao gồm `lecturer_review_comparison.csv`, `lecturer_review_bootstrap.csv`, `test_certainty_breakdown.csv`) và **17 biểu đồ trực quan** được tích hợp và chạy thực tế trong notebook [`notebooks/06_FINAL_tong_hop_do_an.ipynb`](../../notebooks/06_FINAL_tong_hop_do_an.ipynb):

![Đối chiếu AP và ΔAP giữa Olist cũ và DataCo mới](../figures/ch06_olist_vs_dataco.png)

![Chứng minh bẫy ngưỡng F1 vs MCC trên Validation](../figures/ch06_threshold_sweep_val.png)

![Thí nghiệm Ablation và mốc tham chiếu Train trên Frozen Test](../figures/ch06_ablation_and_bayes.png)

![Phân tích sai số và độ bền vững của Random Forest trước 5 ngành hàng mới](../figures/ch06_error_analysis_segments.png)

**Nhận xét tổng hợp về tính hợp lý và phù hợp với đồ án thực tế KHDL & AI:**
- **Hợp lý, khách quan & đáp ứng rubric:** kiểm soát rò rỉ nghiêm ngặt (0 xung đột cấp `Order Id`, phạm vi rõ `95,66%` đơn hợp lệ ngoài hủy/gian lận, tách bạch `t0`, khóa `SHA256` & Label Maturity), đối chứng công bằng `Luật đơn giản` + `LR + tương tác` + `Dummy/LR/RF/MLP`, Bootstrap cặp 95% CI, Ablation và demo Streamlit tiếng Việt tách biệt huấn luyện.
- **Minh bạch về giới hạn DataCo:** chủ động thừa nhận quy luật mô phỏng quá sạch, `Top 10% = 100%` đến từ `18,10%` nhóm luôn trễ, và `Standard Class` gần ngẫu nhiên (`AUC ≈ 0,50`) thay vì thổi phồng điểm số.
