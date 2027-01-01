# Chương 2 · Cơ sở Toán cho máy học, thuật toán và chỉ số đánh giá

Chương này trình bày chặt chẽ cơ sở toán học nối trực tiếp giữa **Toán cho máy học** (đại số tuyến tính, giải tích/tối ưu hóa, xác suất–thống kê) với **4 mô hình thực nghiệm** và **bộ chỉ số đánh giá đầy đủ** của đồ án.

---

## 2.1 Khung bài toán học có giám sát và giới hạn Bayes

Cho tập dữ liệu $\mathcal{D} = \{(\mathbf{x}_i, y_i)\}_{i=1}^{n}$ với $\mathbf{x}_i \in \mathbb{R}^d$ (sau khi điền thiếu, chuẩn hóa biến số và mã hóa one-hot biến phân loại) và $y_i \in \{0, 1\}$. Với phân phối chưa biết $P(\mathbf{X}, Y)$, mục tiêu là học hàm ước lượng xác suất hậu nghiệm:

$$
\eta(\mathbf{x}) = P(Y = 1 \mid \mathbf{X} = \mathbf{x}) \in [0, 1].
$$

Theo lý thuyết quyết định Bayes, dưới hàm mất mát `0–1`, bộ phân loại tối ưu hóa xác suất đúng là:

$$
f^*(\mathbf{x}) = \mathbf{1}\!\left[\eta(\mathbf{x}) \ge \frac{1}{2}\right],
\qquad
R^* = \mathbb{E}_{\mathbf{X}}\!\left[\min(\eta(\mathbf{X}),\, 1 - \eta(\mathbf{X}))\right].
$$

Giá trị $R^*$ là **sai số Bayes bất khả giảm (irreducible error)**: không một mô hình nào chỉ sử dụng $\mathbf{X}$ tại thời điểm $t_0$ có thể vượt qua giới hạn này. Tương tự, với hàm mất mát **Brier Score**, độ rủi ro nhỏ nhất chính là phương sai có điều kiện trung bình $\mathbb{E}[\eta(\mathbf{X})(1-\eta(\mathbf{X}))]$. Nhóm dùng chính nguyên lý này ở Chương 5 để kiểm chứng xem **Random Forest** và **MLP** đã tiệm cận trần lý thuyết của dữ liệu DataCo hay chưa.

---

## 2.2 Cơ sở toán học của 4 mô hình

### 2.2.1 Dummy Classifier (Baseline theo xác suất tiên nghiệm — Trúc Chi)
Mô hình đối chứng chỉ học tỷ lệ giao trễ trên tập Train:

$$
\hat{p}_{\text{Dummy}}(\mathbf{x}) = \hat{\pi} = \frac{1}{n_{\text{tr}}} \sum_{i \in \text{Train}} y_i.
$$

Vì điểm dự đoán là hằng số nên $\text{ROC-AUC} = 0{,}5000$, $\text{AP}$ bằng đúng tỷ lệ dương của tập đánh giá, và khi dự đoán toàn bộ là lớp dương hoặc âm thì $\text{MCC} = 0$. Mọi mô hình có giá trị phải vượt rõ ràng mốc này.

### 2.2.2 Logistic Regression với chuẩn hóa L2 (Tuyến tính / GLM — bổ sung Toán–ML)
Mô hình giả định **log-odds** là hàm tuyến tính của đặc trưng:

$$
\log \frac{p_i}{1 - p_i} = \mathbf{w}^\top \mathbf{x}_i + b,
\qquad
\hat{p}_i = \sigma(z_i) = \frac{1}{1 + e^{-z_i}}, \quad z_i = \mathbf{w}^\top \mathbf{x}_i + b.
$$

Ước lượng hợp lý cực đại (MLE) có ràng buộc L2 (*Ridge penalty*, với $C = 1/\lambda$ trong scikit-learn) tương đương bài toán tối ưu **lồi toàn cục**:

$$
\min_{\mathbf{w}, b} \; \mathcal{L}_{\text{LR}}(\mathbf{w}, b)
= -\frac{1}{n}\sum_{i=1}^{n}\left[y_i \log \hat{p}_i + (1 - y_i)\log(1 - \hat{p}_i)\right]
+ \frac{1}{2nC}\|\mathbf{w}\|_2^2.
$$

