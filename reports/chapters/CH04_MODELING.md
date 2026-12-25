# Chương 4 · Thiết kế thực nghiệm và huấn luyện 4 mô hình

---

## 4.1 Chiến lược chia tập theo thời gian (*Temporal Split*) & Label Maturity

Khác với chia ngẫu nhiên dễ làm lọt quy luật tương lai vào huấn luyện, nhóm sắp xếp **62.897 đơn hàng hợp lệ** theo `(order_date, order_id)` và chia theo tỷ lệ **70% / 15% / 15%**, đồng thời áp dụng kiểm soát **Label Maturity** (`shipping_date < cutoff`):

- Một đơn hàng trong Train chỉ được giữ lại nếu đã hoàn tất giao hàng **trước thời điểm bắt đầu Validation**.
- Một đơn hàng trong Validation chỉ được giữ lại nếu đã hoàn tất giao hàng **trước thời điểm bắt đầu Test**.
- Toàn bộ giao thức được khóa bằng **`split_id = 5fecbc70414ee4d77635`** và mã băm SHA256 của dữ liệu `orders_model_ready.csv`.

| Tập dữ liệu | Khoảng thời gian đặt đơn | Số đơn giữ lại | Đơn loại (chưa trưởng thành) | Tỷ lệ giao trễ | Thị trường xuất hiện | Ngành hàng mới so với Train |
|---|---|---:|---:|---:|---|---:|
| **Train** | 01/01/2015 – 16/03/2017 | **43.828** | 199 | **57,29%** | Africa, Europe, LATAM, Pacific Asia, USCA | 0 |
| **Validation** | 16/03/2017 – 04/09/2017 | **9.242** | 193 | **56,77%** | Europe, LATAM | 0 |
| **Test (frozen)** | 05/09/2017 – 31/01/2018 | **9.435** | — | **57,54%** | Europe, Pacific Asia | **5** |

![Chia tập theo thời gian có kiểm soát Label Maturity](../figures/temporal_split.png)

---

## 4.2 Tiền xử lý `Train-only` và chống rò rỉ

Mọi phép biến đổi đều được đóng gói trong `sklearn.pipeline.Pipeline` + `ColumnTransformer` và **chỉ `fit` trên tập Train**:
- **Với Logistic Regression & MLP:** điền thiếu số bằng `median` → chuẩn hóa `StandardScaler`; điền thiếu phân loại bằng `most_frequent` → `OneHotEncoder(handle_unknown="ignore")`.
- **Với Random Forest:** điền thiếu số bằng `median` (không cần scale cho mô hình cây); điền thiếu phân loại bằng `most_frequent` → `OneHotEncoder(handle_unknown="ignore")`.

---

## 4.3 Kết quả tinh chỉnh siêu tham số và chọn mô hình trên Validation

Nhóm huấn luyện và so sánh cấu hình của cả 4 mô hình trên **cùng tập Train/Validation** (chi tiết toàn bộ 18 lượt chạy tại [validation_tuning_log.csv](../tables/validation_tuning_log.csv)). Tiêu chí chọn **Champion** là **`AP` cao nhất trên Validation** (phá hòa bằng `Log-Loss` thấp nhất), tuyệt đối không chạm vào tập Test.

| Mô hình (phụ trách) | Cấu hình tối ưu chốt trên Validation | Val ROC-AUC | Val AP | Val Log-Loss | Val Brier | Val ECE | $\tau_{\text{F1}}$ | $\tau_{\text{MCC}}$ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| **Dummy (Prior)** (Trúc Chi) | `strategy='prior'` | 0,5000 | 0,5677 | 0,6840 | 0,2454 | 0,0052 | 0,10 | 0,60 |
| **Logistic Regression** (GR02) | `C=5.0, penalty='l2', solver='lbfgs'` | 0,7519 | 0,8393 | 0,5364 | 0,1875 | **0,0234** | 0,10 | 0,50 |
| **Random Forest** (Ngọc Lan) ★ | `n_estimators=250, max_depth=None, min_samples_leaf=5, class_weight=None` | **0,7793** | **0,8566** | 0,5111 | **0,1763** | 0,0309 | 0,25 | 0,55 |
| **MLP** (Tấn Lên) | `hidden=(32,), alpha=0.001, relu, adam, early_stopping (34 epochs)` | 0,7780 | 0,8545 | **0,5107** | 0,1777 | 0,0340 | 0,30 | 0,60 |

★ **Champion được khóa trước khi mở Test:** **Random Forest** (`val_AP = 0,8566`, `val_ROC_AUC = 0,7793`, `val_Brier = 0,1763`).

![Đường cong hội tụ quá trình huấn luyện MLP](../figures/mlp_training_loss.png)

---

## 4.4 Phát hiện về lựa chọn ngưỡng trên Validation: $\tau_{\text{F1}}$ vs $\tau_{\text{MCC}}$

Ngay trên tập Validation, khi quét ngưỡng $\tau \in [0{,}10;\, 0{,}90]$ bước `0,05`:
- Nếu **tối đa hóa F1**: vì tỷ lệ giao trễ tới **56,77%**, chỉ số F1 của chiến lược "đoán tất cả là trễ" đã đạt **0,7243**, kéo ngưỡng tối ưu xuống rất thấp ($\tau_{\text{F1}} = 0{,}10$ ở Dummy/LR, $0{,}25$ ở RF, $0{,}30$ ở MLP) làm `Specificity` tụt mạnh xuống `0%–17%`!
- Nếu **tối đa hóa MCC**: ngưỡng tự nhiên dịch lên quanh điểm cân bằng Bayes ($\tau_{\text{MCC}} = 0{,}50$ ở LR, **$0{,}55$ ở RF**, $0{,}60$ ở MLP), cho `MCC` nhảy vọt lên **0,476 – 0,509** trên Validation!

Vì vậy nhóm **khóa và báo cáo minh bạch cả 3 thiết lập ngưỡng** khi đánh giá Test ở Chương 5: $\tau_{\text{F1}}$ (theo giao thức gốc), $\tau = 0{,}50$ (ngưỡng lý thuyết Bayes cho chi phí đối xứng) và $\tau_{\text{MCC}}$ (ngưỡng khuyến nghị vận hành).
