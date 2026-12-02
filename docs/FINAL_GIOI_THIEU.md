# GIỚI THIỆU ĐỒ ÁN – GR02
**Phân tích dữ liệu đơn hàng và dự đoán nguy cơ giao hàng trễ trong thương mại điện tử**

> **Lời mở đầu thuyết trình:** “Em xin trình bày đồ án dự đoán nguy cơ giao hàng trễ trên bộ dữ liệu Olist. Nhóm không chỉ xây dựng mô hình, mà còn chú trọng câu hỏi: *mình dự đoán ở thời điểm nào, dựa vào những dữ liệu nào, chọn mô hình bằng tập nào và kiểm định ra sao để tránh rò rỉ thông tin?* Em sẽ trình bày theo đúng thứ tự các thành viên thực hiện, từ làm sạch dữ liệu đến đánh giá độc lập và Dashboard.”

**Workflow của đề tài:**
```text
Olist (9 CSV) → QA, làm sạch, EDA, nhãn, 5 đặc trưng hợp lệ
              → Temporal Split + Label Maturity
              → RF (Ngọc Lan) + MLP (Tấn Lên) trên Train / Validation
              → Dummy + tích hợp/chọn Champion trên Validation (Trúc Chi)
              → Frozen Test → đánh giá độc lập và Top-K (Vĩnh Chi)
              → FINAL kiểm chứng → Dashboard Streamlit
```

## 1. WHAT — Nhóm nghiên cứu bài toán gì?
- **Loại bài toán:** phân loại nhị phân ở **cấp đơn hàng**, một bản ghi cho một `order_id`.
- **Dự báo tại thời điểm:** `order_approved_at` (đơn được phê duyệt).
- **Đầu ra:** xác suất `P(is_late=1 | X)`, nhãn cảnh báo theo ngưỡng Validation và danh sách ưu tiên **Top-K**.
- **Nhãn thật:** chỉ xác định hồi cứu sau khi có kết quả giao thành công, đủ ngày giao thực tế và dự kiến.

$$
\operatorname{is\_late}_i =
\begin{cases}
1,&\operatorname{DATE}(\mathrm{actual}_i)>\operatorname{DATE}(\mathrm{estimated}_i),\\
0,&\operatorname{DATE}(\mathrm{actual}_i)\le \operatorname{DATE}(\mathrm{estimated}_i).
\end{cases}
$$

**Trình bày với giảng viên:** “Dự đoán giao trễ ở đây không có nghĩa dự đoán chính xác ngày giao. Nhóm dự đoán *nguy cơ trễ so với ngày dự kiến* và dùng xác suất để ưu tiên theo dõi đơn.”

## 2. WHY — Vì sao chọn bài toán này?
Nếu số nhân viên theo dõi hữu hạn, việc kiểm tra đều mọi đơn không hiệu quả. Một danh sách có xếp hạng nguy cơ có thể hỗ trợ phân bổ nguồn lực. Tuy nhiên **cảnh báo sai (FP)** làm tăng khối lượng kiểm tra, còn **bỏ sót (FN)** khiến đơn trễ không được chú ý. Vì lớp giao trễ hiếm, nhóm ưu tiên **Average Precision (AP)**, bổ sung Precision, Recall, F1, Confusion Matrix và Precision@K/Recall@K. Không kết luận hiệu quả triển khai vận hành chỉ từ một lần đánh giá trên dữ liệu lịch sử.

**Trình bày:** “Nếu một mô hình dự đoán tất cả đơn là đúng hạn thì Accuracy có thể vẫn cao, nhưng không giải quyết mục tiêu phát hiện đơn trễ. Vì thế chúng em lấy AP và Recall/Precision làm trọng tâm.”

## 3. WHERE — Dữ liệu ở đâu? Kết quả nằm ở đâu?
- **Nguồn:** [Brazilian E-Commerce Public Dataset by Olist – Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce), dữ liệu giao dịch thương mại điện tử tại **Brazil**.
- **9 bảng nguồn:** orders, customers, order_items, products, sellers, order_payments, order_reviews, geolocation, product_category_name_translation.
- **Dữ liệu nhóm xử lý:** `data/raw` → `data/processed/orders_model_ready.csv`, `feature_whitelist.json`, `split_manifest.csv`, `split_metadata.json`.
- **Mô hình bàn giao:** `models/ngoc_lan_random_forest.joblib`, `models/tan_len_mlp.joblib`, `models/dummy_truc_chi.joblib`, `models/champion.joblib`.
- **Đánh giá và báo cáo:** `reports/tables/model_metrics.csv`, `reports/tables/topk_analysis.csv`, `reports/figures/`, `app/app.py`, `notebooks/06_FINAL_tong_hop_do_an.ipynb`.

