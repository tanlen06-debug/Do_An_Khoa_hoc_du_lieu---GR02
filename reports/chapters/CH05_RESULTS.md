# Chương 5 · Đánh giá độc lập trên Frozen Test và phân tích lỗi

Tập **Frozen Test** gồm **9.435 đơn hàng** (`05/09/2017 – 31/01/2018`, **5.429 trễ = 57,54%**, **4.006 đúng hạn = 42,46%**). Không một mô hình, siêu tham số hay ngưỡng quyết định nào được chỉnh lại dựa trên Test.

---

## 5.1 Kết quả tổng thể các chỉ số xác suất & hiệu chuẩn (không phụ thuộc ngưỡng)

| Mô hình | ROC-AUC (95% CI) | AP (95% CI) | Log-Loss (95% CI) | Brier Score (95% CI) | ECE (10 bin) | Mean Pred vs Thực tế |
|---|---:|---:|---:|---:|---:|---:|
| **Dummy (Prior)** | 0,5000 `[0,500; 0,500]` | 0,5754 `[0,565; 0,585]` | 0,6817 `[0,679; 0,685]` | 0,2443 `[0,243; 0,246]` | 0,0025 | 0,5729 vs 0,5754 |
| **Logistic Regression** | 0,7485 `[0,739; 0,759]` | 0,8395 `[0,831; 0,848]` | 0,5384 `[0,531; 0,546]` | 0,1885 `[0,185; 0,192]` | **0,0175** | 0,5762 vs 0,5754 |
| **Random Forest** ★ | **0,7735** `[0,764; 0,783]` | **0,8561** `[0,848; 0,864]` | **0,5183** `[0,511; 0,526]` | **0,1783** `[0,175; 0,181]` | 0,0446 | 0,5833 vs 0,5754 |
| **MLP** | 0,7627 `[0,753; 0,772]` | 0,8454 `[0,837; 0,853]` | 0,5362 `[0,526; 0,546]` | 0,1873 `[0,183; 0,191]` | 0,0514 | 0,5796 vs 0,5754 |
| *Bayes Limit (tham chiếu)* | *0,7747* | *0,8247\** | *0,4991* | *0,1742* | — | — |

*\*Lưu ý toán học về AP của Bayes Limit:* dù đường cong Precision–Recall của Bayes Limit (nét đứt đen) nằm **trên** cả 3 mô hình học máy ở mọi mức Recall, công thức bậc thang `average_precision_score` phạt hiện tượng **đồng hạng rời rạc (*ties*)** do Bayes Limit chỉ có 8 mức xác suất (ví dụ 1.708 đơn cùng nhận xác suất 1,0 và 5.646 đơn cùng nhận ~0,40).

![Đường cong ROC và Precision–Recall trên Frozen Test](../figures/roc_pr_curves_test.png)

![Đường cong hiệu chuẩn xác suất trên Frozen Test](../figures/calibration_curve_test.png)

**Nhận xét chính:**
- **Cả 3 mô hình ML/DL đều vượt xa Dummy baseline** trên mọi chỉ số xếp hạng và hàm mất mát (AP tăng **+0,264 đến +0,281**, ROC-AUC tăng **+0,249 đến +0,274**, Log-Loss giảm **0,143 đến 0,163**).
- **Random Forest (Champion)** đạt **ROC-AUC = 0,7735**, chỉ còn cách trần lý thuyết Bayes **0,0012**, và Brier Score **0,1783** (cách phương sai bất khả giảm **0,1742** đúng **0,0041**).
- **Logistic Regression** tuy thấp hơn về khả năng phân tách phi tuyến nhưng lại **hiệu chuẩn xác suất tốt nhất** trong 3 mô hình học được (**ECE = 0,0175**, độ lệch trung bình toàn cục chỉ `+0,0008`).

---

## 5.2 Kết quả phân loại theo 3 thiết lập ngưỡng (chứng minh "bẫy ngưỡng F1")

### (a) Ngưỡng tối ưu **F1** từ Validation (`model_metrics.csv`)
| Mô hình | $\tau_{\text{F1}}$ | Accuracy | Balanced Acc | Precision | Recall | Specificity | F1 | MCC | TP | FP | FN | TN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dummy | 0,10 | 0,5754 | 0,5000 | 0,5754 | 1,0000 | 0,0000 | 0,7305 | 0,0000 | 5.429 | 4.006 | 0 | 0 |
| Logistic Regression | 0,10 | 0,5754 | 0,5000 | 0,5754 | 1,0000 | 0,0000 | 0,7305 | 0,0000 | 5.429 | 4.006 | 0 | 0 |
| Random Forest ★ | 0,25 | 0,5980 | 0,5266 | 0,5887 | 1,0000 | 0,0532 | **0,7411** | **0,1769** | 5.429 | 3.793 | 0 | 213 |
| MLP | 0,30 | 0,6120 | 0,5543 | 0,6052 | 0,9365 | 0,1722 | 0,7353 | 0,1719 | 5.084 | 3.316 | 345 | 690 |

