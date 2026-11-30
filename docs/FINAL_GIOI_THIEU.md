# GR02 · Dự báo nguy cơ giao hàng trễ trên Olist

Khi một đơn thương mại điện tử vừa được phê duyệt, bộ phận vận hành cần biết đơn nào đáng theo dõi trước. Nhóm xây dựng một quy trình khoa học dữ liệu để ước lượng nguy cơ giao trễ ở thời điểm đó và lập danh sách ưu tiên khi số đơn có thể rà soát bị giới hạn.

> **Lời mở đầu.** Em xin trình bày đề tài dự báo nguy cơ giao hàng trễ trên bộ dữ liệu Olist. Câu hỏi của nhóm là liệu thông tin có sẵn ngay khi duyệt đơn có giúp tìm được nhiều đơn giao trễ hơn trong một danh sách cần theo dõi hay không. Em sẽ đi từ cách nhóm xây dựng dữ liệu đến lúc chọn mô hình, rồi dùng một tập ở giai đoạn muộn hơn để kiểm tra kết quả.

## What · Nhóm dự báo điều gì?

Bài toán là phân loại nhị phân ở cấp đơn hàng. Với đơn đã giao thành công và có đủ mốc thời gian, nhãn `is_late` bằng 1 nếu **ngày lịch giao thực tế sau ngày giao dự kiến**. Giao trong ngày dự kiến được tính là đúng hạn. Đơn hủy, chưa giao hoặc thiếu mốc bắt buộc có nhãn rỗng. Đầu ra ứng dụng là điểm nguy cơ và danh sách Top-K để rà soát.

## Why · Vì sao bài toán có ích?

Khi nhân sự chỉ kiểm tra được một phần số đơn, thứ tự ưu tiên quyết định số trường hợp có thể phát hiện. Lớp giao trễ chiếm khoảng **6,77%** trong **96.456** đơn đủ nhãn của bộ dữ liệu nhóm xử lý. Nhóm dùng Average Precision để đánh giá xếp hạng và dùng Precision, Recall, số cảnh báo sai cùng Top-K để giải thích khối lượng công việc.

## Where · Dữ liệu và đầu ra nằm ở đâu?

Nguồn dữ liệu là các đơn từ những marketplace ở Brazil trong giai đoạn **2016–2018**, do Olist công bố trên Kaggle. Nhóm kiểm tra chín bảng CSV, tích hợp ở cấp `order_id` và trình bày kết quả trong notebook Final. Dashboard Streamlit có phần phân tích dữ liệu lịch sử và phần chấm điểm, xếp hạng đơn. [Thẻ dữ liệu Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) · [Dashboard của nhóm](../app/README.md)

## How · Nhóm thiết kế thực nghiệm thế nào?

Nhóm làm sạch và kiểm toán dữ liệu, gộp các bảng chi tiết về cấp đơn, tạo nhãn và xác minh năm đặc trưng có sẵn lúc phê duyệt. Nhóm dùng cùng một phân chia thời gian cho Dummy, Random Forest và MLP. Train dùng để fit pipeline, Validation dùng để chọn cấu hình, ngưỡng và champion. Sau khi đóng băng mô hình, Chương 5 nạp lại các pipeline đã fit và đối chiếu xác suất trên Test trước khi báo cáo chỉ số. [Hợp đồng dữ liệu](DATA_CONTRACT.md) · [Giao thức thực nghiệm](EXPERIMENT_PROTOCOL.md)

## When · Khi nào dự báo, khi nào biết kết quả?

Dự báo được tạo tại `order_approved_at`. Nhãn được xác định hồi cứu khi đơn giao thành công và có ngày giao thực tế. Với Train và Validation, nhóm chỉ dùng các nhãn đã hình thành trước cutoff sang tập kế tiếp. Hai mốc bắt đầu Validation và Test lần lượt là **16/04/2018 09:31:24** và **21/06/2018 12:41:03** trong dữ liệu. [Quy tắc gán nhãn](label_policy.md) · [Notebook chia tập](../notebooks/04_TRUC_CHI_chuong_4.ipynb)

## Workflow sử dụng AI trong đồ án

