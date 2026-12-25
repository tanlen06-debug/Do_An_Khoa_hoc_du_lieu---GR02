# GR02 · Tóm tắt công thức 4 mô hình và trọn bộ chỉ số đánh giá (DataCo)

Tài liệu chi tiết đầy đủ kèm diễn giải chứng minh được trình bày tại [Chương 2 báo cáo](../reports/chapters/CH02_THEORY.md).

## 1. Bốn mô hình thực nghiệm
1. **Dummy Classifier (`strategy="prior"`):** $\hat{p}(\mathbf{x}) = \hat{\pi}_{\text{Train}} = 0{,}5729$.
2. **Logistic Regression (L2, `C=5.0`, `lbfgs`):**
   $$\hat{p}(\mathbf{x}) = \sigma(\mathbf{w}^\top \mathbf{x} + b), \qquad \min_{\mathbf{w}, b}\;\text{BCE} + \frac{1}{2nC}\|\mathbf{w}\|_2^2.$$
3. **Random Forest (`n_estimators=250, min_samples_leaf=5, class_weight=None`):**
   $$\hat{p}(\mathbf{x}) = \frac{1}{B}\sum_{b=1}^{B}\hat{p}_b(y=1\mid\mathbf{x}), \qquad G(t) = 1 - \sum_{c\in\{0,1\}} p(c\mid t)^2.$$
4. **MLP (`hidden=(32,), alpha=0.001, relu, adam, early_stopping`):**
   $$\mathbf{h}^{(1)} = \operatorname{ReLU}(\mathbf{W}_1 \mathbf{x}' + \mathbf{b}_1), \qquad \hat{p}(\mathbf{x}) = \sigma(\mathbf{w}^\top \mathbf{h}^{(1)} + b).$$

## 2. Bốn nhóm chỉ số đánh giá
- **Xếp hạng:** `ROC-AUC`, `Average Precision (AP)`.
- **Hiệu chuẩn & Proper Scoring Rules:** `Log-Loss`, `Brier Score`, `ECE (10 bins)`.
- **Phân loại theo ngưỡng $\tau$:** `Accuracy`, `Balanced Accuracy`, `Precision`, `Recall`, `Specificity`, `F1`, `MCC` (báo cáo đủ $\tau_{\text{F1}}$, $\tau=0{,}50$, $\tau_{\text{MCC}}$).
- **Vận hành & bất định:** `Precision@K`, `Recall@K`, `Lift@K`, **Bootstrap 95% CI ($B=1.000$)**, **Bayes Limit**.

## 3. Liên kết mã nguồn
- Hàm chỉ số & Calibration/ECE: [`src/experiment.py`](../src/experiment.py)
- Huấn luyện, tinh chỉnh & đánh giá trọn gói: [`src/pipeline_dataco.py`](../src/pipeline_dataco.py)
