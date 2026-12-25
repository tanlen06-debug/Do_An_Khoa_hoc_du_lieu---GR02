# Đồ án thực tế Khoa học dữ liệu — Nhóm 02 (GR02)

**Tên đề tài:** Phân tích dữ liệu đơn hàng và dự đoán nguy cơ giao hàng trễ trong thương mại điện tử.

**Bộ dữ liệu chính thức:** [DataCo Smart Supply Chain for Big Data Analysis](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis) (Mendeley Data DOI: `10.17632/8gx2fvg2k6.5`, giai đoạn **01/2015–01/2018**).  
**Nhánh làm việc:** `feature/dataco-migration` *(chuyển đổi toàn diện từ bộ dữ liệu Olist cũ sang DataCo).*

---

## Tóm tắt kết quả chính (Frozen Test, `n = 9.435` đơn hợp lệ)

Pipeline đã loại đơn `CANCELED`/`SUSPECTED_FRAUD` (`180.519` dòng → `65.752` đơn duy nhất → **`62.897` đơn hợp lệ**, `57,31%` giao trễ), chia **Temporal Split 70/15/15 có kiểm soát Label Maturity** (`split_id = 5fecbc70414ee4d77635`), sử dụng **17 đặc trưng sạch tại thời điểm đặt đơn (`t0`)** và đánh giá độc lập **4 mô hình**:

| Mô hình | ROC-AUC | AP | Log-Loss | Brier | ECE | Accuracy ($\tau_{\text{MCC}}$) | Bal. Acc ($\tau_{\text{MCC}}$) | MCC ($\tau_{\text{MCC}}$) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **Dummy (Prior)** | 0,5000 | 0,5754 | 0,6817 | 0,2443 | 0,0025 | 0,4246 | 0,5000 | 0,0000 |
| **Logistic Regression** | 0,7485 | 0,8395 | 0,5384 | 0,1885 | **0,0175** | 0,6959 | 0,7181 | 0,4428 |
| **Random Forest** ★ | **0,7735** | **0,8561** | **0,5183** | **0,1783** | 0,0446 | **0,7238** | **0,7477** | **0,5047** |
| **MLP** | 0,7627 | 0,8454 | 0,5362 | 0,1873 | 0,0514 | 0,7137 | 0,7315 | 0,4641 |
| *Bayes Limit (tham chiếu)* | *0,7747* | *0,8247* | *0,4991* | *0,1742* | — | *0,7238* | *0,7481* | *0,5062* |

- **Champion (chọn trên Validation):** **Random Forest** (`n_estimators=250, min_samples_leaf=5, class_weight=None`, `val_AP = 0,8566`).
- **Hiệu quả vận hành (Top-K trên Test):** Top **10%** (944 đơn) đạt **Precision 100,0% (Lift 1,74×)**; Top **20%** (1.887 đơn) đạt **Precision 97,24% (Lift 1,69×)**.
- Xem đầy đủ báo cáo tiếng Việt tại [`reports/README.md`](reports/README.md).

---

## Cài đặt & tái lập toàn bộ đồ án

```powershell
# 1. Cài đặt môi trường
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Đặt 2 tệp CSV DataCo vào data/raw/:
#    - data/raw/DataCoSupplyChainDataset.csv
#    - data/raw/DescriptionDataCoSupplyChain.csv

# 3. Chạy pipeline hoàn chỉnh (Ch3 -> Ch4 -> Ch5 + bảng CSV + 13 biểu đồ PNG)
.venv\Scripts\python.exe src\pipeline_dataco.py

# 4. Chạy bộ kiểm thử tự động
.venv\Scripts\python.exe -m pytest -q

# 5. Mở Dashboard demo Streamlit tiếng Việt
.venv\Scripts\streamlit.exe run app\app.py
```

---

## Cấu trúc chính của dự án

| Thành phần | Nội dung |
|---|---|
| [`src/`](src/) | `contracts.py`, `labels.py`, `experiment.py`, **`pipeline_dataco.py`** (pipeline tái lập trọn gói) |
| [`reports/chapters/`](reports/chapters/) | Báo cáo 6 chương + Phụ lục bằng tiếng Việt (`CH01` → `CH06`, `APPENDIX`) |
| [`reports/tables/`](reports/tables/) | Toàn bộ bảng CSV kiểm chứng (metrics, Bootstrap CI, Calibration, Bayes Limit, Ablation, Top-K, EDA) |
| [`reports/figures/`](reports/figures/) | 13 biểu đồ PNG (150 dpi) nhãn tiếng Việt |
| [`app/`](app/) | Dashboard Streamlit tiếng Việt gồm 4 tab (EDA, Đánh giá 4 mô hình, Top-K, Mô phỏng 1 đơn hàng) |
| [`notebooks/`](notebooks/) | 6 notebook đồng bộ theo cấu trúc nhóm (`01`–`06`), kiểm tra cú pháp tự động qua CI |
| [`docs/`](docs/) | `DATA_CONTRACT.md`, `EXPERIMENT_PROTOCOL.md`, `feature_leakage_audit.md`, `label_policy.md`, `FINAL_GIOI_THIEU.md`, `FINAL_MO_HINH_VA_CHI_SO.md` |
| [`tests/`](tests/) | Kiểm thử hợp đồng dữ liệu, nhãn, giao thức chia tập, metrics, dashboard và tính hợp lệ notebook |

---

## Phân công nhóm (duy trì cấu trúc GR02)
- **Tấn Lên:** Chương 1, Chương 6, Phụ lục, mô hình **MLP**, tích hợp Dashboard & `06_FINAL`.
- **Ngọc Lan:** Chương 2 lý thuyết Toán–ML & huấn luyện **Random Forest**.
- **Lam Linh:** Chương 3 dữ liệu DataCo, gom nhóm `Order Id`, nhãn, EDA & leakage audit.
- **Trúc Chi:** Chương 4 chia tập Temporal Split, **Dummy baseline**, tổng hợp & chọn Champion/ngưỡng trên Validation.
- **Vĩnh Chi:** Chương 5 đánh giá độc lập **4 mô hình** trên Frozen Test, Calibration, Top-K & phân tích lỗi.
- **Nhóm GR02 (bổ sung Toán–ML):** mô hình **Logistic Regression (L2)**, **Bootstrap 95% CI**, **Bayes Limit** và **Ablation Study**.