**Lưu ý về dữ liệu:** mã nguồn và CSV kết quả nhỏ có thể có trên GitHub, còn **CSV Olist đầy đủ, CSV processed và model .joblib** cần có trên máy nhóm/bản bàn giao nội bộ. Tệp trỏ LFS không đồng nghĩa dữ liệu thật đã được tải.

## 4. WHEN — Dự đoán khi nào? Dữ liệu thuộc thời kỳ nào?
- **Giai đoạn dữ liệu:** Brazil, khoảng **2016–2018** (dữ liệu Olist).
- **Thời điểm dự đoán (`t0`):** ngay sau `order_approved_at`, chưa được sử dụng thông tin ngày giao thực tế hoặc đánh giá hậu giao.
- **Temporal Split:** sắp theo `order_approved_at`; Train/Validation/Test theo trật tự thời gian.
- **Label Maturity:** nhãn trong Train phải hình thành trước thời điểm bắt đầu Validation; nhãn trong Validation phải hình thành trước thời điểm bắt đầu Test.
- **Test:** chỉ mở để đánh giá sau khi đã chọn cấu hình, Champion và ngưỡng trên Validation.

**Trình bày:** “Chúng em mô phỏng tình huống huấn luyện từ quá khứ để dự đoán những đơn về sau. Nhãn ‘giao trễ’ chỉ biết khi đơn kết thúc, nên việc kiểm tra nhãn trưởng thành rất quan trọng.”

## 5. HOW — Nhóm giải quyết thế nào?
1. **Chương 3 – Lam Linh:** kiểm kê 9 CSV, kiểm tra khóa, thiếu/trùng/outlier, làm sạch, gộp dữ liệu đúng cấp đơn, tạo nhãn, EDA, tạo **5 feature an toàn**: `purchase_month_number`, `purchase_weekday`, `purchase_hour`, `approval_delay_hours`, `customer_state`.
2. **Chương 4.1 – Trúc Chi:** tạo/đối chiếu shared split, `split_id`, SHA256, cutoff, kiểm soát label maturity; Test bị khóa.
3. **Random Forest – Ngọc Lan:** huấn luyện RF trên Train, so sánh `min_samples_leaf`, chọn ngưỡng/đánh giá Validation, lưu model và dự đoán Validation.
4. **MLP – Tấn Lên:** huấn luyện MLP với chuẩn hóa số + one-hot bang trên Train, so sánh kiến trúc/alpha, chọn ngưỡng/đánh giá Validation, lưu model và dự đoán Validation.
5. **Chương 4.2–4.6 – Trúc Chi:** **chỉ fit Dummy**, nạp lại RF/MLP để đối chiếu, chọn Champion **theo AP Validation**, đóng băng ngưỡng và xuất `test_predictions.csv`/metadata.
6. **Chương 5 – Vĩnh Chi:** nạp lại ba model, xác minh xác suất trên frozen Test; tính AP/Precision/Recall/F1, Confusion Matrix, PR Curve, lỗi theo nhóm, Top-K; **không fit hoặc tune trên Test**.
7. **Notebook FINAL & Dashboard – Tấn Lên:** tổng hợp minh chứng, đối chiếu CSV với các output đang chạy, trực quan EDA và ranking nguy cơ Top-K.

**Trình bày:** “Hai mô hình chính là RF và MLP; Dummy là mốc so sánh. Mô hình Champion là mô hình có AP Validation cao hơn theo quy tắc đã chốt *trước khi mở Test*. Nếu Test cho kết quả ngược lại, đó là một nhận xét về tổng quát hóa, không được lấy Test để đổi Champion.”