![Ma trận nhầm lẫn của 4 mô hình tại ngưỡng tối ưu F1](../figures/confusion_matrices_test.png)

### (b) Ngưỡng tối ưu **MCC** từ Validation (`model_metrics_mcc.csv` — khuyến nghị vận hành)
| Mô hình | $\tau_{\text{MCC}}$ | Accuracy | Balanced Acc | Precision | Recall | Specificity | F1 | MCC | TP | FP | FN | TN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dummy | 0,60 | 0,4246 | 0,5000 | 0,0000 | 0,0000 | 1,0000 | 0,0000 | 0,0000 | 0 | 0 | 5.429 | 4.006 |
| Logistic Regression | 0,50 | 0,6959 | 0,7181 | 0,8515 | 0,5712 | 0,8650 | 0,6837 | 0,4428 | 3.101 | 541 | 2.328 | 3.465 |
| **Random Forest** ★ | **0,55** | **0,7238** | **0,7477** | **0,8948** | 0,5892 | **0,9061** | 0,7106 | **0,5047** | 3.199 | **376** | 2.230 | **3.630** |
| MLP | 0,60 | 0,7137 | 0,7315 | 0,8465 | 0,6137 | 0,8492 | **0,7116** | 0,4641 | 3.332 | 604 | 2.097 | 3.402 |

### (c) Ngưỡng lý thuyết mặc định **$\tau = 0{,}50$** (`model_metrics_t050.csv`)
| Mô hình | Accuracy | Balanced Acc | Precision | Recall | Specificity | F1 | MCC | TP | FP | FN | TN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Dummy | 0,5754 | 0,5000 | 0,5754 | 1,0000 | 0,0000 | 0,7305 | 0,0000 | 5.429 | 4.006 | 0 | 0 |
| Logistic Regression | 0,6959 | 0,7181 | 0,8515 | 0,5712 | 0,8650 | 0,6837 | 0,4428 | 3.101 | 541 | 2.328 | 3.465 |
| **Random Forest** ★ | **0,7172** | **0,7360** | **0,8559** | 0,6115 | **0,8605** | 0,7134 | **0,4741** | 3.320 | **559** | 2.109 | **3.447** |
| MLP | 0,7042 | 0,7135 | 0,7971 | **0,6519** | 0,7751 | **0,7172** | 0,4228 | 3.539 | 901 | 1.890 | 3.105 |

![So sánh tổng hợp 4 mô hình trên Frozen Test](../figures/model_comparison_test.png)

> **Kết luận phương pháp luận cực kỳ quan trọng:** nếu chỉ báo cáo mỗi `F1`, nhóm sẽ vô tình đánh giá sai rằng Dummy (0,7305) gần bằng Random Forest (0,7411)! Nhờ dùng đồng bộ `MCC`, `Balanced Accuracy`, `ROC-AUC`, `AP`, `Log-Loss`, `Brier Score` và báo cáo ngưỡng $\tau_{\text{MCC}}$, giá trị thật của **Random Forest** lộ rõ: giảm **90,6%** cảnh báo giả (`FP` từ **3.793** xuống **376**) trong khi đạt **`Accuracy = 72,38%`** (trùng khớp Bayes Limit **72,38%**!), **`Precision = 89,48%`** và **`MCC = 0,5047`**.

---

## 5.3 Thí nghiệm đối chứng (*Ablation Study*) & giải thích đặc trưng

Chi tiết tại [ablation_metrics.csv](../tables/ablation_metrics.csv):

| Thí nghiệm (đánh giá tại $\tau = 0{,}50$) | ROC-AUC | AP | Log-Loss | Brier | Accuracy | MCC |
|---|---:|---:|---:|---:|---:|---:|
| **LR thuần (17 đặc trưng)** | 0,7485 | 0,8395 | 0,5384 | 0,1885 | 0,6959 | 0,4428 |
| **LR + tương tác (`shipping_mode × afternoon`)** | **0,7756** | **0,8585** | **0,5014** | **0,1752** | **0,7176** | **0,4787** |
| Random Forest (17 đặc trưng) | 0,7735 | 0,8561 | 0,5183 | 0,1783 | 0,7172 | 0,4741 |
| MLP (17 đặc trưng) | 0,7627 | 0,8454 | 0,5362 | 0,1873 | 0,7042 | 0,4228 |
| LR (bỏ `shipping_mode`) | 0,5231 | 0,5873 | 0,6824 | 0,2446 | 0,5756 | 0,0116 |
| RF (bỏ `shipping_mode`) | 0,5229 | 0,5972 | 0,6818 | 0,2444 | 0,5702 | -0,0061 |
| *Bayes Limit (`shipping_mode × afternoon`)* | *0,7747* | *0,8247* | *0,4991* | *0,1742* | *0,7238* | *0,5062* |

