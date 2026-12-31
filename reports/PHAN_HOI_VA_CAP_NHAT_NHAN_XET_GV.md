# Tổng hợp phản hồi & cập nhật theo 7 nhận xét của Giảng viên (GR02 · nhánh `len-brand`)

Tài liệu này tổng hợp đầy đủ **7 nhận xét phản biện của TS. Trần Thế Vinh**, kết quả kiểm chứng thực nghiệm trực tiếp trên đúng **Validation (`n = 9.242`)** và **Frozen Test (`n = 9.435`)** (`split_id = 5fecbc70414ee4d77635`), và danh sách toàn bộ tệp đã cập nhật trên nhánh **`len-brand`** để sẵn sàng hợp nhất (PR) vào **`main`**.

---

## 1. Bảng đối chiếu nhanh 7 nhận xét → Kết quả thực nghiệm → Tệp đã sửa

| # | Nhận xét của Giảng viên | Kết quả kiểm chứng thật (`n_test = 9.435`) | Hành động đã cập nhật |
| :-: | :--- | :--- | :--- |
| **1** | **Thiếu baseline bằng luật** (*First \| Second \| Same Day ≥ 12h → báo trễ*) | **Luật đơn giản:** `Acc = 72,38%`, `Prec = 89,75%`, `Rec = 58,70%`, `Spec = 90,91%`, `F1 = 0,7098`, **`MCC = 0,5062`**, `FP = 364`.<br>**RF (`τ = 0,55`):** `MCC = 0,5047`, `FP = 376`.<br>**Bootstrap cặp (`B = 1.000`):** `ΔMCC (RF − Luật) = −0,0015 [−0,0039; +0,0007]` *(không có ý nghĩa thống kê)*. | Chạy thật luật trên Test; thêm mục **6B** trong `06_FINAL`, bảng **5.2(d)** trong `CH05_RESULTS.md`, **Slide 10** thực tế và trả lời rõ: *Học máy đóng góp thêm gì?* (tự học cutoff 12:00, xuất xác suất chuẩn `Brier 0,175–0,178` vs `0,276`, mở rộng khi thêm dữ liệu thật). |
| **2** | **“Top 10% đạt 100%” chưa phải thành tích riêng** | Trong Test có **`1.708 / 9.435` đơn (`18,10%`)** luôn trễ (`First Class 1.438 + Same Day ≥ 12h 270`); `238` đơn (`2,52%`) luôn đúng hạn; **`7.489` đơn (`79,37%`)** bất định (`AUC`: `LR 0,6522`, `RF 0,6503`, `Luật 0,6504`). Riêng `Standard Class` (`n = 5.646`): **`AUC ≈ 0,50`**. | Xuất bảng `test_certainty_breakdown.csv`; gỡ cách diễn đạt thổi phồng Top 10% ở `06_FINAL`, `CH05_RESULTS.md`, `CH06_DASHBOARD.md` và **Slide 12**; ghi rõ cả `LR`, `MLP`, `Luật` đều đạt `100%` ở Top 10%. |
| **3** | **Mô hình đơn giản (`LR + tương tác`) không thua RF** | **Validation (`C = 1,0`):** `AUC = 0,7779`, `AP = 0,8567`, `Log-Loss = 0,4984`, `MCC = 0,5091`.<br>**Test:** `AUC = 0,7756`, `AP = 0,8585`, `Log-Loss = 0,5014`, `Brier = 0,1752`, `τ = 0,50 → MCC = 0,4787`.<br>**Bootstrap cặp:** `ΔAUC (LR+t.tác − RF) = +0,0021 [−0,0043; +0,0092]` *(không đáng kể)*. | Tinh chỉnh chính thức `LR + tương tác (mode × buổi)` trên Validation, đưa ngang hàng với RF trong `06_FINAL`, `CH05_RESULTS.md`, `CH06_DASHBOARD.md` và **Slide 1, 10, 16**. |
| **4** | **Tên gọi “giới hạn Bayes” quá mạnh** | Ước lượng trên tập **`Train (n = 43.828)`** theo `(shipping_mode × buổi đặt)`: `AUC = 0,7747`, `LL = 0,4991`, `Brier = 0,1742`. | Đổi thành **“mốc tham chiếu ước lượng (từ Train)”** trong `06_FINAL`, `CH01`, `CH05`, `CH06`, `app/app.py`, biểu đồ `ch06_ablation_and_bayes.png` (`Mốc t.chiếu (Train)`) và slide/kịch bản. |
| **5** | **Không so trực tiếp `AP` giữa Olist và DataCo** | `AP` phụ thuộc tỷ lệ lớp dương (`Olist 4,28%` vs `DataCo 57,54%`). | Cập nhật `CH01_OVERVIEW.md`, `CH06_DASHBOARD.md`, `06_FINAL` và **Slide 3**: bỏ nhận định “AP cao hơn = bài toán tốt hơn”; giải thích khách quan chuyển sang DataCo để minh họa quy trình KHDL có tín hiệu tại $t_0$. |
| **6** | **Dữ liệu có dấu hiệu mô phỏng** | Quy luật `0%/100%` quá sạch và phân phối đều `{2..6}` ngày ở `Second`/`Standard Class`. | Gỡ khuyến nghị *“sửa SLA ngay”* ở `CH01`, `CH05`, `CH06`, `06_FINAL` và **Slide 16**; nêu rõ **hạn chế dữ liệu mô phỏng**, cần kiểm chứng trên dữ liệu doanh nghiệp thật. |
| **7** | **Phạm vi áp dụng chưa rõ** | **`CANCELED`: `1.367 (2,08%)`** + **`SUSPECTED_FRAUD`: `1.488 (2,26%)`** = **`2.855 / 65.752` đơn (`4,34%`)**. | Ghi rõ tại `CH01`, `CH05`, `CH06`, `06_FINAL`, **Slide 4 & Slide 16**: tại $t_0$ chưa biết trước đơn nào bị hủy/nghi gian lận → kết quả **chỉ áp dụng cho `95,66%` đơn hợp lệ** ngoài hai nhóm này. |

