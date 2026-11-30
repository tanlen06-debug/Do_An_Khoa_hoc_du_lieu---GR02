# GR02 · Mô hình và công thức đánh giá

## Random Forest · Ngọc Lan

Random Forest huấn luyện nhiều cây quyết định trên các mẫu bootstrap. Mỗi nút xét một tập con ngẫu nhiên của số đặc trưng. Với tiêu chí Gini, độ hỗn tạp của nút $t$ và độ giảm khi tách thành hai nút con là

$$
G(t)=1-\sum_{c\in\{0,1\}}p(c\mid t)^2,
\qquad
\Delta G=G(t)-\frac{W_L}{W_t}G(L)-\frac{W_R}{W_t}G(R).
$$

$p(c\mid t)$ là tỷ lệ có trọng số của lớp $c$ tại nút. $W_t,W_L,W_R$ là tổng trọng số mẫu tại nút cha và hai nút con. Điểm lớp trễ của rừng là trung bình điểm do $B$ cây trả ra.

$$
\hat p_{\mathrm{RF}}(x)=\frac{1}{B}\sum_{b=1}^{B}\hat p_b(y=1\mid x).
$$

Ngọc Lan dùng 200 cây, seed 42, `class_weight="balanced_subsample"` để tính trọng số lớp theo mẫu bootstrap của từng cây, điền trung vị cho biến số và mã hóa one-hot cho bang. Các giá trị `min_samples_leaf` được khảo sát là 2, 5 và 10. AP trên Validation quyết định cấu hình. [RandomForestClassifier](https://scikit-learn.org/1.7/modules/generated/sklearn.ensemble.RandomForestClassifier.html) · [Notebook của Ngọc Lan](../notebooks/02_NGOC_LAN_chuong_2.ipynb)

## Multilayer Perceptron · Tấn Lên

MLP dùng biến số đã điền thiếu và chuẩn hóa, cùng với đặc trưng bang dạng one-hot. Chuẩn hóa sử dụng trung bình $\mu_j$ và độ lệch chuẩn $\sigma_j$ học trên Train. Với biến có phương sai dương, công thức là $x'_j=(x_j-\mu_j)/\sigma_j$.

$$
h^{(0)}=x',
\qquad
h^{(l)}=\operatorname{ReLU}\big(W_lh^{(l-1)}+b_l\big),
\qquad
\hat p_{\mathrm{MLP}}(x)=\sigma(w^\top h^{(L)}+b).
$$

$W_l,b_l$ là tham số lớp ẩn thứ $l$, $\operatorname{ReLU}(z)=\max(0,z)$ và $\sigma(z)=1/(1+e^{-z})$. Với $n$ mẫu Train và tham số trọng số $W$, mục tiêu nhị phân gồm log-loss và phạt L2 với hệ số $\alpha$.

$$
\mathcal L=-\frac{1}{n}\sum_{i=1}^{n}
\left[y_i\log(\hat p_i)+(1-y_i)\log(1-\hat p_i)\right]
+\frac{\alpha}{2n}\lVert W\rVert_F^2.
$$

Nhóm thử $(32)$ với $\alpha=0.001$ và $(64,32)$ với $\alpha$ bằng 0.001 hoặc 0.01. Tối ưu bằng Adam, seed 42, tối đa 180 vòng lặp. Early stopping dùng phần giữ lại **nội bộ Train** của `MLPClassifier` và tiêu chí mặc định của thư viện. Tập **Validation chung** dùng AP để chọn giữa các cấu hình đã fit. [MLPClassifier](https://scikit-learn.org/1.7/modules/generated/sklearn.neural_network.MLPClassifier.html) · [Hướng dẫn MLP](https://scikit-learn.org/1.7/modules/neural_networks_supervised.html) · [Notebook của Tấn Lên](../notebooks/01_TAN_LEN_chuong_1_6.ipynb)

## Dummy Classifier · Trúc Chi

`DummyClassifier(strategy="prior")` trả về cùng một xác suất lớp trễ cho mọi đơn. Mô hình đối chứng chỉ học tỷ lệ trễ trên Train.

$$
\hat p_{\mathrm{Dummy}}(x)=\frac{\sum_{i\in\mathrm{Train}}y_i}{n_{\mathrm{Train}}}.
$$

Một mô hình cho điểm hằng có AP bằng tỷ lệ lớp trễ của tập được đánh giá. Nếu ngưỡng lớn hơn điểm hằng, Dummy phát 0 cảnh báo. Nó vẫn có thể xuất hiện trong Top-K vì phép xếp hạng luôn lấy đủ K đơn, với thứ tự được quyết định theo quy tắc xử lý điểm bằng nhau. [DummyClassifier](https://scikit-learn.org/1.7/modules/generated/sklearn.dummy.DummyClassifier.html)

## Ngưỡng phân loại và ma trận nhầm lẫn

Với ngưỡng $\tau$, hệ thống gắn cờ $\hat y_i(\tau)=\mathbf 1[\hat p_i\ge\tau]$. Trong ma trận dưới đây, hàng là nhãn thật và cột là nhãn dự đoán, theo thứ tự đúng hạn rồi trễ.

$$
\begin{pmatrix}TN&FP\\ FN&TP\end{pmatrix},
\quad
P=\frac{TP}{TP+FP},
\quad
R=\frac{TP}{TP+FN},
\quad
F_1=\frac{2PR}{P+R}.
$$

- **TP** là đơn giao trễ được cảnh báo. **FP** là đơn đúng hạn bị cảnh báo nhầm.
- **FN** là đơn giao trễ bị bỏ sót. **TN** là đơn đúng hạn được phân loại đúng.
- **Precision** cho biết tỷ lệ đúng trong các cảnh báo. **Recall** đo tỷ lệ phát hiện trong tất cả đơn trễ. **F1** là trung bình điều hòa của hai tỷ lệ. Code quy ước trả 0 cho chỉ số có mẫu số bằng 0 trong bảng tổng.

Quét ngưỡng 0,10 đến 0,90 trên Validation, bước 0,05. Mỗi mô hình giữ ngưỡng có F1 cao nhất, ưu tiên ít FP hơn khi bằng nhau và ưu tiên ngưỡng nhỏ hơn nếu vẫn hòa. [Hàm chọn ngưỡng](../src/experiment.py)

## Đường Precision–Recall và Average Precision

Đường PR đặt Recall trên trục ngang và Precision trên trục dọc khi thay đổi ngưỡng theo điểm dự đoán. AP tổng hợp Precision có trọng số theo mức tăng Recall.

$$
\operatorname{AP}=\sum_j (R_j-R_{j-1})P_j.
$$

$P_j,R_j$ là Precision và Recall tại điểm vận hành thứ $j$, được viết theo thứ tự Recall tăng. Công thức trong notebook dùng `average_precision_score` của scikit-learn. Nhóm chọn champion giữa RF và MLP theo AP Validation, sau đó áp dụng ngưỡng riêng đã khóa. Mô hình đối chứng cho biết mức AP ứng với điểm hằng khi lớp giao trễ chiếm tỷ lệ nhỏ. [Định nghĩa AP](https://scikit-learn.org/1.7/modules/generated/sklearn.metrics.average_precision_score.html) · [Đường PR](https://scikit-learn.org/1.7/modules/generated/sklearn.metrics.precision_recall_curve.html)

## Top-K và phân tích lỗi

Sắp xếp đơn theo điểm trễ giảm dần. Gọi $S_K$ là tập K đơn đứng đầu, $N$ là tổng số đơn, $N_+$ là số đơn thực sự giao trễ trong tập đang xét.

$$
TP@K=\sum_{i\in S_K}y_i,\quad
FP@K=K-TP@K,\quad
P@K=\frac{TP@K}{K},\quad
R@K=\frac{TP@K}{N_+},\quad
\operatorname{Lift}@K=\frac{P@K}{N_+/N}.
$$

$K/N$ là tỷ lệ đơn cần rà soát. Chương 4 phân định điểm Validation bằng `order_id`. Chương 5 giữ thứ tự dòng của frozen Test khi điểm bằng nhau bằng sắp xếp ổn định. Cả hai quy tắc đều được xác định từ code. Với phân tích nhóm, $FPR=FP/(FP+TN)$ đo tỷ lệ cảnh báo nhầm trên đơn thực sự đúng hạn và $FNR=FN/(FN+TP)$ đo tỷ lệ bỏ sót trong các đơn thực sự trễ. Đọc tỷ lệ cùng $n$ và số đơn trễ của từng nhóm. [Hàm Precision/Recall@K](../src/experiment.py) · [Notebook Chương 5](../notebooks/05_VINH_CHI_chuong_5.ipynb)
