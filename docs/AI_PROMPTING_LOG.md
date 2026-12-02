# AI PROMPTING LOG – ĐỒ ÁN THỰC TẾ KHOA HỌC DỮ LIỆU GR02

**Đề tài:** Phân tích dữ liệu đơn hàng và dự đoán nguy cơ giao hàng trễ trong thương mại điện tử  
**Dataset:** [Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) (9 CSV, Brazil 2016–2018)  
**Phạm vi:** quá trình tìm hiểu dataset, làm sạch, tích hợp, huấn luyện, đánh giá, lập notebook FINAL và Dashboard

> **Thông báo về tính xác thực:** Tài liệu này được biên soạn **dựa trên công việc, code và artifact có thể đối chiếu trong repository**, chứ **không phải bản xuất nguyên văn lịch sử ChatGPT/Codex của từng thành viên**. Những câu hỏi đánh dấu **“prompt minh họa”** là câu gợi ý được tái dựng từ nhiệm vụ thực tế; **không được trình bày rằng thành viên đã gửi đúng những câu đó**. Để trở thành log lịch sử hoàn chỉnh, từng thành viên cần thêm ngày giờ, công cụ, prompt nguyên văn, phản hồi và bằng chứng thực tế của mình.

## 1. Mục đích và nguyên tắc ghi nhật ký

AI hỗ trợ nhóm đọc tài liệu, thiết kế checklist, rà soát code, giải thích thuật toán/chỉ số, tìm lỗi và chuẩn hóa báo cáo. **AI không phải tác giả của dữ liệu Olist, không tạo kết quả chạy và không quyết định thay nhóm**. Số liệu khoa học phải do Python và mô hình thực chạy tạo ra; mọi chênh lệch phải được kiểm tra lại bằng nguồn dữ liệu, code, version artifact và output.

Mỗi bản ghi cần trả lời: **Ai hỏi? Hỏi AI để làm gì? AI gợi ý gì? Nhóm đã dùng/chỉnh/loại phần nào? Kết quả được kiểm chứng bằng file, cell hay test nào?** Không sao chép bí mật, token hoặc dữ liệu cá nhân vào prompt công khai.

### Quy ước mức độ chứng cứ
- **Có thể kiểm tra từ GitHub:** nhiệm vụ và cách triển khai xuất hiện trong code/tài liệu; điều này **không chứng minh thành viên đã dùng AI**.
- **Prompt minh họa:** gợi ý câu hỏi phù hợp với code thực tế, để thành viên xác nhận/điền lại.
- **Prompt lịch sử đã xác minh:** phải có bằng chứng hội thoại nguyên văn, thời gian và xác nhận của người thực hiện. **Hiện tài liệu này chưa có mục nào đạt mức đó**.

## 2. Nguồn dataset và các thành phần nhóm thực hiện

| Bảng Olist | Vai trò trong đề tài | Điểm cần kiểm tra |
|---|---|---|
| `olist_orders_dataset.csv` | order_id, mốc đặt/duyệt/giao, trạng thái | Một đơn một khóa, nhãn và timestamp |
| `olist_customers_dataset.csv` | Liên kết khách, bang khách hàng | customer_id / customer_unique_id |
| `olist_order_items_dataset.csv` | Chi tiết sản phẩm/giá/freight theo đơn | Nhiều item mỗi order_id |
| `olist_order_payments_dataset.csv` | Các khoản thanh toán | Có thể nhiều dòng mỗi đơn |
| `olist_order_reviews_dataset.csv` | Đánh giá hậu nghiệm để mô tả | **Không** dùng review_score làm feature tại t0 |
| `olist_products_dataset.csv` | Thuộc tính và danh mục sản phẩm | Missing, weight và quan hệ product_id |
| `olist_sellers_dataset.csv` | Người bán và khu vực | Một đơn có thể nhiều seller |
| `olist_geolocation_dataset.csv` | Dữ liệu ZIP/khu vực | Nhiều dòng theo ZIP, tránh join nhân bản |
| `product_category_name_translation.csv` | Bản dịch danh mục | Mapping danh mục, kiểm tra thiếu bản dịch |