---

## 2. Danh sách bảng số liệu kiểm chứng mới (`reports/tables/`)

- `lecturer_review_comparison.csv` — đối chứng đầy đủ **Luật đơn giản**, **`LR + tương tác (C=1,0)`**, và **Mốc tham chiếu (Train)**.
- `lecturer_review_bootstrap.csv` — kiểm định chênh lệch **Bootstrap cặp (`B = 1.000`)**.
- `test_certainty_breakdown.csv` — bóc tách nhóm chắc chắn trễ (`18,10%`), luôn đúng hạn (`2,52%`) và nhóm bất định (`79,37%`).

---

## 3. Danh sách tệp mã nguồn & báo cáo đã đồng bộ trên `len-brand`

- **Notebook FINAL đã thực thi lại sạch (`11/11` code cell, `70` output, `0` lỗi):** `notebooks/06_FINAL_tong_hop_do_an.ipynb` (sinh bởi `src/build_ch6_final_notebook.py`).
- **Biểu đồ cập nhật nhãn mới:** `reports/figures/ch06_ablation_and_bayes.png` (đổi nhãn cột phải thành `Mốc t.chiếu (Train)`).
- **Báo cáo chương Markdown:** `reports/chapters/CH01_OVERVIEW.md`, `CH05_RESULTS.md`, `CH06_DASHBOARD.md`, `APPENDIX.md`.
- **Ứng dụng Dashboard Streamlit:** `app/app.py` (đổi nhãn `Mốc tham chiếu ước lượng (tập Train)`).
- **Kiểm thử tự động:** `tests/test_final_presentation_flow.py` — **`pytest -q`: `20 passed`**.
- **Tài liệu thuyết trình & Word đã khôi phục an toàn trong `reports/`:**
  - `reports/slides_DataCo_ThucTe_Dashboard_GR02.html` *(bộ 16 slide thực tế đã sửa đủ 7 góp ý)*
  - `reports/Kich_Ban_16_Slide_ThucTe_Dashboard_GR02_v2.docx` *(kịch bản cầm tay 6 trang đã sửa đủ 7 góp ý)*
  - Các bản tham khảo cũ (`slides_GR02_DataCo.html`, `slides_DataCo_PhanTich_Va_DanhGia_GR02.html`, `Phan_Tich_Bieu_Do_Va_Tong_Quan_CSV_GR02_DataCo.docx`, `Bao_Cao_Do_An_KHDL_GR02_DataCo.docx`, `diag_*.png`).