1. **Giao ngữ cảnh và yêu cầu.** Thành viên cung cấp câu hỏi, notebook hoặc tiêu chí cần kiểm chứng. Nhóm xác định mốc dự đoán, đặc trưng được phép dùng, quy tắc chia tập và người chịu trách nhiệm.
2. **Dùng AI để rà soát và biên tập.** Trong giai đoạn tích hợp Final, Codex được dùng để đọc mã, đối chiếu tài liệu công thức, truy vết chênh lệch Random Forest–MLP giữa các máy và soạn lời thuyết trình theo output.
3. **Chạy và kiểm chứng bằng mã.** Python tính lại chỉ số từ các pipeline, nhãn và dự đoán của nhóm. Chẳng hạn, khi AP của Random Forest lệch giữa các máy, nhóm đối chiếu notebook, metadata và file dự đoán Validation, rồi đồng bộ cả bộ file cùng lần chạy.
4. **Review và chốt bản bàn giao.** Thành viên phụ trách kiểm tra lại công thức, số liệu, đường dẫn nguồn và phần diễn giải. Mã và tài liệu được review qua Pull Request. Nhóm chia sẻ dữ liệu xử lý và mô hình qua kênh nội bộ. [Quy trình GitHub của GR02](TEAM_WORKFLOW.md)

## Nguồn dữ liệu, phương pháp và nghiên cứu

| Nguồn | Phần được sử dụng |
|---|---|
| [Olist và cộng tác viên · Brazilian E-Commerce Public Dataset by Olist](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce) | Dữ liệu gốc và bối cảnh các đơn thương mại điện tử ở Brazil. |
| [scikit-learn 1.7 · DummyClassifier](https://scikit-learn.org/1.7/modules/generated/sklearn.dummy.DummyClassifier.html), [RandomForestClassifier](https://scikit-learn.org/1.7/modules/generated/sklearn.ensemble.RandomForestClassifier.html), [MLPClassifier](https://scikit-learn.org/1.7/modules/generated/sklearn.neural_network.MLPClassifier.html) | Hành vi của mô hình đối chứng và hai mô hình học máy. |
| [scikit-learn 1.7 · Average Precision](https://scikit-learn.org/1.7/modules/generated/sklearn.metrics.average_precision_score.html), [Precision–Recall curve](https://scikit-learn.org/1.7/modules/generated/sklearn.metrics.precision_recall_curve.html) | Công thức AP, đường PR và cách diễn giải điểm xếp hạng. |
| [Salari, Liu và Shen (2022) · Real-Time Delivery Time Forecasting and Promising in Online Retailing](https://doi.org/10.1287/msom.2022.1081) | Bối cảnh dự báo và cam kết thời gian giao hàng trong bán lẻ trực tuyến. |
| [Saini, Singh và Agarwal (2026) · Interpretable and leakage-aware prediction of shipment delays](https://www.emerald.com/mscra/article/8/3/419/1394831/Interpretable-and-leakage-aware-prediction-of) | Tham khảo cách kiểm tra thời điểm đặc trưng xuất hiện trong bài toán chậm xuất hàng trên DataCo. |
| [Zhang và cộng sự (2026) · A Deep Tabular Learning Framework for E-Commerce Delivery Delay Prediction and Cost-Sensitive Operational Risk Mitigation](https://www.mdpi.com/1999-4893/19/7/597) | Tham khảo hướng học trên dữ liệu bảng và đánh giá rủi ro theo chi phí vận hành. |
| [Streamlit · Tài liệu chính thức](https://docs.streamlit.io/) | Xây dựng dashboard tương tác bằng Python. |
| [Giao thức GR02](EXPERIMENT_PROTOCOL.md), [Hợp đồng dữ liệu](DATA_CONTRACT.md), [Quy ước tổng hợp](theory/06_final_integration.md) | Định nghĩa bài toán, phân công, thứ tự chạy và điều kiện bàn giao. |

Kết quả định lượng của GR02 đi từ [Notebook xử lý dữ liệu](../notebooks/03_LAM_LINH_chuong_3.ipynb) → [Notebook split chung](../notebooks/04_TRUC_CHI_chuong_4.ipynb) → [Random Forest](../notebooks/02_NGOC_LAN_chuong_2.ipynb) và [MLP](../notebooks/01_TAN_LEN_chuong_1_6.ipynb) → [Tích hợp và đóng băng Test](../notebooks/04_TRUC_CHI_chuong_4.ipynb) → [Kiểm định độc lập](../notebooks/05_VINH_CHI_chuong_5.ipynb) → [Notebook Final](../notebooks/06_FINAL_tong_hop_do_an.ipynb). Các nghiên cứu liên quan cung cấp bối cảnh và phương pháp. Các số AP, Precision, Recall và Top-K của nhóm được tính bằng code từ dữ liệu Olist của đồ án.