**Mốc dự đoán:** `order_approved_at`. Nhãn `is_late = 1` khi **DATE(giao thực tế) sau DATE(giao dự kiến)** trên các đơn đã giao đủ nhãn. **X chỉ gồm 5 feature baseline:** `purchase_month_number`, `purchase_weekday`, `purchase_hour`, `approval_delay_hours`, `customer_state`.

**Tham chiếu:** [Notebook 03](../notebooks/03_LAM_LINH_chuong_3.ipynb), [Data Contract](DATA_CONTRACT.md), [Experiment Protocol](EXPERIMENT_PROTOCOL.md).

## 3. Bảng tổng hợp Prompting Log theo thành viên

| ID | Phụ trách | Giai đoạn | Vấn đề cần AI hỗ trợ | Xác thực lịch sử |
|---|---|---|---|---|
| DS-01 | Lam Linh | Dataset – tìm hiểu cấu trúc | Đọc 9 bảng, khóa và đơn vị quan sát | Chưa xác minh prompt |
| DS-02 | Lam Linh | Dataset – QA và làm sạch | Missing, duplicates, timestamp và outlier | Chưa xác minh prompt |
| DS-03 | Lam Linh | Dataset – tích hợp | Gộp 9 bảng về cấp order_id | Chưa xác minh prompt |
| DS-04 | Lam Linh | Dataset – nhãn và leakage | Nhãn is_late và whitelist 5 feature | Chưa xác minh prompt |
| DS-05 | Lam Linh | Dataset – EDA | Nhận xét tỷ lệ trễ theo tháng, bang, giá trị đơn | Chưa xác minh prompt |
| SP-01 | Trúc Chi | Thực nghiệm – chia tập | Temporal Split và Label Maturity | Chưa xác minh prompt |
| RF-01 | Ngọc Lan | Huấn luyện – Random Forest | Pipeline, class imbalance và tìm cấu hình | Chưa xác minh prompt |
| RF-02 | Ngọc Lan | Đánh giá – Random Forest | Threshold, F1/FP/FN và bàn giao model | Chưa xác minh prompt |
| ML-01 | Tấn Lên | Huấn luyện – MLP | Chuẩn hóa, kiến trúc và điều chuẩn | Chưa xác minh prompt |
| ML-02 | Tấn Lên | Đánh giá – MLP | PR Curve, Loss Curve, CM và xác suất | Chưa xác minh prompt |
| CH-01 | Trúc Chi | Tích hợp – Dummy và Champion | Fit Dummy, nhận RF/MLP, khóa quyết định Validation | Chưa xác minh prompt |
| CH-02 | Trúc Chi | Bàn giao – Frozen Test | Xuất dự đoán Test và metadata | Chưa xác minh prompt |
| TS-01 | Vĩnh Chi | Đánh giá – Test | Tái tính metric và so sánh ba mô hình | Chưa xác minh prompt |
| TS-02 | Vĩnh Chi | Đánh giá – phân tích lỗi, Top-K | FP/FN theo nhóm và Precision@K/Recall@K | Chưa xác minh prompt |
| FN-01 | Tấn Lên | FINAL – tổng hợp | Notebook thuyết trình và đối chiếu artifacts | Có mã nguồn; prompt chờ xác minh |
| DB-01 | Tấn Lên | Ứng dụng – Dashboard | Streamlit EDA và cảnh báo Top-K | Chưa xác minh prompt |

## 4. Nhật ký prompt theo từng đầu việc

**Cách sử dụng:** mỗi block dưới đây là **mẫu prompt tái dựng**, kèm yêu cầu kiểm chứng và nguồn code. Thành viên thay thế prompt ví dụ bằng **prompt thật đã gửi** nếu có lịch sử; nếu không có, giữ nhãn “Minh họa” và không khẳng định đã dùng AI.

