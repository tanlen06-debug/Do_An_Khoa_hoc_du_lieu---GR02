# QUY ƯỚC TỔNG HỢP 5 NOTEBOOK → 06_FINAL (DataCo Smart Supply Chain)

**Người chịu trách nhiệm tích hợp cuối:** Tấn Lên (cùng kiểm duyệt chéo của cả nhóm GR02).

## Sơ đồ thực nghiệm & trách nhiệm

| Chủ sở hữu | Notebook | Nội dung |
|---|---|---|
| Tấn Lên | `01_TAN_LEN_chuong_1_6.ipynb` | Ch1/Ch6, huấn luyện & phân tích **MLP**, Dashboard Streamlit |
| Ngọc Lan | `02_NGOC_LAN_chuong_2.ipynb` | Ch2 lý thuyết Toán–ML, tinh chỉnh **Random Forest**, phân tích đặc trưng |
| Lam Linh | `03_LAM_LINH_chuong_3.ipynb` | Ch3 dữ liệu DataCo, gom nhóm `Order Id`, nhãn, EDA & leakage audit |
| Trúc Chi | `04_TRUC_CHI_chuong_4.ipynb` | Ch4 Temporal Split (`split_id = 5fecbc70414ee4d77635`), **Dummy**, chọn Champion & ngưỡng |
| Vĩnh Chi | `05_VINH_CHI_chuong_5.ipynb` | Ch5 đánh giá độc lập 4 mô hình trên Frozen Test, Calibration, Top-K & phân tích lỗi |
| Nhóm GR02 | `06_FINAL_tong_hop_do_an.ipynb` | **Bản FINAL hoàn chỉnh đã chạy thực tế** (toàn bộ bảng, 17 hình ảnh biểu đồ, đối soát & nhận xét phản biện chi tiết) |

## Điều kiện nghiệm thu FINAL (đã đạt)
- [x] Khóa toàn vẹn `SHA256`, `split_id = 5fecbc70414ee4d77635`, không rò rỉ dữ liệu.
- [x] Đầy đủ 4 mô hình (`Dummy`, `Logistic Regression`, `Random Forest`, `MLP`) trên cùng Frozen Test (`n = 9.435`).
- [x] Đầy đủ 4 nhóm chỉ số: `ROC-AUC`, `AP`, `Log-Loss`, `Brier`, `ECE`, `Accuracy`, `Balanced Acc`, `Precision`, `Recall`, `Specificity`, `F1`, `MCC`, `Top-K`/`Lift@K` + Bootstrap 95% CI, Bayes Limit, Ablation.
- [x] Hiển thị đầy đủ biểu đồ trực tiếp trong `06_FINAL_tong_hop_do_an.ipynb` (kèm 4 biểu đồ tổng hợp chuyên sâu của Chương 6).
- [x] Có mục **nhận xét phản biện chi tiết** bằng tiếng Việt đánh giá tính hợp lý & giới hạn của DataCo.
- [x] Toàn bộ `pytest -q` passed (không có output traceback lỗi).