Nhờ đạo hàm $\frac{\partial \mathcal{L}}{\partial \mathbf{w}} = \frac{1}{n}\mathbf{X}^\top(\hat{\mathbf{p}} - \mathbf{y}) + \frac{1}{nC}\mathbf{w}$ và ma trận Hessian nửa xác định dương $\mathbf{H} = \frac{1}{n}\mathbf{X}^\top \mathbf{D} \mathbf{X} + \frac{1}{nC}\mathbf{I}$ (với $D_{ii} = \hat{p}_i(1-\hat{p}_i)$), thuật toán `L-BFGS` hội tụ ổn định về nghiệm tối ưu duy nhất. Mỗi hệ số $w_j$ cho diễn giải trực tiếp qua **tỷ số chênh (*odds ratio*)** $e^{w_j}$.

**Hạn chế cấu trúc:** vì $z_i$ chỉ là tổ hợp cộng tuyến tính, Logistic Regression thuần **không tự học được tương tác phi tuyến** (chẳng hạn `shipping_mode = Same Day` kết hợp `order_hour >= 12`), trừ khi bổ sung rõ ràng biến tương tác (được kiểm chứng trong Ablation Study ở Chương 5).

### 2.2.3 Random Forest Classifier (Ngọc Lan)
Random Forest huấn luyện $B = 250$ cây quyết định trên các mẫu bootstrap độc lập. Tại mỗi nút $t$, thuật toán chọn ngẫu nhiên một tập con đặc trưng và tìm phép tách tối đa hóa độ giảm **chỉ số Gini**:

$$
G(t) = 1 - \sum_{c \in \{0,1\}} p(c \mid t)^2,
\qquad
\Delta G = G(t) - \frac{n_L}{n_t} G(L) - \frac{n_R}{n_t} G(R).
$$

Xác suất dự đoán cuối là trung bình cộng trên $B$ cây:

$$
\hat{p}_{\text{RF}}(\mathbf{x}) = \frac{1}{B}\sum_{b=1}^{B} \hat{p}_b(y = 1 \mid \mathbf{x}).
$$

Điểm mạnh then chốt trên bài toán này là: **(1)** cây quyết định tự động học được phép tách bậc thang phi tuyến kiểu `shipping_mode = Same Day AND order_hour >= 12` mà không cần tạo biến tương tác thủ công; **(2)** sử dụng `class_weight=None` trên dữ liệu cân bằng tương đối (57/43) giúp **bảo toàn xác suất hậu nghiệm thực tế** cho Log-Loss, Brier Score và Calibration.

### 2.2.4 Multilayer Perceptron — MLP (Tấn Lên)
MLP là mạng nơ-ron truyền thẳng với hàm kích hoạt phi tuyến `ReLU` tại các lớp ẩn và `sigmoid` ở đầu ra:

$$
\mathbf{h}^{(0)} = \mathbf{x}', \qquad
\mathbf{h}^{(l)} = \operatorname{ReLU}\!\left(\mathbf{W}_l \mathbf{h}^{(l-1)} + \mathbf{b}_l\right), \qquad
\hat{p}_{\text{MLP}}(\mathbf{x}) = \sigma\!\left(\mathbf{w}^\top \mathbf{h}^{(L)} + b\right).
$$

Mạng tối ưu hóa hàm **Binary Cross-Entropy + chuẩn hóa Frobenius L2**:

$$
\mathcal{L}_{\text{MLP}}
= -\frac{1}{n}\sum_{i=1}^{n}\left[y_i \log \hat{p}_i + (1 - y_i)\log(1 - \hat{p}_i)\right]
+ \frac{\alpha}{2n}\sum_{l}\|\mathbf{W}_l\|_F^2
$$

bằng thuật toán **Adam** (cập nhật momentum bậc 1 và bậc 2 theo mini-batch 256) kết hợp **early stopping** trên 10% giữ lại nội bộ của tập Train. Vì sử dụng hàm mất mát không lồi theo $\mathbf{W}_l$, MLP có thể xấp xỉ bề mặt quyết định phi tuyến nhưng phụ thuộc chuẩn hóa đầu vào (`StandardScaler` fit train-only) và dễ có độ sai lệch hiệu chuẩn cao hơn Logistic Regression.

---

## 2.3 Cơ sở toán học của 4 nhóm chỉ số đánh giá

### Nhóm 1 — Đánh giá khả năng xếp hạng xác suất (không phụ thuộc ngưỡng $\tau$)
- **ROC-AUC:** diện tích dưới đường cong $\text{TPR}(\tau)$ theo $\text{FPR}(\tau)$, đồng thời bằng xác suất mô hình chấm điểm cho một đơn trễ ngẫu nhiên cao hơn một đơn đúng hạn ngẫu nhiên:
  $$
  \operatorname{ROC\text{-}AUC} = P\!\left(\hat{p}(X^+) > \hat{p}(X^-)\right) + \frac{1}{2}P\!\left(\hat{p}(X^+) = \hat{p}(X^-)\right).
  $$