### DS-01 – Đọc 9 bảng, khóa và đơn vị quan sát (Lam Linh)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Tôi đang dùng bộ Brazilian E-Commerce Public Dataset by Olist gồm 9 CSV. Hãy giải thích grain của từng bảng, khóa chính/khóa ngoại và những quan hệ một–nhiều. Đề xuất thứ tự join để giữ đúng 1 dòng cho mỗi order_id; không viết kết quả thống kê nếu chưa chạy trên dữ liệu.

**Kiểm chứng của người thực hiện:** Đối chiếu tên cột, keys, khóa ngoại và row count từ code; kiểm tra không nhân order_id khi join.

**Minh chứng đầu ra/công việc:** [Notebook 03](../notebooks/03_LAM_LINH_chuong_3.ipynb) · [Data Contract](DATA_CONTRACT.md)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### DS-02 – Missing, duplicates, timestamp và outlier (Lam Linh)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Từ bảng profiling Olist do Python xuất ra, hãy giúp thiết kế bảng kiểm soát missing, duplicate, kiểu dữ liệu, timestamp bất thường và khóa mồ côi. Phân biệt dòng trùng hoàn toàn với bản ghi hợp lệ trong quan hệ một–nhiều. Đề nghị assert cho mỗi kiểm tra.

**Kiểm chứng của người thực hiện:** Đọc bảng QA, cleaning_log, foreign_key_audit; đối chiếu số liệu do notebook sinh, không tự suy ra số đơn từ geolocation/items.

**Minh chứng đầu ra/công việc:** [Notebook 03](../notebooks/03_LAM_LINH_chuong_3.ipynb) · [Cleaning log](../reports/tables/cleaning_log.csv)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### DS-03 – Gộp 9 bảng về cấp order_id (Lam Linh)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Hãy rà soát code pandas gộp order_items, payments, products, sellers và reviews vào bảng orders. Chỉ ra nguy cơ many-to-many join và đề xuất kiểm tra validate=, order_id uniqueness, số dòng trước/sau cùng tổng tiền/chi phí vận chuyển. Không thay đổi nghiệp vụ mà chưa có bằng chứng.

**Kiểm chứng của người thực hiện:** Thực thi reconciliation trên tổng item_count, price, freight, payment; assert 1 dòng/order_id và khớp bảng đối soát.

**Minh chứng đầu ra/công việc:** [Notebook 03](../notebooks/03_LAM_LINH_chuong_3.ipynb) · [Aggregation reconciliation](../reports/tables/aggregation_reconciliation.csv)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### DS-04 – Nhãn is_late và whitelist 5 feature (Lam Linh)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Thời điểm dự đoán là order_approved_at. Hãy kiểm tra định nghĩa is_late=DATE(actual)>DATE(estimated) và lập danh sách feature được biết tại t0. Đánh dấu các cột hậu nghiệm như order_delivered_customer_date, order_status, review_score, các cờ QA dựa vào tương lai. Đề xuất kiểm tra whitelist và nhãn nhị phân.

**Kiểm chứng của người thực hiện:** Không đưa target/hậu nghiệm vào X; chỉ giữ purchase_month_number, purchase_weekday, purchase_hour, approval_delay_hours, customer_state.

**Minh chứng đầu ra/công việc:** [Notebook 03](../notebooks/03_LAM_LINH_chuong_3.ipynb) · [Feature registry](../reports/tables/feature_registry.csv) · [Label policy](label_policy.md)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### DS-05 – Nhận xét tỷ lệ trễ theo tháng, bang, giá trị đơn (Lam Linh)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Dựa duy nhất vào các bảng EDA được tạo bằng Python, hãy viết nhận xét ngắn theo cấu trúc: quan sát → con số kèm mẫu số → giới hạn diễn giải. So sánh tỷ lệ trễ theo tháng, bang và nhóm giá trị đơn; không khẳng định quan hệ nhân quả.