## 6. Nguồn tài liệu đã sử dụng
| Nguồn | Vai trò / nơi áp dụng |
|---|---|
| [Olist – Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) | 9 CSV nguồn, bối cảnh và phạm vi Brazil 2016–2018. |
| [GR02 – Repository](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02) | Notebook 01–06, mã nguồn, mã kiểm thử, bảng kết quả, báo cáo và quy trình nhóm. |
| [Data Contract](DATA_CONTRACT.md) · [Experiment Protocol](EXPERIMENT_PROTOCOL.md) · [Label Policy](label_policy.md) | Nhãn, thời điểm dự đoán, whitelist, chia tập, quy tắc bàn giao và ngăn leakage. |
| [RandomForestClassifier – scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.RandomForestClassifier.html) | Cấu trúc ensemble cây, tham số và weighted classes. |
| [MLPClassifier – scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.neural_network.MLPClassifier.html) | Mạng neuron nhiều lớp, scaler, early stopping, regularization. |
| [DummyClassifier – scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyClassifier.html) | Baseline theo prior của Train. |
| [Average Precision – scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html) · [PR curve](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.precision_recall_curve.html) | Công thức metric và đường Precision–Recall. |
| [Salari, Liu & Shen (2022)](https://doi.org/10.1287/msom.2022.1081) | Bối cảnh dự báo thời gian giao trong bán lẻ trực tuyến; **không** dùng làm dữ liệu tính metric GR02. |
| [Streamlit – tài liệu](https://docs.streamlit.io/) | Xây dựng giao diện EDA và Top-K. |
| [Bảng công thức nhóm](FINAL_MO_HINH_VA_CHI_SO.md) · [Nguồn tham khảo nhóm](REFERENCES.md) | Cách diễn giải RF, MLP, Dummy, AP, F1 và Top-K. |

**Nguồn số liệu thực nghiệm:** các giá trị AP, F1, FP, FN, TP, Top-K... của GR02 chỉ lấy từ **output đang chạy** và bảng CSV **cùng phiên bản mô hình**. Các nghiên cứu bên ngoài dùng để tham khảo phương pháp, không dùng thay thế kết quả nhóm.

## 7. Workflow làm việc với AI trong đồ án

**Nhật ký AI chi tiết:** [AI Prompting Log – Dataset, code RF/MLP/Dummy, Test, FINAL và Dashboard](AI_PROMPTING_LOG.md). *Lưu ý: các prompt mẫu cần thành viên xác minh bằng hội thoại thật trước khi gọi là lịch sử sử dụng AI.*
```text
Thành viên đặt câu hỏi / yêu cầu / dữ liệu / notebook
    ↓
AI hỗ trợ đọc cấu trúc, đề xuất cách trình bày và kiểm tra logic
    ↓
Thành viên viết/chỉnh code và chạy Python/Jupyter trên dữ liệu Olist thật
    ↓
AI hỗ trợ giải thích output, cảnh báo rò rỉ, đề xuất assert/pytest
    ↓
Thành viên đối chiếu split_id, SHA256, mô hình, nguồn và báo cáo
    ↓
Commit → Pull Request → review → chạy lại → nghiệm thu
```

- **Công cụ AI:** ChatGPT/Codex hỗ trợ hướng dẫn, đọc và giải thích notebook, biên tập Markdown, xây dựng checklist, đối chiếu code/output, xử lý lỗi khi tích hợp. Nguồn thông tin và quyết định khoa học vẫn cần kiểm chứng.
- **Bước có người chịu trách nhiệm:** Lam Linh phụ trách dữ liệu; Ngọc Lan RF; Tấn Lên MLP; Trúc Chi split/Dummy/champion; Vĩnh Chi Test; nhóm trưởng tổng hợp FINAL.
- **Quy tắc kiểm chứng:** không tự sáng tạo số liệu; không sử dụng AI để “đoán” output; không thay mô hình hoặc ngưỡng từ Test; luôn chạy lại, xem output, đối chiếu artifact và nguồn trước khi phát biểu.
- **Ví dụ prompt kiểm soát:** “Đọc output này, giải thích Precision/Recall, chỉ sử dụng số có trong output. Nêu FN/FP ảnh hưởng vận hành thế nào; không dùng kết quả Test để đề xuất thay Champion.”
- **Minh bạch:** ghi đúng các công đoạn AI thực sự đã hỗ trợ; **nhóm chịu trách nhiệm cuối cùng** về dữ liệu, mã nguồn, mô hình và kết luận.

## 8. Giới hạn và lời chuyển sang code
Dữ liệu hồi cứu về Brazil, chỉ các đơn delivered có đủ nhãn; 5 đặc trưng tại lúc duyệt chưa chứa đầy đủ thông tin vận chuyển; phân bố giao trễ có thể thay đổi theo thời gian. Top-K và Dashboard hiện là **mô phỏng hỗ trợ quyết định**, chưa chứng minh làm giảm trễ trong vận hành thực tế.

> **Lời chuyển:** “Sau phần giới thiệu, em sẽ đi vào code theo dòng dữ liệu thực tế: Lam Linh tạo bộ dữ liệu có nhãn và whitelist; Trúc Chi chốt split chung; Ngọc Lan và Tấn Lên huấn luyện độc lập; Trúc Chi chọn Champion từ Validation; Vĩnh Chi kiểm định trên Test; cuối cùng em dùng notebook FINAL để kiểm tra sự nhất quán toàn hệ thống.”
