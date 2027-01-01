# Giao thức thực nghiệm GR02 (DataCo — `gr02-dataco-temporal-v1`)

1. **Nguồn dữ liệu chung:** `data/processed/orders_model_ready.csv` (62.897 đơn hợp lệ, 1 dòng / `order_id`), khóa bằng mã băm `SHA256` và `split_id = 5fecbc70414ee4d77635`.
2. **Temporal Split 70/15/15 + Label Maturity:**
   - Sắp xếp tăng dần theo `(order_date, order_id)`.
   - Train (`n = 43.828`, loại `199` đơn chưa trưởng thành): chỉ giữ đơn có `shipping_date < validation_start`.
   - Validation (`n = 9.242`, loại `193` đơn chưa trưởng thành): chỉ giữ đơn có `shipping_date < test_start`.
   - Frozen Test (`n = 9.435`): **tuyệt đối không fit, không chọn siêu tham số, không chỉnh ngưỡng trên Test**.
3. **Tiền xử lý `Train-only`:** `SimpleImputer` + `StandardScaler` (LR, MLP) và `OneHotEncoder(handle_unknown="ignore")` cho mọi mô hình.
4. **4 mô hình đánh giá chung:** `Dummy (Prior)`, `Logistic Regression (L2)`, `Random Forest (class_weight=None)`, `MLP (Adam + L2 + early_stopping)`.
5. **Quy tắc chọn Champion & ngưỡng (chỉ trên Validation):**
   - Champion: mô hình có **Validation AP cao nhất** (phá hòa bằng Log-Loss thấp nhất) → **Random Forest** (`val_AP = 0,8566`).
   - Báo cáo minh bạch **3 thiết lập ngưỡng**: $\tau_{\text{F1}}$ (quét 0,10–0,90), $\tau = 0{,}50$ (ngưỡng Bayes đối xứng) và $\tau_{\text{MCC}}$ (khuyến nghị vận hành).
6. **Bộ chỉ số đầy đủ trên Frozen Test:**
   - Xếp hạng xác suất: **ROC-AUC**, **AP (PR-AUC)** (+ đường cong ROC/PR).
   - Hiệu chuẩn & *proper scoring rules*: **Log-Loss**, **Brier Score**, **ECE (10 bins)** (+ Calibration Curve).
   - Phân loại theo ngưỡng: **Accuracy**, **Balanced Accuracy**, **Precision**, **Recall**, **Specificity**, **F1-score**, **MCC**, **Confusion Matrix**.
   - Vận hành & thống kê: **Precision@K / Recall@K / Lift@K**, **Bootstrap 95% CI ($B=1.000$)**, **Bayes Limit**, **Ablation Study**, **Error Analysis theo phân khúc**.