Kết quả này chứng minh 2 luận điểm toán học đanh thép:
1. Chỉ cần thêm **1 biến tương tác `shipping_mode × is_afternoon`**, Logistic Regression vọt từ `ROC-AUC = 0,7485` lên **`0,7756`**, `Log-Loss` giảm từ `0,5384` xuống **`0,5014`** (sát Bayes `0,4991`!) — khẳng định lý do vì sao mô hình tuyến tính cộng thua Random Forest và MLP trên bộ đặc trưng gốc.
2. Khi **loại `shipping_mode`**, cả LR lẫn RF rơi thẳng về mức đoán ngẫu nhiên (`ROC-AUC ≈ 0,523`, `MCC ≈ 0`) — khẳng định mô hình không học "ăn may" từ rò rỉ dữ liệu hay biến ẩn.

![Top 15 đặc trưng quan trọng RF và hệ số LR](../figures/feature_importance_and_lr_coefs.png)

---

## 5.4 Giá trị vận hành qua xếp hạng **Top-K** & **Lift@K**

| Tỷ lệ / Số đơn ($K$) | Dummy P@K | LR P@K | **RF P@K (TP/K)** | MLP P@K | RF Recall@K | **RF Lift@K** |
|---|---:|---:|---:|---:|---:|---:|
| **5%** (472 đơn) | 53,60% | **100,00%** | **100,00%** (472/472) | **100,00%** | 8,69% | **1,74×** |
| **10%** (944 đơn) | 54,98% | **100,00%** | **100,00%** (944/944) | **100,00%** | 17,39% | **1,74×** |
| **20%** (1.887 đơn) | 56,17% | 95,55% | **97,24%** (1.835/1.887) | 94,86% | 33,80% | **1,69×** |
| **30%** (2.830 đơn) | 56,93% | 90,11% | **92,01%** (2.604/2.830) | 89,40% | 47,96% | **1,60×** |
| **50%** (4.718 đơn) | 56,89% | 76,01% | **77,45%** (3.654/4.718) | 77,36% | 67,31% | **1,35×** |

![Precision@K và Lift@K trên Frozen Test](../figures/topk_test.png)

Nếu đội vận hành chỉ có năng lực kiểm tra trước **1.887 đơn/kỳ (20%)**, dùng **Random Forest** bắt trúng **1.835 đơn thực sự giao trễ (Precision 97,24%, chỉ 52 cảnh báo nhầm)**, so với 1.060 đơn nếu chọn ngẫu nhiên!

---

## 5.5 Phân tích lỗi theo nhóm & kiểm tra Distribution Shift

Trích xuất từ [error_analysis_segments.csv](../tables/error_analysis_segments.csv) (Champion RF):

| Chiều phân nhóm | Nhóm | Số đơn ($n$) | Tỷ lệ trễ thật | Xác suất dự đoán TB | Brier Score | Nhận định |
|---|---|---:|---:|---:|---:|---|
| `shipping_mode` | **First Class** | 1.438 | **100,00%** | 0,9741 | **0,0011** | Học gần như tuyệt đối SLA lỗi |
| `shipping_mode` | **Same Day** | 508 | 53,15% | 0,5299 | **0,0342** | Accuracy đạt **94,88%** nhờ học cutoff 12:00 |
| `shipping_mode` | **Second Class** | 1.843 | 80,25% | 0,7809 | 0,1602 | Chạm phương sai Bernoulli $0{,}8\times0{,}2=0{,}16$ |
| `shipping_mode` | **Standard Class** | 5.646 | 39,71% | 0,4241 | 0,2423 | Chạm phương sai Bernoulli $0{,}4\times0{,}6=0{,}24$ |
| `market` | Europe | 4.055 | 56,97% | 0,5860 | 0,1786 | Ổn định giữa 2 thị trường |
| `market` | Pacific Asia | 5.380 | 57,97% | 0,5813 | 0,1781 | Ổn định giữa 2 thị trường |
| `dept_seen_in_train` | Đã thấy ở Train | 4.887 | 57,27% | 0,5821 | 0,1794 | **Không suy giảm** khi gặp 5 ngành hàng |
| `dept_seen_in_train` | **Mới hoàn toàn ở Test** | **4.548** | 57,83% | 0,5846 | **0,1772** | mới chiếm 48,2% tập Test! |

---

## 5.6 Hạn chế & thiên lệch mẫu

1. **Bản chất dữ liệu mô phỏng:** DataCo sinh độ trễ của `Second Class` và `Standard Class` xấp xỉ đều trên `{2,3,4,5,6}`, nên không thể phân biệt thêm các đơn bên trong cùng nhóm nếu thiếu biến vận hành thực tế (thời tiết, lưu lượng, khoảng cách thực, năng lực hãng vận chuyển).
2. **Thiên lệch chọn mẫu (*selection bias*):** 2.855 đơn `CANCELED` và `SUSPECTED_FRAUD` đã bị loại khỏi bài toán giao trễ; muốn dự đoán rủi ro hủy/gian lận cần xây dựng mô hình phân loại riêng.
3. **Thay đổi danh mục theo thời gian:** Test chỉ có 2 thị trường (`Europe`, `Pacific Asia`) và 5 ngành hàng mới — kết quả cần theo dõi định kỳ nếu mở rộng sang dữ liệu thật.
