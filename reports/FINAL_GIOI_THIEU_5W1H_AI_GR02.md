# GIỚI THIỆU ĐỒ ÁN, 5W1H VÀ WORKFLOW AI – NHÓM GR02

> **Đề tài:** Phân tích dữ liệu đơn hàng và dự đoán nguy cơ giao hàng trễ trong thương mại điện tử.  
> **Nguồn dữ liệu:** Brazilian E-Commerce Public Dataset by Olist (Brazil, 2016–2018).  
> **Mục đích:** Dùng để giới thiệu trước khi mở các cell thực nghiệm của Notebook FINAL. Không dùng nội dung này thay thế kết quả chạy thực tế.

## 1. Giới thiệu và phát biểu bài toán

Thương mại điện tử cần thông tin giao hàng đáng tin cậy để theo dõi rủi ro, bố trí nguồn lực giám sát và cải thiện trải nghiệm khách hàng. Đề tài đặt câu hỏi: **tại thời điểm đơn hàng được phê duyệt thanh toán (\`order_approved_at\`), có thể ước lượng nguy cơ đơn đó được giao sau ngày dự kiến hay không?**

Đơn vị phân tích là **một dòng cho mỗi \`order_id\`**. Nhóm sử dụng 9 bảng CSV Olist, làm sạch/tích hợp thành bảng cấp đơn, xây nhãn nhị phân trên các đơn có kết quả giao hàng hợp lệ:

\[
\mathrm{is\_late}_i =
\begin{cases}
1, & \operatorname{DATE}(actual_i)>\operatorname{DATE}(estimated_i),\\
0, & \operatorname{DATE}(actual_i)\leq \operatorname{DATE}(estimated_i).
\end{cases}
\]

Ngày giao thực tế và ngày giao dự kiến **chỉ dùng tạo nhãn và phân tích hồi cứu**, không đưa trực tiếp vào ma trận đặc trưng dự đoán X. Nhóm chỉ dùng **5 đặc trưng được biết tại thời điểm phê duyệt**: \`purchase_month_number\`, \`purchase_weekday\`, \`purchase_hour\`, \`approval_delay_hours\`, \`customer_state\`.

Ba mô hình: **Dummy Classifier** (đối chứng), **Random Forest** (Ngọc Lan), **MLP** (Tấn Lên). Trúc Chi huấn luyện Dummy, tích hợp hai mô hình đã bàn giao và chọn Champion **chỉ theo AP trên Validation**. Vĩnh Chi đánh giá độc lập bằng frozen Test; Dashboard Streamlit đọc Champion đã lưu và lập danh sách Top-K. **Không thay Champion dựa trên kết quả Test**.

## 2. Nguồn dữ liệu, mã nguồn và tài liệu tham khảo

### 2.1. Dữ liệu và mã nguồn thực nghiệm
1. **Olist** (2018). *Brazilian E-Commerce Public Dataset by Olist* (9 CSV). Kaggle: https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
2. **GR02**. Repository chính: https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02
3. **GR02**. [Data Contract](../docs/DATA_CONTRACT.md), [Experiment Protocol](../docs/EXPERIMENT_PROTOCOL.md), [Report Outline](../docs/REPORT_OUTLINE.md), [Handoff Checklist](../docs/HANDOFF_CHECKLIST.md).
4. **Mã nguồn gốc**: [03 – Lam Linh](../notebooks/03_LAM_LINH_chuong_3.ipynb), [04 – Trúc Chi](../notebooks/04_TRUC_CHI_chuong_4.ipynb), [02 – Ngọc Lan](../notebooks/02_NGOC_LAN_chuong_2.ipynb), [01 – Tấn Lên](../notebooks/01_TAN_LEN_chuong_1_6.ipynb), [05 – Vĩnh Chi](../notebooks/05_VINH_CHI_chuong_5.ipynb), [06 – FINAL gốc](../notebooks/06_FINAL_tong_hop_do_an.ipynb).
5. **Kết quả do code sinh ra**: [model_metrics.csv](../reports/tables/model_metrics.csv), [topk_analysis.csv](../reports/tables/topk_analysis.csv), [PR Curve](../reports/figures/pr_curve_test.png), cùng các artifact \`data/processed/\` và \`models/\` bàn giao nội bộ. Bảng CSV trong repository **phải được đối chiếu lại với phiên bản model/metadata đang chạy**; file \`.joblib\` và CSV processed lớn không nhất thiết có trên GitHub.

### 2.2. Nghiên cứu và tài liệu kỹ thuật
6. Salari, N., Liu, S., & Shen, Z.-J. M. (2022). *Real-Time Delivery Time Forecasting and Promising in Online Retailing: When Will Your Package Arrive?* Manufacturing & Service Operations Management. https://doi.org/10.1287/msom.2022.1081
7. Saini, D., Singh, H., & Agarwal, B. (2026). *Interpretable and leakage-aware prediction of shipment delays in global supply chains: a Random Forest–SHAP workflow with multi-model benchmarking on the DataCo dataset*. Modern Supply Chain Research and Applications. https://doi.org/10.1108/MSCRA-04-2026-0035
8. *A Deep Tabular Learning Framework for E-Commerce Delivery Delay Prediction and Cost-Sensitive Operational Risk Mitigation* (2026). Algorithms, 19(7), 597. https://doi.org/10.3390/a19070597
9. Scikit-learn – User Guide / API: https://scikit-learn.org/stable/ ; các thành phần dùng trong nhóm: \`RandomForestClassifier\`, \`MLPClassifier\`, \`DummyClassifier\`, \`Pipeline\`, \`average_precision_score\`, \`precision_recall_at_k\` của nhóm.
10. Streamlit – Documentation: https://docs.streamlit.io/ . Dashboard của nhóm tại [app/app.py](../app/app.py).

Các công trình 6–8 là **tài liệu tham khảo/bối cảnh nghiên cứu**, không phải nơi phát sinh các chỉ số RF/MLP/Dummy của GR02. Chỉ số của GR02 phải lấy từ **cell thực thi và artifact Olist đã đối chiếu**.

## 3. Trả lời 5W1H theo nội dung đồ án

| Câu hỏi | Trả lời khi thuyết trình |
|---|---|
| **What – Nghiên cứu gì?** | Bài toán phân loại nhị phân dự đoán nguy cơ một đơn hàng thương mại điện tử sẽ giao trễ so với ngày dự kiến; đồng thời phân tích EDA và lập danh sách Top-K cần ưu tiên kiểm tra. |
| **Why – Vì sao?** | Cảnh báo sớm có thể giúp nhân sự vận hành chú ý đến những đơn rủi ro, nhưng nhóm phải đo cả **cảnh báo sai (FP)** và **đơn trễ bỏ sót (FN)**. Kết quả hiện chỉ chứng minh năng lực mô phỏng hồi cứu, không chứng minh giảm giao trễ thực tế. |
| **Where – Dữ liệu ở đâu?** | Bộ dữ liệu công khai Olist/Kaggle, các đơn hàng tại Brazil. Nhóm xử lý và chạy cục bộ trong Python/Jupyter; code quản lý trên GitHub GR02; demo Streamlit chạy offline/local. |
| **When – Dự đoán lúc nào?** | Thời điểm \`order_approved_at\`; bộ dữ liệu lịch sử giai đoạn 2016–2018. Train → Validation → Test được chia **theo thời gian**, có kiểm tra **label maturity** trước cutoff. |
| **How – Làm thế nào?** | 9 CSV → làm sạch/tích hợp cấp đơn → nhãn \`is_late\` → 5 feature an toàn → Temporal Split → huấn luyện RF và MLP trên Train, Dummy ở Ch4 → chọn Champion/ngưỡng theo Validation → Test độc lập → Top-K và Dashboard. |
| **Who – Ai làm gì?** | Lam Linh: dữ liệu, QA, EDA; Trúc Chi: split, Dummy, tích hợp/chọn Champion; Ngọc Lan: Random Forest; Tấn Lên: MLP, Dashboard và FINAL; Vĩnh Chi: Test, phân tích lỗi, Top-K. |

### Các câu hỏi giảng viên dễ đặt thêm

**Tại sao không chia ngẫu nhiên?** Vì dữ liệu đơn hàng diễn tiến theo thời gian; chia theo thời điểm phê duyệt phản ánh tốt hơn việc huấn luyện trên quá khứ và dự đoán giai đoạn sau. Chỉ dùng nhãn thực sự hình thành trước cutoff của Train/Validation.

**Tại sao không dùng Accuracy làm chỉ số chính?** Vì lớp giao trễ ít; dự đoán mọi đơn là đúng hạn có thể có Accuracy cao nhưng không phát hiện đơn trễ. Do đó nhóm ưu tiên **AP**, đồng thời trình bày Precision, Recall, F1, FP/FN và Precision@K.

**Tại sao AP Validation và Test khác nhau?** Vì phân bố theo thời gian khác nhau và mô hình có thể tổng quát hóa kém; không được điều chỉnh ngưỡng hay chọn lại Champion trên chính Test đang báo cáo.

**Top-K có phải giảm giao trễ không?** Không. Top-K mô phỏng ưu tiên giám sát; để chứng minh giảm giao trễ cần có thực nghiệm can thiệp và thông tin chi phí vận hành.

## 4. Workflow sử dụng AI trong đồ án

Quy trình này mô tả **cách sử dụng AI minh bạch để hỗ trợ** quá trình xây dựng, soát lỗi và chuẩn bị báo cáo; AI không là nguồn tạo ra kết quả khoa học.

1. **Nhận yêu cầu & đóng khung bài toán:** con người chọn bộ Olist, thời điểm dự báo, định nghĩa \`is_late\`, phạm vi và trách nhiệm thành viên. AI hỗ trợ lập đề cương, checklist và làm rõ thuật ngữ.
2. **Đọc tài liệu & phân tích dữ liệu:** thành viên chạy Python trên Olist thật; AI hỗ trợ diễn giải schema, giải thích QA, gợi ý biểu đồ và kiểm toán leakage. Quyết định chọn mẫu/đặc trưng do nhóm kiểm duyệt.
3. **Lập trình có kiểm chứng:** AI có thể gợi ý cấu trúc notebook, phân tích stack trace, đề xuất \`assert\`, \`pytest\`, kiểm tra \`split_id\` và file SHA256. Thành viên xem lại, chạy lại và sửa code thực tế.
4. **Huấn luyện và đánh giá:** chỉ code chạy trên dữ liệu và mô hình đã fit mới tạo kết quả. AI hỗ trợ giải thích AP/Precision/Recall/F1/Top-K; **không tự sinh số liệu hay chọn model theo Test**.
5. **Review chéo và tích hợp Git:** thành viên tạo nhánh/PR; người nhận bàn giao kiểm tra artifacts, nguồn gốc model, whitelist, ngưỡng và xác suất dự đoán. AI có thể giúp lập checklist, phát hiện Markdown cũ không trùng output, nhưng không tự nghiệm thu thay nhóm.
6. **Viết báo cáo và thuyết trình:** AI giúp viết nháp, chuẩn hóa công thức, tóm tắt output, chuẩn bị câu hỏi phản biện. **Mỗi nhận xét định lượng phải khớp output notebook chạy hiện hành**.
7. **Công bố sử dụng AI:** ghi rõ AI đã hỗ trợ những khâu nào theo thực tế nhóm sử dụng; ghi trách nhiệm kiểm chứng cuối thuộc về người thực hiện. Không sao chép nguyên kết luận không có căn cứ dữ liệu.

**Ví dụ prompt có kiểm soát:** “Dựa trên bảng metric từ code này, giải thích Precision/Recall/FP/FN; không đưa số liệu ngoài output; phân biệt Validation với Test; nêu ít nhất hai giới hạn và phép kiểm tra để xác minh nhận xét.”

## 5. Thứ tự chạy và khóa chống rò rỉ

1. **03 Lam Linh:** 9 CSV → QA, EDA, nhãn, feature whitelist, \`orders_model_ready.csv\`.
2. **04 Trúc Chi (phần 4.1):** gọi \`get_shared_splits\` để tạo/kiểm tra \`split_manifest.csv\`, \`split_metadata.json\`; Test được khóa.
3. **02 Ngọc Lan:** Fit RF **Train**, đánh giá/chọn cấu hình và ngưỡng **Validation**, xuất RF artifact. **01 Tấn Lên:** Fit MLP **Train**, đánh giá/chọn cấu hình và ngưỡng **Validation**, xuất MLP artifact. Hai nhánh độc lập nhưng trong FINAL được chạy tuần tự để dễ trình bày.
4. **04 Trúc Chi (phần 4.2–4.6):** chỉ fit Dummy; nhận RF/MLP, kiểm tra xác suất và metadata; quyết định Champion trên Validation, xuất frozen Test predictions và \`champion.joblib\`.
5. **05 Vĩnh Chi:** đọc **frozen Test**, gọi lại \`predict_proba\` từ model đã lưu, tính metrics, PR Curve, lỗi theo nhóm và Top-K. Không fit, không tune.
6. **06 FINAL:** rà soát nhất quán \`split_id\`, hash, ngưỡng, AP, model Test và bằng chứng báo cáo; kiểm thử Dashboard; nêu kết luận có giới hạn.

**Quy tắc nghiệm thu:** Các output được hiển thị sau khi **Run All** với đủ 9 CSV và artifacts trong cùng repo. Notebook thuyết trình không lưu output cũ để tránh hiển thị nhầm kết quả ở lần chạy khác. Phần Markdown diễn giải sau cell mô tả cách đọc output; các nhận xét có số liệu được tạo động từ biến vừa tính nếu áp dụng.

## 6. Giới hạn và kết luận mang đi thuyết trình

- Nghiên cứu trên đơn đã giao, có nhãn, tại Brazil giai đoạn 2016–2018; khả năng ngoại suy sang Việt Nam hoặc dữ liệu mới chưa được chứng minh.
- Năm đặc trưng tại thời điểm phê duyệt hạn chế sức dự báo; không dùng dữ liệu sau thời điểm dự báo để đánh đổi lấy metric đẹp.
- Kết quả trên Test có thể không xếp hạng giống Validation. **Champion là kết quả của lựa chọn hợp lệ trên Validation, không phải danh hiệu “tốt nhất trên Test”.**
- Giá trị đạt được: quy trình dữ liệu → mô hình → đánh giá độc lập → ứng dụng minh họa, có nguồn gốc artifact và khả năng truy vết; không tuyên bố đã giảm giao trễ thực tế.

---

**Hướng dẫn:** Mở notebook \`notebooks/06_FINAL_thuyet_trinh_GR02.ipynb\`, chạy từ đầu trong môi trường có đủ dữ liệu Olist và \`requirements.txt\`. Mỗi khối code được ghi nguồn notebook thành viên và có phần “Lời thuyết trình/diễn giải output” ngay sau đó.
