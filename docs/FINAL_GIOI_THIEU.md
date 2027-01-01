# GIỚI THIỆU ĐỒ ÁN — GR02 (DataCo Smart Supply Chain)

**Phân tích dữ liệu đơn hàng và dự đoán nguy cơ giao hàng trễ trong thương mại điện tử**

> **Lời mở đầu thuyết trình:** “Em xin trình bày đồ án dự đoán nguy cơ giao hàng trễ của Nhóm 02 trên bộ dữ liệu **DataCo Smart Supply Chain** (01/2015–01/2018). Sau khi tiếp thu nhận xét của giảng viên về sự mất cân bằng nghiêm trọng và thiếu tín hiệu trên bộ Olist cũ, nhóm đã chuyển đổi hoàn toàn dữ liệu, thiết kế quy trình chống rò rỉ nghiêm ngặt, mở rộng lên **4 mô hình** (`Dummy`, `Logistic Regression`, `Random Forest`, `MLP`) và báo cáo trọn bộ chỉ số từ cơ sở Toán cho máy học đến ứng dụng Demo Streamlit.”

## 1. WHAT — Nhóm nghiên cứu bài toán gì?
- Phân loại nhị phân ở **cấp đơn hàng** (1 dòng = 1 `order_id`), **62.897 đơn hợp lệ** (sau khi loại 2.855 đơn `CANCELED`/`SUSPECTED_FRAUD`).
- **Mốc dự báo ($t_0$):** thời điểm đặt đơn `order date (DateOrders)`.
- **Đầu ra:** xác suất $\hat{p}_i = P(\text{is\_late}=1 \mid \mathbf{x}_i)$, nhãn cảnh báo theo ngưỡng Validation ($\tau_{\text{F1}}$, $\tau=0{,}50$, $\tau_{\text{MCC}}$) và danh sách ưu tiên **Top-K**.

## 2. WHY — Vì sao chuyển từ Olist sang DataCo?
- Trên Olist cũ: lớp giao trễ chỉ chiếm **4,28%**, chỉ có 5 đặc trưng yếu, **RF AP = 0,0468** (sát Dummy `0,0428`), **MLP AP = 0,0395** (thua Dummy).
- Trên **DataCo mới**: lớp giao trễ chiếm **57,31%** (cân bằng tốt), **17 đặc trưng hợp lệ tại $t_0$**, **Random Forest** đạt **`ROC-AUC = 0,7735`**, **`AP = 0,8561`**, **`Log-Loss = 0,5183`**, **`Brier = 0,1783`**, và **`MCC = 0,5047` / `Accuracy = 72,38%`** tại $\tau_{\text{MCC}} = 0{,}55$ (sát trần lý thuyết Bayes **`ROC-AUC = 0,7747`**, **`Accuracy = 72,38%`**).

## 3. WHERE — Dữ liệu và sản phẩm nằm ở đâu?
- **Nguồn chính thức:** [DataCo Smart Supply Chain — Kaggle](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis) · Mendeley Data DOI `10.17632/8gx2fvg2k6.5`.
- **Mã nguồn & pipeline tái lập:** [`src/pipeline_dataco.py`](../src/pipeline_dataco.py), [`src/experiment.py`](../src/experiment.py), [`src/labels.py`](../src/labels.py).
- **Báo cáo & số liệu:** [`reports/chapters/`](../reports/chapters/), [`reports/tables/`](../reports/tables/), [`reports/figures/`](../reports/figures/).
- **Demo Streamlit tiếng Việt:** [`app/app.py`](../app/app.py) (4 tab: EDA, Đánh giá 4 mô hình, Top-K, Mô phỏng 1 đơn hàng).

## 4. WHEN — Phạm vi thời gian & chia tập
- Dữ liệu gốc: **01/01/2015 – 31/01/2018** (0 null mốc thời gian).
- **Temporal Split 70/15/15 + Label Maturity** (`split_id = 5fecbc70414ee4d77635`):
  - Train: **43.828** đơn (loại 199 chưa trưởng thành), `2015-01-01 → 2017-03-16`.
  - Validation: **9.242** đơn (loại 193 chưa trưởng thành), `2017-03-16 → 2017-09-04`.
  - Frozen Test: **9.435** đơn, `2017-09-05 → 2018-01-31`.

## 5. HOW — Quy trình & AI WORKFLOW minh bạch
1. Kiểm kê raw CSV, kiểm tra 0 xung đột cấp `Order Id`, loại `CANCELED`/`SUSPECTED_FRAUD`, EDA phát hiện quy luật **cutoff 12:00** và kiểm toán leakage.
2. Chia tập Temporal Split khóa SHA256; tiền xử lý `fit` **Train-only**.
3. Huấn luyện & chọn siêu tham số **4 mô hình** (`Dummy`, `Logistic Regression`, `Random Forest`, `MLP`) trên Validation; khóa **Champion = Random Forest**.
4. Đánh giá độc lập trên **Frozen Test** với đầy đủ chỉ số, **Bootstrap 95% CI**, **Calibration/ECE**, **Bayes Limit**, **Ablation Study**, **Top-K** và **phân tích lỗi theo nhóm**.
5. **AI WORKFLOW:** nhóm dùng trợ lý AI hỗ trợ kiểm toán mã, tái cấu trúc pipeline, kiểm thử `pytest` và biên tập báo cáo; **mọi con số** đều lấy trực tiếp từ kết quả chạy thật của `src/pipeline_dataco.py` và được đối soát qua `reports/tables/*.csv`.