- **Average Precision (AP / PR-AUC):** tổng hợp độ chính xác có trọng số theo mức tăng Recall trên đường cong Precision–Recall:
  $$
  \operatorname{AP} = \sum_{j}(R_j - R_{j-1}) P_j.
  $$
  > **Lưu ý toán học quan trọng về điểm bằng nhau (*ties*):** công thức bậc thang `average_precision_score` của scikit-learn có thể đánh giá **thấp hơn** khi nhiều mẫu có xác suất rời rạc trùng hệt nhau (ví dụ ở bộ ước lượng Bayes 8 giá trị rời rạc trong Chương 5), dù đường cong PR nằm cao hơn. Do đó nhóm báo cáo song song **cả đường cong ROC/PR lẫn AP**.

### Nhóm 2 — Đánh giá chất lượng & hiệu chuẩn xác suất (*Proper Scoring Rules*)
- **Log-Loss (Binary Cross-Entropy):** thước đo nghiêm ngặt liên hệ trực tiếp với MLE và độ phân kỳ KL:
  $$
  \operatorname{LogLoss} = -\frac{1}{n}\sum_{i=1}^{n}\left[y_i \log \hat{p}_i + (1 - y_i)\log(1 - \hat{p}_i)\right].
  $$
- **Brier Score:** sai số bình phương trung bình của xác suất dự đoán:
  $$
  \operatorname{Brier} = \frac{1}{n}\sum_{i=1}^{n}(\hat{p}_i - y_i)^2.
  $$
- **ECE (Expected Calibration Error — 10 bins đều):** đo khoảng cách trung bình có trọng số giữa xác suất dự đoán trung bình và tần suất giao trễ thực tế trong từng khoảng:
  $$
  \operatorname{ECE} = \sum_{m=1}^{M}\frac{|B_m|}{n}\,\left|\operatorname{acc}(B_m) - \operatorname{conf}(B_m)\right|.
  $$

### Nhóm 3 — Đánh giá phân loại theo ngưỡng $\tau$ (từ ma trận nhầm lẫn)
Với $\text{TN}, \text{FP}, \text{FN}, \text{TP}$:

$$
\text{Accuracy} = \frac{TP+TN}{N}, \qquad
\text{Precision} = \frac{TP}{TP+FP}, \qquad
\text{Recall (TPR)} = \frac{TP}{TP+FN},
$$

$$
\text{Specificity (TNR)} = \frac{TN}{TN+FP}, \qquad
\text{Balanced Accuracy} = \frac{\text{Recall} + \text{Specificity}}{2}, \qquad
F_1 = \frac{2PR}{P+R},
$$

$$
\operatorname{MCC} = \frac{TP\cdot TN - FP\cdot FN}{\sqrt{(TP+FP)(TP+FN)(TN+FP)(TN+FN)}} \in [-1, 1].
$$

**Lý do bắt buộc phải báo cáo MCC và Balanced Accuracy cùng F1:** khi lớp dương chiếm **57,5%**, chỉ số F1 có thiên lệch nghiêm trọng với việc đoán toàn bộ là lớp dương ($F_1 = 2 \cdot 0{,}575 / (1 + 0{,}575) = 0{,}7305$ dù không học được gì!), trong khi $\text{MCC} = 0$ và $\text{Balanced Accuracy} = 0{,}50$ lập tức phát hiện mô hình vô dụng.

### Nhóm 4 — Đánh giá vận hành (Top-K & Lift)
Sắp xếp các đơn theo $\hat{p}_i$ giảm dần và xét tập $S_K$ gồm $K$ đơn đầu:

$$
P@K = \frac{1}{K}\sum_{i \in S_K} y_i, \qquad
R@K = \frac{1}{N_+}\sum_{i \in S_K} y_i, \qquad
\operatorname{Lift}@K = \frac{P@K}{N_+/N}.
$$

### Khoảng tin cậy Bootstrap 95%
Để đánh giá độ bất định thống kê trên tập Test ($n = 9.435$), nhóm lấy mẫu lại có hoàn lại $B = 1.000$ lần và trích khoảng tin cậy phân vị $[q_{2{,}5\%}, q_{97{,}5\%}]$ cho từng chỉ số.