**Kiểm chứng của người thực hiện:** Tỷ lệ và số đơn phải khớp EDA CSV, hình và dataset hiện hành; thận trọng với nhóm mẫu nhỏ.

**Minh chứng đầu ra/công việc:** [Notebook 03](../notebooks/03_LAM_LINH_chuong_3.ipynb) · [EDA theo tháng](../reports/tables/eda_purchase_month.csv)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### SP-01 – Temporal Split và Label Maturity (Trúc Chi)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Hãy kiểm tra hàm chia dữ liệu theo order_approved_at, ba tập Train/Validation/Test và quy tắc label maturity tại cutoff. Tạo checklist chống trùng order_id, hash, split_id và thời điểm nhãn hình thành. Không dùng nhãn Test ở bất kỳ bước chọn mô hình nào.

**Kiểm chứng của người thực hiện:** Kiểm tra split_manifest, split_metadata, SHA256, cutoff và không overlap; khóa phân bố nhãn Test ở giai đoạn chọn.

**Minh chứng đầu ra/công việc:** [Notebook 04](../notebooks/04_TRUC_CHI_chuong_4.ipynb) · [Experiment Protocol](EXPERIMENT_PROTOCOL.md) · [src/experiment.py](../src/experiment.py)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### RF-01 – Pipeline, class imbalance và tìm cấu hình (Ngọc Lan)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Hãy giải thích và rà soát Pipeline RandomForestClassifier dùng 5 feature an toàn, điền thiếu số, one-hot bang, n_estimators=200, class_weight=balanced_subsample. So sánh min_samples_leaf trong [2,5,10] trên Validation bằng AP. Chỉ ra các lỗi có thể làm fit preprocessing trên Validation/Test.

**Kiểm chứng của người thực hiện:** Fit Pipeline chỉ trên Train; so AP trên đúng Validation chung; kiểm tra random_state, thứ tự X và split_id.

**Minh chứng đầu ra/công việc:** [Notebook 02](../notebooks/02_NGOC_LAN_chuong_2.ipynb) · [RF API](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### RF-02 – Threshold, F1/FP/FN và bàn giao model (Ngọc Lan)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Dựa vào y_val và predict_proba RF, giải thích AP, Precision, Recall, F1, TP, FP, FN, TN. Gợi ý cách chọn threshold tối ưu F1 trên Validation theo quy tắc nhóm; viết các phép kiểm tra để re-load joblib và so sánh rf_val_predictions.csv với dự đoán mới.

**Kiểm chứng của người thực hiện:** Threshold từ Validation; nạp lại RF và xác suất khớp; cùng order_id/metadata/seed; không xem AP Test để chỉnh.

**Minh chứng đầu ra/công việc:** [Notebook 02](../notebooks/02_NGOC_LAN_chuong_2.ipynb) · [Metric formulas](FINAL_MO_HINH_VA_CHI_SO.md)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### ML-01 – Chuẩn hóa, kiến trúc và điều chuẩn (Tấn Lên)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Hãy giải thích Pipeline MLPClassifier với StandardScaler, OneHotEncoder, SimpleImputer, ReLU và alpha. Rà soát ba cấu hình (32,), (64,32) với alpha=0.001/0.01. Mọi fit trên Train, chọn kiến trúc bằng AP Validation và giải thích giới hạn của training loss.

**Kiểm chứng của người thực hiện:** Đối chiếu configuration, early stopping dùng Train nội bộ, n_iter_, AP Validation và file model bàn giao.

**Minh chứng đầu ra/công việc:** [Notebook 01](../notebooks/01_TAN_LEN_chuong_1_6.ipynb) · [MLP API](https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPClassifier.html)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### ML-02 – PR Curve, Loss Curve, CM và xác suất (Tấn Lên)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Từ output MLP Validation của code vừa chạy, hãy giải thích đường loss, PR Curve và Confusion Matrix; đưa ra nhận xét khi Precision thấp nhưng Recall tăng. Không tự tạo con số; kiểm tra lại model.joblib, mlp_val_predictions.csv, metadata và split_id trước khi bàn giao.

**Kiểm chứng của người thực hiện:** Lấy AP, ngưỡng, P/R/F1 và số FP/FN từ output thực tế; re-load model và assert xác suất khớp.

**Minh chứng đầu ra/công việc:** [Notebook 01](../notebooks/01_TAN_LEN_chuong_1_6.ipynb) · [MLP notes](FINAL_MO_HINH_VA_CHI_SO.md)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### CH-01 – Fit Dummy, nhận RF/MLP, khóa quyết định Validation (Trúc Chi)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Trong Chương 4, chỉ fit DummyClassifier(strategy='prior'). Hãy thiết kế kiểm tra tiếp nhận RF và MLP đã fit bằng split_id, SHA256, order_id và xác suất Validation; so AP Validation của RF/MLP để chọn champion, giữ threshold của từng model theo Validation. Không fit lại RF/MLP.

**Kiểm chứng của người thực hiện:** Metadata owner đúng; AP từ cùng Validation; champion==argmax(AP_val_RF,AP_val_MLP); artifact lưu đúng model.

**Minh chứng đầu ra/công việc:** [Notebook 04](../notebooks/04_TRUC_CHI_chuong_4.ipynb) · [Experiment Protocol](EXPERIMENT_PROTOCOL.md)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### CH-02 – Xuất dự đoán Test và metadata (Trúc Chi)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Sau khi chốt Champion/threshold trên Validation, hãy kiểm tra quy trình tạo test_predictions.csv gồm order_id, y_true, p_dummy, p_rf, p_mlp, y_pred_champion. Tạo các assert bảo toàn số dòng, thứ tự, nhãn, xác suất [0,1], và ghi đầy đủ experiment_metadata.json để Chương 5 kiểm định độc lập.

**Kiểm chứng của người thực hiện:** Tệp dự đoán cùng split/feature/metadata/model; Test chưa được dùng điều chỉnh tham số.

**Minh chứng đầu ra/công việc:** [Notebook 04](../notebooks/04_TRUC_CHI_chuong_4.ipynb) · [Handoff checklist](HANDOFF_CHECKLIST.md)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### TS-01 – Tái tính metric và so sánh ba mô hình (Vĩnh Chi)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Từ frozen Test và ba fitted joblib, hãy nêu cách xác minh lại predict_proba và tính TP/FP/FN/TN, Precision/Recall/F1/AP trên cùng nhãn Test, dùng threshold đã chốt Validation. Nếu Markdown ghi khác model_metrics.csv hoặc output thì chỉ ra dòng cần sửa; không chọn lại Champion trên Test.

**Kiểm chứng của người thực hiện:** assert xác suất khớp Ch4; mã Test không fit/tune; số TP+FP+FN+TN bằng test_n và bảng metric cùng phiên bản.

**Minh chứng đầu ra/công việc:** [Notebook 05](../notebooks/05_VINH_CHI_chuong_5.ipynb) · [model_metrics.csv](../reports/tables/model_metrics.csv)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### TS-02 – FP/FN theo nhóm và Precision@K/Recall@K (Vĩnh Chi)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Hãy giải thích phân tích lỗi của Champion theo customer_state, nhóm giá trị đơn, trọng lượng và số seller, luôn ghi n và tỷ lệ FPR/FNR. Với Top-50/100/200/500 trên Test, tính TP@K, FP@K, Precision@K, Recall@K và Lift@K từ điểm xác suất đang có; không dùng Test để chọn ngân sách tối ưu.

**Kiểm chứng của người thực hiện:** Đối chiếu error_analysis_segments.csv, topk_analysis.csv và hình PR/CM với notebook chạy lại.

**Minh chứng đầu ra/công việc:** [Notebook 05](../notebooks/05_VINH_CHI_chuong_5.ipynb) · [topk_analysis.csv](../reports/tables/topk_analysis.csv)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### FN-01 – Notebook thuyết trình và đối chiếu artifacts (Tấn Lên)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Hãy ghép đúng thứ tự 03 Data → 04 split → 02 RF + 01 MLP Train/Validation → 04 Dummy/champion/frozen Test → 05 Test → 06 FINAL. Giữ code có nguồn; trước phần mô hình ghi công thức; sau output giải thích bằng số liệu thực thi, không chép metric cố định của lần chạy khác.

**Kiểm chứng của người thực hiện:** Thứ tự cell, cú pháp, metadata, provenance, cùng split_id và model metrics; Run All thật ở máy nhóm.

**Minh chứng đầu ra/công việc:** [Notebook 06 FINAL](../notebooks/06_FINAL_tong_hop_do_an.ipynb) · [Docs giới thiệu](FINAL_GIOI_THIEU.md)  
**Tình trạng prompt:** Có công việc tích hợp trên GitHub; prompt nguyên văn chưa được xác minh.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

### DB-01 – Streamlit EDA và cảnh báo Top-K (Tấn Lên)

**Prompt minh họa (không phải nguyên văn đã xác minh):**

> Hãy review dashboard Streamlit: trang EDA đọc model-ready có nhãn, trang dự đoán chỉ dùng champion.joblib/experiment_metadata và 5 feature hợp lệ; xếp Top-K theo xác suất, cho xuất CSV, kiểm tra split/hash và không hiển thị nhãn Test để tune ngưỡng.

**Kiểm chứng của người thực hiện:** Kiểm thử chạy app, EDA KPI, không có feature hậu nghiệm trong X, Top-K giảm dần, CSV hợp lệ và metadata khớp.

**Minh chứng đầu ra/công việc:** [app/app.py](../app/app.py) · [app/README.md](../app/README.md)  
**Tình trạng prompt:** Mẫu đề xuất – chưa có bản chụp prompt.  
**Cần bổ sung từ thành viên:** ngày giờ, công cụ AI, prompt/ngữ cảnh nguyên văn, phản hồi AI, phần code đã áp dụng, chỉnh sửa thủ công và kết quả kiểm thử.

## 5. Workflow AI có kiểm soát trong toàn bộ đồ án

```text
Thành viên xác định vấn đề / đưa đoạn code, schema hoặc output thật
        ↓
Hỏi AI để gợi ý cách tiếp cận, công thức, assert và hướng giải thích
        ↓
Thành viên kiểm tra gợi ý, tự sửa code, chạy trên dataset Olist thật
        ↓
Đối chiếu dữ liệu, order_id, split_id, SHA256, feature whitelist
        ↓
Train trên Train → chọn mô hình/threshold trên Validation
        ↓
Vĩnh Chi kiểm định độc lập trên frozen Test → so với CSV/biểu đồ
        ↓
AI hỗ trợ biên tập Markdown/giải thích → thành viên duyệt thủ công
        ↓
Commit → Pull Request → CI/Run All → nghiệm thu
```

### Ranh giới bắt buộc khi nhờ AI hỗ trợ
1. **Không tạo số liệu hoặc ảnh output giả.** Mọi bảng metric ghi trong báo cáo phải khớp notebook chạy thực tế và artifact cùng phiên bản.
2. **Không leakage.** Ngày giao thực tế, review và nhãn `is_late` không được vào X tại `order_approved_at`.
3. **Không dùng Test để ra quyết định.** Champion và threshold phải chốt bằng Validation; Test chỉ để đánh giá và thảo luận tổng quát hóa.
4. **Không thay quyền tác giả.** Người phụ trách tự kiểm tra code, giải thích được thuật toán, công thức và số liệu.
5. **Không đưa dữ liệu nhạy cảm lên công cụ AI.** Ẩn token, thông tin đăng nhập, nội dung cá nhân và thông tin không được phép chia sẻ.
6. **Chú ý bản quyền/tài liệu nguồn.** Trích dẫn Kaggle, scikit-learn, Streamlit và tài liệu khoa học thực sự đã đọc; không tự tạo DOI.

## 6. Mẫu nhập nhật ký AI **thực tế** cho từng thành viên

Sao chép khối này cho **mỗi lần AI thực sự hỗ trợ**, kèm ảnh chụp/hội thoại đã được phép công bố:

```markdown
### LOG-THỰC-TẾ-XX – [Tên nhiệm vụ]
- Thành viên: [...]
- Ngày giờ sử dụng AI: [YYYY-MM-DD HH:mm, múi giờ]
- Công cụ / phiên bản (nếu biết): [ChatGPT / Codex / ...]
- Mục tiêu: [...]
- Prompt nguyên văn đã dùng: [...]
- Đầu vào chia sẻ (không có bí mật): [...]
- Phản hồi AI / đề xuất chính: [...]
- Nhóm đã sử dụng/chỉnh sửa/loại bỏ điểm gì: [...]
- Đầu ra code hoặc dữ liệu: [đường dẫn tệp và cell]
- Bằng chứng kiểm thử: [output, assert, pytest, PR/commit]
- Kết quả kiểm tra: [PASS / FAIL / chưa chạy]
- Xác nhận của thành viên: [...]
```

**Ví dụ điền minh chứng kiểm chứng (không xác nhận prompt AI):** `notebooks/03_LAM_LINH_chuong_3.ipynb` → bảng `label_audit.csv` / `feature_registry.csv`; hoặc `notebooks/05_VINH_CHI_chuong_5.ipynb` → `model_metrics.csv` / `topk_analysis.csv`. Đây chỉ là cách **liên kết sản phẩm với một log được xác minh về sau**, không chứng minh đã có tương tác với AI.

## 7. Lời trình bày với giảng viên

> “Trong đồ án, nhóm sử dụng AI như công cụ hỗ trợ tìm hiểu bộ dữ liệu Olist, rà soát logic làm sạch, kiểm soát rò rỉ, giải thích Random Forest/MLP/Dummy, viết kiểm thử và chuẩn bị báo cáo. Chúng em phân biệt rõ gợi ý do AI đưa ra với kết quả thực nghiệm. Các quyết định như chọn đặc trưng, chia tập, huấn luyện và đánh giá đều được kiểm chứng bằng Python, notebook và kết quả lưu trong GitHub. Phần prompt minh họa trong tài liệu là khung để truy vết; chỉ những hội thoại được thành viên cung cấp và xác nhận mới được gọi là lịch sử prompt thực tế.”

## 8. Tài liệu đối chiếu

- [Repo nhóm GR02](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02) và [Quy trình làm việc GitHub](TEAM_WORKFLOW.md).
- [Dataset công khai – Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).
- [Data Contract](DATA_CONTRACT.md) · [Label Policy](label_policy.md) · [Experiment Protocol](EXPERIMENT_PROTOCOL.md).
- [Chương 3 – Dataset](../notebooks/03_LAM_LINH_chuong_3.ipynb) · [Chương 4 – Split và Champion](../notebooks/04_TRUC_CHI_chuong_4.ipynb).
- [Random Forest – Ngọc Lan](../notebooks/02_NGOC_LAN_chuong_2.ipynb) · [MLP – Tấn Lên](../notebooks/01_TAN_LEN_chuong_1_6.ipynb) · [Đánh giá Test – Vĩnh Chi](../notebooks/05_VINH_CHI_chuong_5.ipynb).
- [Notebook FINAL](../notebooks/06_FINAL_tong_hop_do_an.ipynb) · [Dashboard](../app/app.py).

---

**Trạng thái tài liệu:** Bản Markdown dành cho rà soát và bổ sung log lịch sử; **không được dùng các prompt minh họa như bằng chứng rằng một thành viên đã thực sự sử dụng AI**.
