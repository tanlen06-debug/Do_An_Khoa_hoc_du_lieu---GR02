CH02 THEORY
Owner: Ngọc Lan. Status: Chapter 2 is being finalized; Random Forest has been trained and evaluated on the Validation set and is awaiting acceptance review.
2.1 Foundations of E-Commerce Logistics
2.1.1. Definition and Characteristics of E-Commerce Logistics
Logistics is the process of organizing, managing, and coordinating activities related to the movement and storage of goods and information from suppliers to consumers.

In e-commerce, logistics includes not only transportation but also order receipt, warehouse management, packaging, delivery, and returns processing. According to Savills Vietnam, e-logistics connects online sales activities with the process of delivering goods to customers.

Compared with traditional logistics, e-commerce logistics often handles numerous small orders, distributes them to different delivery locations, and must meet customers' delivery-time expectations.

For this project, e-commerce logistics provides the direct context for predicting late-delivery risk. Analyzing order data helps the group investigate factors potentially associated with delivery progress and develop an early-warning model.
2.1.2. Order Processing and Delivery Workflow
E-commerce order fulfillment involves several activities, including receiving orders, confirming payment, preparing products, packaging, handing orders over to carriers, and delivering them to customers.

In the Brazilian E-Commerce Public Dataset by Olist, the order lifecycle can be described using the following timestamps:
1. order_purchase_timestamp: The time when the customer places the order.
2. order_approved_at: The time when the order is approved.
3. order_delivered_carrier_date: The time when the order is handed over to the carrier.
4. order_delivered_customer_date: The time when the customer actually receives the order.
The dataset also includes order_estimated_delivery_date, which represents the estimated delivery date.

These timestamps help the group examine the delivery process and determine whether an order was delivered on time.

However, not all information can be used as model input. The project selects order_approved_at as the prediction time; therefore, information that becomes available only after approval must not be included among the predictive features.
2.1.3. Delivery Time and Service-Level Performance
Delivery time represents the period between a customer's purchase and receipt of the product. In logistics, monitoring processing and delivery times is important for service quality.

According to IBM, a Service Level Agreement (SLA) is an agreement that defines service standards, required performance levels, and the responsibilities of the parties involved.

Within the Olist study, the group uses estimated and actual delivery dates to determine whether an order was delivered late. This is a measurement convention adopted for the project; it does not imply that the dataset provides a complete SLA contract.

For successfully delivered orders with sufficient information for labeling, the target variable is_late is defined as follows:
- is_late = 1: The actual delivery date is later than the estimated delivery date.
- is_late = 0: The actual delivery date is earlier than or equal to the estimated delivery date.
The two timestamps are compared using their calendar-date components (DATE), rather than directly comparing hours and minutes.

Orders that have not been successfully delivered or lack required information must not automatically be assigned a label of 0.
2.1.4. Factors Associated with Late-Delivery Risk
Late-delivery risk may be associated with factors such as the delivery region, order placement time, product characteristics, item quantity, and the processing capacity of the delivery system.

In the Olist dataset, some of these factors can be investigated through order, customer, seller, product, and timestamp data.

However, an association between a factor and late deliveries in historical data is insufficient to conclude that the factor directly causes delays.

Furthermore, information available only after approval, or whose availability time has not been verified, must not be used as a training feature without authorization.

Under the group's experimental protocol, Random Forest uses five agreed input features:
- purchase_month_number
- purchase_weekday
- purchase_hour
- approval_delay_hours
- customer_state
These five features are used to predict late-delivery risk at the time an order is approved.
2.1.5. The Role of Data Analysis in Late-Delivery Risk Prediction
Data generated during purchasing and delivery processes can help businesses monitor operations, identify trends, and investigate factors associated with delivery quality.

In this project, the group uses historical Olist data to formulate a binary classification problem for predicting late-delivery risk.

Random Forest and MLP are used to learn relationships between input features and the is_late label, while Dummy Classifier serves as a reference model.

Predictions can be investigated as a basis for creating a list of orders requiring priority monitoring. However, their practical applicability must be assessed using actual experimental results, particularly the number of false alerts and the proportion of late orders detected.

The Olist data mainly reflects operations in Brazil between 2016 and 2018. Therefore, the findings do not automatically represent current e-commerce platforms or the Vietnamese market.

Main references for Section 2.1:
- Savills Vietnam – E-Commerce Logistics
- IBM – Service Level Agreement
- Brazilian E-Commerce Public Dataset by Olist
- [DATA_CONTRACT.md – The Group's Data and Labeling Conventions](../../docs/DATA_CONTRACT.md)
2.2 Data Mining and EDA
2.2.1. Overview of Data Mining and EDA
Data Mining is the process of using statistical methods and algorithms to discover characteristics, patterns, or useful information from data. In this project, data mining helps the group examine information related to orders, delivery operations, and late-delivery risk.

Exploratory Data Analysis (EDA) is used to investigate the structure, distributions, quality, and anomalies of the data before building predictive models.

For the Olist dataset, EDA and data quality checks help identify missing values, duplicate records, differences in data types, and fields requiring further processing.

However, descriptive findings reflect only the characteristics observed in historical data and do not provide sufficient evidence to establish cause-and-effect relationships.
2.2.2. Raw Data Quality Assessment Method – T05
In Task T05, Ngọc Lan works with Lam Linh to assess the quality of the nine CSV files in the Brazilian E-Commerce Public Dataset by Olist.

The assessment is performed using Pandas methods, including read_csv(), isna(), duplicated(), dtypes, nunique(), describe(), and value_counts().

The group summarizes row counts, column counts, missing values, duplicate records, data types, and selected anomalous values for each table. The results are compiled into QA tables to inform the subsequent data cleaning and integration stages.

Table 2.1. Summary of Data Profiling Results for the Nine Olist Tables
Data table	Rows	Columns	Missing cells	Fully duplicate rows
orders	99,441	8	4,908	0
customers	99,441	5	0	0
items	112,650	7	0	0
payments	103,886	5	0	0
reviews	99,224	7	145,903	0
products	32,951	9	2,448	0
sellers	3,095	4	0	0
geolocation	1,000,163	5	0	261,831
translation	71	2	0	0


Source: Actual execution results from Task T05, Notebook 02 – Ngọc Lan, using Olist data.

The table shows substantial differences in the sizes of the raw data tables. The geolocation table contains the largest number of records, while the translation table contains only 71 rows.

A total of 52 columns were examined. Missing values are concentrated mainly in the orders, reviews, and products tables. The geolocation table contains a large number of fully duplicate rows, which require consideration during data processing.
2.2.3. Analysis of Missing Values and Duplicate Rows
a. Missing values in the orders table

The orders table contains 4,908 missing cells, including:
- order_delivered_customer_date: 2,965 missing values.
- order_delivered_carrier_date: 1,783 missing values.
- order_approved_at: 160 missing values.
These fields correspond to timestamps in the order processing and delivery workflow. Sample eligibility and information completeness must therefore be checked before assigning late-delivery labels.

Not every missing value can be assumed to be an error, as some orders may not have completed the delivery process when the data was recorded.

b. Missing values in the reviews table

The reviews table contains 145,903 missing cells. In particular, review_comment_title has 87,656 missing values, and review_comment_message has 58,247 missing values.

These are optional comment fields. Consequently, entire records should not automatically be removed simply because customers did not enter a review title or message.

Furthermore, review information recorded after the transaction is unsuitable as model input for predictions made immediately upon order approval.

c. Missing values in the products table

The products table contains 2,448 missing cells related to product categories, name length, description length, the number of photos, and certain dimensions and weight measurements.

The treatment of these missing values should reflect the meaning of each attribute. Values should not be imputed, nor records removed, without first assessing the impact on the analysis.

d. Duplicate records in the geolocation table

The geolocation table contains 261,831 fully duplicate rows.

In addition to exact duplicates, the geolocation table may contain multiple records for the same ZIP code prefix. Its structure must therefore be examined, and appropriate aggregation performed before joining it to other tables.

Directly joining tables with one-to-many relationships without monitoring row counts can distort order-level statistics.

In Task T05, Ngọc Lan only records and reports data quality issues. Cleaning, integration, and the handling of anomalies are part of Lam Linh's Chapter 3 workflow.
2.2.4. Key Validation and Anomalous Value Checks
In addition to summarizing missing values and duplicate records, Task T05 applies eight data quality rules.

Table 2.2. Results of Key Validation and Anomalous Value Checks
Table	Check	Violating rows
orders	Missing order_id	0
orders	Duplicate order_id	0
items	Negative product prices	0
items	Negative freight charges	0
items	Duplicate composite key: order_id, order_item_id	0
reviews	Review scores outside the range 1–5	0
payments	Negative payment values	0
payments	Duplicate composite key: order_id, payment_sequential	0


Source: ngoc_lan_t05_checks.csv, containing Ngọc Lan's actual validation results.

None of the eight checks detected violating rows. This confirms several basic validity conditions for keys and numerical values.

However, these results do not mean that the entire dataset is clean. Other issues, including missing values, duplicate geolocation records, and the consistency of timestamps, still require assessment during data processing.
2.2.5. Descriptive Statistics and the Role of EDA
In addition to data quality checks, the group calculates descriptive statistics for product prices, freight charges, payment values, and order status.

The T05 results show a median product price of BRL 74.99, a median freight charge of BRL 16.26, and a median payment value of BRL 100.

These values describe the distributions of their respective fields. However, product prices and freight charges are summarized at the order-item level, rather than as total values per order.

The raw orders table contains 96,478 records with the status delivered. This is not the final number of orders used for modeling, because sample selection also requires complete approval and delivery information to construct labels.

More detailed exploratory analysis, including order distributions over time, customer regions, sellers, and value groups, is conducted by Lam Linh in Chapter 3.

The Chapter 3 EDA findings help the group better understand the data and discuss characteristics associated with late-delivery risk. Nevertheless, model feature selection must still comply with the order_approved_at prediction time and the agreed feature list.
2.2.6. Summary of T05 Data Quality Findings
Task T05 completed raw data quality assessment across all nine Olist CSV tables, covering a total of 52 columns.

The main findings include missing values in the orders, reviews, and products tables and 261,831 fully duplicate rows in the geolocation table. Meanwhile, the eight key and anomalous-value checks detected no violations.

The results are saved in three files:
- [QA Summary Table](../tables/ngoc_lan_t05_summary.csv)
- [Column-Level QA Table](../tables/ngoc_lan_t05_columns.csv)
- [Anomalous Value Check Table](../tables/ngoc_lan_t05_checks.csv)
These tables are used to cross-check data quality with Lam Linh. Ngọc Lan does not independently modify the raw data or repeat the cleaning, integration, and labeling tasks assigned to Chapter 3.

Data source: Brazilian E-Commerce Public Dataset by Olist. The source code and experimental results are presented in [Chapter 2 Notebook – Ngọc Lan](../../notebooks/02_NGOC_LAN_chuong_2.ipynb).
2.3 ML and DL Algorithms
2.3.1. Overview of Machine Learning and Binary Classification
Machine Learning (ML) is a field of artificial intelligence in which models are developed to learn patterns from data and make predictions for new cases.

In the project "Order Data Analysis and Late-Delivery Risk Prediction in E-Commerce," the group uses Supervised Learning to address a binary classification problem.

The target variable is is_late, which has two values:
- is_late = 0: The order is not delivered late.
- is_late = 1: The order is delivered late.
The model aims to estimate the probability of late delivery using information available when the order is approved (order_approved_at).

The group selects three methods: Dummy Classifier, Random Forest, and a Multilayer Perceptron (MLP) neural network. Dummy Classifier serves as a reference model, while Random Forest and MLP are used to investigate the ability to learn from the data.
2.3.2. Dummy Classifier
Dummy Classifier is a simple classification model commonly used to establish a baseline when evaluating machine learning algorithms.

Unlike models that learn relationships between features and labels, Dummy Classifier makes predictions according to a fixed rule, such as predicting the most frequent class or using class proportions in the training data.

In the Olist problem, Dummy Classifier establishes a baseline performance level. If a complex model such as Random Forest or MLP does not improve upon Dummy, the group needs to reconsider its effectiveness.

Because the data is imbalanced between late and non-late orders, a reference model is particularly important to avoid overestimating performance based solely on Accuracy.

Under the group's division of responsibilities, Trúc Chi directly trains Dummy Classifier on the shared Train set and provides Validation results for comparison with the other models.

Ngọc Lan does not retrain Dummy in the Chapter 2 notebook and only uses the appropriate reference results when discussing Random Forest.
2.3.3. Random Forest
Random Forest is an Ensemble Learning algorithm introduced by Breiman (2001). It combines multiple decision trees to produce a collective prediction rather than relying on a single tree.

During training, Random Forest uses Bootstrap Sampling, which draws random samples with replacement from the training data to build decision trees. It also randomly selects subsets of features at node splits.

For classification, Random Forest prediction probabilities are obtained by aggregating probabilities from the individual trees.

Advantages of Random Forest:
- Can learn nonlinear relationships between features and the target variable.
- Suitable for experimentation with tabular data.
- Can be combined with missing-value handling and categorical encoding in a Pipeline.
- Combining multiple trees reduces dependence on any individual decision tree.
Limitations of Random Forest:
- Can require considerable training time and memory when many trees are used.
- Performance depends on hyperparameter settings and data characteristics.
- Can generate many false alerts when applied to imbalanced data.
- Predictions do not directly explain the causes of late delivery.
In this project, Ngọc Lan is responsible for directly training and tuning Random Forest on the shared Train set. Configuration and classification-threshold selection are performed on Validation without using Test.
2.3.4. Multilayer Perceptron Neural Network
A Multilayer Perceptron (MLP) is an artificial neural network consisting of an input layer, one or more hidden layers, and an output layer.

Each neuron receives information from the preceding layer, performs a weighted calculation, and applies an activation function to produce its output.

MLP training uses Backpropagation together with an optimization algorithm to adjust weights and reduce prediction error.

MLP can learn complex nonlinear relationships. However, its performance depends on the network architecture, learning rate, number of iterations, and input preprocessing.

For tabular data, numerical features generally need to be standardized, while categorical variables require appropriate encoding before they are supplied to the model.

In this project, MLP is compared with Random Forest using the same dataset and data-splitting protocol.

Tấn Lên directly trains MLP in Notebook 01. Its results are handed over to Trúc Chi for integration and comparison on Validation.

Ngọc Lan presents only the theoretical foundations of MLP in Chapter 2 and does not retrain this model.
2.3.5. Building and Training Random Forest on Olist Data
a. Input data and data splitting

Random Forest is trained on data processed and aggregated to the order level by Lam Linh.

The three resulting sets contain a total of 91,436 orders: 64,416 Train samples, 12,551 Validation samples, and 14,469 Test samples.

This total is lower than the 96,456 rows in the Chapter 3 model-ready dataset because get_shared_splits() checks timestamp and label validity and applies label-maturity conditions at the split cutoffs.

The number of samples excluded under each condition must be reconciled with Trúc Chi's split results before formal acceptance.

The group uses the shared data split managed by Trúc Chi, identified by:

split_id = 72c64fdd7b6de725a531

The sample counts and roles of the sets are as follows:
Dataset	Orders	Role
Train	64,416	Training Random Forest
Validation	12,551	Configuration selection and evaluation during development
Test	14,469	Reserved for independent evaluation by Vĩnh Chi


The model is trained only on Train. Validation is used to select hyperparameters and the classification threshold, while Test is not used to tune the model.

b. Input feature selection

The group uses the five features agreed upon in the experimental protocol:
Feature	Meaning
purchase_month_number	Month of order placement
purchase_weekday	Day of the week of order placement
purchase_hour	Hour of order placement
approval_delay_hours	Time between order placement and approval
customer_state	Customer's delivery state


Information available only after approval, such as the actual delivery date or post-transaction reviews, is not used as a predictive feature.

c. Preprocessing Pipeline

In the notebook, Ngọc Lan uses scikit-learn's Pipeline and ColumnTransformer to combine preprocessing steps with Random Forest.

Missing numerical values are handled using SimpleImputer(strategy="median").

For the categorical variable, the group uses SimpleImputer(strategy="most_frequent"), followed by OneHotEncoder(handle_unknown="ignore").

The preprocessing steps are fitted on Train through the Pipeline. When evaluating Validation, the group uses only the fitted model and preprocessing steps, without fitting them again on Validation.

This approach helps reduce the risk of information leakage between datasets.

d. Random Forest configuration

The parameters used in the experiment are as follows:
Parameter	Value	Purpose
n_estimators	200	Use 200 decision trees
class_weight	balanced_subsample	Adjust class weights for each bootstrap sample
random_state	42	Fix the source of randomness to support reproducibility
min_samples_leaf	2, 5, 10	Compare the effects of the minimum number of samples per leaf


The parameter n_estimators=200 is fixed across the three experimental configurations. The group uses class_weight="balanced_subsample" to adjust weights between the two classes under class imbalance.

The parameter random_state=42 controls randomness during training.

For min_samples_leaf, the group tests three values: 2, 5, and 10. This parameter specifies the minimum number of samples in a leaf node and therefore affects decision-tree complexity.

e. Configuration selection using Validation

After training the three configurations on the same Train set, the group calculates Average Precision (AP) on Validation to select a model.
min_samples_leaf	Validation AP
2	0.055444
5	0.058271
10	0.067137


Source: Actual execution results from Notebook 02 – Ngọc Lan.

The results show that min_samples_leaf=10 achieves the highest Validation AP among the three tested configurations.

The group therefore selects Random Forest with 200 trees and min_samples_leaf=10 as the model for further evaluation.

This selection identifies only the best configuration among the three tested values; it does not imply that the configuration is optimal in every setting.

f. Model saving and handoff

After completing training and Validation evaluation, Ngọc Lan saves three files:
- models/ngoc_lan_random_forest.joblib: The trained Random Forest Pipeline.
- data/processed/rf_val_predictions.csv: Order identifiers, true labels, and predicted probabilities on Validation.
- data/processed/rf_metadata.json: Configuration, feature, split, and Validation-result metadata.
The model was reloaded on the training machine, and its Validation probabilities were reproduced with a maximum difference of approximately 2.22 × 10⁻¹⁶.

This check confirms local reproducibility of the artifact. Handoff and independent verification by Trúc Chi constitute the next acceptance step.
2.3.6. Discussion and Methodological Limitations
Random Forest was successfully trained on the shared Train set using the five agreed features, with configuration selection based on Validation AP.

Combining preprocessing and classification in the same Pipeline ensures consistent data handling during training, evaluation, and model reloading.

However, Random Forest performance still depends on the information represented by the five input features. Furthermore, late-delivery data is imbalanced between the two classes, requiring additional evaluation through Precision, Recall, F1-score, false-alert counts, and Top-K metrics.

Detailed Random Forest evaluation is presented in Section 2.4. Trúc Chi will integrate the formal comparison of Dummy, Random Forest, and MLP on Validation before Vĩnh Chi performs independent Test evaluation.

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
- Có khả năng học các mối quan hệ phi tuyến giữa đặc trưng và biến mục tiêu.
- Phù hợp để thử nghiệm trên dữ liệu dạng bảng.
- Có thể kết hợp với các phương pháp xử lý giá trị thiếu và mã hóa biến phân loại trong Pipeline.
- Việc kết hợp nhiều cây giúp giảm sự phụ thuộc vào một cây quyết định riêng lẻ.

**Hạn chế của Random Forest:**

- Có thể tiêu tốn thời gian huấn luyện và bộ nhớ khi số lượng cây lớn.
- Hiệu quả phụ thuộc vào cấu hình siêu tham số và đặc điểm dữ liệu.
- Có thể tạo nhiều cảnh báo sai khi áp dụng cho dữ liệu mất cân bằng.
- Kết quả dự đoán chưa phản ánh trực tiếp nguyên nhân khiến đơn hàng giao trễ.

Trong đồ án, Ngọc Lan được phân công trực tiếp huấn luyện và tinh chỉnh Random Forest trên tập Train chung. Việc lựa chọn cấu hình và ngưỡng phân loại được thực hiện trên Validation, không sử dụng Test.

### 2.3.4. Mạng nơ-ron đa lớp MLP

Multi-Layer Perceptron (MLP) là mô hình mạng nơ-ron nhân tạo gồm lớp đầu vào, một hoặc nhiều lớp ẩn và lớp đầu ra.

Mỗi nơ-ron tiếp nhận thông tin từ lớp trước, thực hiện phép tính có trọng số và sử dụng hàm kích hoạt để tạo ra đầu ra.

Quá trình huấn luyện MLP sử dụng phương pháp lan truyền ngược (Backpropagation) kết hợp thuật toán tối ưu nhằm điều chỉnh trọng số và giảm sai số dự đoán.

MLP có khả năng học các mối quan hệ phi tuyến phức tạp. Tuy nhiên, hiệu quả của mô hình phụ thuộc vào kiến trúc mạng, tốc độ học, số vòng lặp và cách xử lý dữ liệu đầu vào.

Đối với dữ liệu dạng bảng, các đặc trưng số thường cần được chuẩn hóa, còn các biến phân loại cần được mã hóa phù hợp trước khi đưa vào mô hình.

Trong đồ án, MLP được sử dụng để so sánh với Random Forest trên cùng bộ dữ liệu và cùng giao thức chia tập.

**Tấn Lên là thành viên trực tiếp huấn luyện MLP** trong notebook 01. Kết quả của mô hình này sẽ được bàn giao cho Trúc Chi để tích hợp và so sánh trên Validation.

Ngọc Lan chỉ trình bày cơ sở lý thuyết của MLP trong Chương 2, không thực hiện huấn luyện lại mô hình này.

### 2.3.5. Phương pháp xây dựng và huấn luyện Random Forest trên dữ liệu Olist

**a. Dữ liệu đầu vào và giao thức chia tập**

Mô hình Random Forest được xây dựng nhằm dự đoán nguy cơ giao hàng trễ của một đơn hàng thương mại điện tử tại thời điểm đơn được phê duyệt (`order_approved_at`). Đầu vào là dữ liệu Olist đã được tích hợp và xử lý ở Chương 3, với mỗi dòng tương ứng một `order_id`.

Nhóm sử dụng bộ chia dữ liệu theo thời gian (Temporal Split) do Trúc Chi quản lý. Ba tập dữ liệu dùng chung có mã định danh `split_id = 72c64fdd7b6de725a531`:

| Tập dữ liệu | Số đơn hàng | Mục đích sử dụng |
|---|---:|---|
| Train | 64.416 | Fit bộ tiền xử lý và huấn luyện Random Forest |
| Validation | 12.551 | Chọn cấu hình, ngưỡng phân loại và đánh giá trong quá trình phát triển |
| Test | 14.469 | Đánh giá độc lập ở Chương 5; không dùng để tinh chỉnh mô hình |

Trong phạm vi thực nghiệm của Ngọc Lan, mô hình chỉ được fit trên Train. Validation được dùng để lựa chọn siêu tham số và ngưỡng dự đoán; Test được giữ độc lập để tránh việc tối ưu mô hình theo dữ liệu đánh giá cuối cùng.

**b. Lựa chọn đặc trưng đầu vào**

Theo danh sách đặc trưng hợp lệ (Feature Whitelist) của nhóm, Random Forest sử dụng năm đặc trưng có thể xác định tại thời điểm `order_approved_at`:

| Đặc trưng | Ý nghĩa |
|---|---|
| `purchase_month_number` | Tháng đặt hàng |
| `purchase_weekday` | Thứ trong tuần khi đặt hàng |
| `purchase_hour` | Giờ đặt hàng |
| `approval_delay_hours` | Khoảng thời gian từ lúc mua đến khi phê duyệt đơn |
| `customer_state` | Bang của khách hàng |

Bốn đặc trưng đầu là biến số và `customer_state` là biến phân loại. Các thông tin chỉ có sau khi giao hàng, ví dụ ngày giao thực tế và điểm đánh giá của khách hàng, không được đưa vào mô hình. Nhờ vậy, quá trình dự đoán hạn chế được rò rỉ thông tin từ tương lai so với thời điểm phê duyệt đơn.

**c. Xây dựng Pipeline tiền xử lý và huấn luyện**

Ngọc Lan sử dụng `Pipeline` kết hợp `ColumnTransformer` của thư viện scikit-learn nhằm đặt các bước tiền xử lý và mô hình Random Forest trong cùng một quy trình.

Đối với biến số, Pipeline sử dụng `SimpleImputer(strategy="median")` để xử lý giá trị thiếu nếu phát sinh. Đối với biến phân loại `customer_state`, dữ liệu được xử lý bằng `SimpleImputer(strategy="most_frequent")`, sau đó mã hóa bằng `OneHotEncoder(handle_unknown="ignore", sparse_output=False)`.

Toàn bộ bộ tiền xử lý và Random Forest được fit bằng Train. Khi dự đoán trên Validation, Pipeline chỉ thực hiện biến đổi theo các tham số đã học từ Train, không fit lại trên Validation. Cách triển khai này giúp thống nhất xử lý đặc trưng và hạn chế rò rỉ dữ liệu giữa các tập.

**d. Thiết lập tham số Random Forest**

Các tham số chính của mô hình được thể hiện ở bảng sau:

| Tham số | Giá trị | Vai trò |
|---|---|---|
| `n_estimators` | 200 | Sử dụng 200 cây quyết định |
| `min_samples_leaf` | 2, 5, 10 | Khảo sát số mẫu tối thiểu tại nút lá |
| `class_weight` | `balanced_subsample` | Điều chỉnh trọng số lớp trên từng mẫu bootstrap |
| `random_state` | 42 | Cố định yếu tố ngẫu nhiên để hỗ trợ tái lập |
| `n_jobs` | -1 | Cho phép sử dụng các lõi xử lý sẵn có |

Nhóm giữ nguyên `n_estimators=200`, `class_weight="balanced_subsample"` và `random_state=42` trong cả ba cấu hình. Chỉ thay đổi `min_samples_leaf` để xem xét ảnh hưởng của độ phức tạp cây đến khả năng xếp hạng nguy cơ giao trễ. Giá trị `min_samples_leaf` lớn hơn có thể giúp hạn chế mô hình học quá chi tiết các mẫu Train, nhưng cần kiểm chứng bằng kết quả Validation.

**e. Lựa chọn cấu hình bằng Average Precision trên Validation**

Sau khi huấn luyện ba cấu hình trên Train, nhóm tính Average Precision (AP) trên cùng tập Validation để lựa chọn cấu hình Random Forest. AP được tính bằng hàm `average_precision_score` của scikit-learn.

| `min_samples_leaf` | AP Validation |
|---|---:|
| 2 | 0,055490 |
| 5 | 0,059485 |
| 10 | **0,064839** |

*Nguồn: Output thực nghiệm trong notebook `02_NGOC_LAN_chuong_2.ipynb`, tập Validation.*

![So sánh Average Precision theo min_samples_leaf của Random Forest](../figures/rf_ap_min_samples_leaf_validation.png)

*Hình 2.4. So sánh AP Validation của ba cấu hình Random Forest. Nguồn: Notebook 02 – Ngọc Lan.*

Kết quả cho thấy AP tăng từ 0,055490 lên 0,064839 trong ba cấu hình khảo sát. Trong đó, cấu hình `min_samples_leaf=10` đạt AP cao nhất và được lựa chọn để đánh giá tiếp. Kết luận này chỉ đúng trong phạm vi ba cấu hình đã thử, không có nghĩa `min_samples_leaf=10` luôn là lựa chọn tối ưu cho mọi bộ dữ liệu.

**f. Lưu mô hình và sản phẩm bàn giao**

Sau quá trình huấn luyện, nhóm lưu Pipeline Random Forest và các kết quả cần thiết để Chương 4 tiếp nhận:

- `models/ngoc_lan_random_forest.joblib`: Pipeline gồm bộ tiền xử lý và Random Forest đã huấn luyện.
- `data/processed/rf_val_predictions.csv`: `order_id`, nhãn thực tế và xác suất dự đoán trên Validation.
- `data/processed/rf_metadata.json`: Thông tin cấu hình mô hình, danh sách đặc trưng, `split_id`, ngưỡng và kết quả Validation.

Notebook đã kiểm tra việc nạp lại Pipeline và tái lập xác suất trên Validation. Sai lệch lớn nhất ghi nhận khoảng `2,22 × 10⁻¹⁶`, thấp hơn dung sai kiểm tra `10⁻¹²`; bước kiểm tra cục bộ đạt PASS. Kết quả này chứng minh mô hình có thể tái lập trong môi trường đã chạy, nhưng không tự thay thế cho việc xác nhận tiếp nhận và kiểm tra độc lập của Trúc Chi.

### 2.3.6. Nhận xét và giới hạn phương pháp

Quá trình thực nghiệm cho thấy Random Forest có thể được xây dựng trên năm đặc trưng hợp lệ tại thời điểm phê duyệt đơn và đánh giá theo một giao thức chia dữ liệu thống nhất. Việc ghép tiền xử lý với bộ phân loại trong Pipeline giúp giảm nguy cơ sai lệch giữa quá trình huấn luyện và dự đoán.

Tuy nhiên, chỉ sử dụng năm đặc trưng khiến lượng thông tin mà mô hình khai thác còn hạn chế. Tập Validation có tỷ lệ đơn giao trễ thấp, vì vậy Accuracy đơn thuần không phản ánh đầy đủ chất lượng phát hiện lớp trễ. Nhóm cần xem xét đồng thời AP, Precision, Recall, F1-score, Confusion Matrix và Top-K.

Chương 2 trình bày thực nghiệm Random Forest trên Validation. Trúc Chi tiếp nhận kết quả để so sánh với Dummy Classifier và MLP trong Chương 4; Vĩnh Chi thực hiện đánh giá độc lập trên Test ở Chương 5. Những kết quả thuộc các tập dữ liệu khác nhau không được dùng thay thế cho nhau.

**Nguồn tham khảo:**

- Breiman, L. (2001). *Random Forests*. https://doi.org/10.1023/A:1010933404324
- [Scikit-learn – Ensemble Methods](https://scikit-learn.org/stable/modules/ensemble.html)
- [Giao thức thực nghiệm GR02](../../docs/EXPERIMENT_PROTOCOL.md)
- [Notebook 02 – Ngọc Lan](../../notebooks/02_NGOC_LAN_chuong_2.ipynb)
=======
References:
- Breiman, L. (2001). Random Forests. https://doi.org/10.1023/A:1010933404324
- Scikit-learn – DummyClassifier: https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyClassifier.html
- Scikit-learn – Ensemble Methods: https://scikit-learn.org/stable/modules/ensemble.html
- Scikit-learn – Neural Network Models: https://scikit-learn.org/stable/modules/neural_networks_supervised.html
- [GR02 Experimental Protocol](../../docs/EXPERIMENT_PROTOCOL.md)
- [Random Forest Experimental Notebook – Ngọc Lan](../../notebooks/02_NGOC_LAN_chuong_2.ipynb)
2.4 Evaluation Metrics for Imbalanced Data
2.4.1. Class Imbalance in Classification
Imbalanced Data occurs when sample counts differ substantially between classes. In late-delivery prediction, late orders are typically less frequent than on-time orders.
>>>>>>> main:reports/chapters/CH02_THEORY.md

The group's Validation set contains 12,551 orders, including 539 late orders and 12,012 non-late orders. Late orders account for approximately 4.29% of the set.

This imbalance means that evaluating a model solely through Accuracy may be misleading. For example, a model that always predicts non-late delivery can still achieve high Accuracy while detecting no late orders.

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
Dữ liệu mất cân bằng (Imbalanced Data) là trường hợp số lượng mẫu giữa các lớp có sự chênh lệch lớn. Trên tập Validation của đồ án Olist, trong 12.551 đơn hàng có 539 đơn giao trễ và 12.012 đơn không giao trễ. Như vậy, tỷ lệ đơn giao trễ là khoảng 4,29%.

Nếu một mô hình luôn dự đoán đơn không trễ, Accuracy vẫn có thể đạt khoảng 95,71% nhưng Recall của lớp trễ bằng 0. Do đó, nhóm ưu tiên các chỉ số thể hiện trực tiếp khả năng phát hiện đơn giao trễ và chất lượng cảnh báo, gồm Precision, Recall, F1-score, AP, False Positive và Top-K.
=======
The group therefore uses more suitable metrics, including Precision, Recall, F1-score, Average Precision (AP), False Positive (FP), and Top-K metrics, to evaluate Random Forest.
2.4.2. Confusion Matrix
A Confusion Matrix compares model predictions with the true labels.

In this project, the positive class represents late orders, and the negative class represents non-late orders.

The four confusion-matrix outcomes are:
- True Positive (TP): An order that was actually late and was predicted to be late.
- True Negative (TN): An order that was not late and was correctly predicted as such.
- False Positive (FP): An order that was not late but was incorrectly flagged as late.
- False Negative (FN): An order that was actually late but was not detected by the model.
Table 2.3. Random Forest Confusion Matrix on Validation
Actual label	Predicted non-late (0)	Predicted late (1)
Non-late (0)	TN = 8,822	FP = 3,190
Late (1)	FN = 317	TP = 222

>>>>>>> main:reports/chapters/CH02_THEORY.md

Source: Actual Random Forest execution results on the Validation set in Notebook 02.

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
Ma trận nhầm lẫn (Confusion Matrix) dùng để đối chiếu nhãn thực tế với nhãn do mô hình dự đoán. Trong bài toán này, lớp dương (`is_late=1`) là đơn giao trễ và lớp âm (`is_late=0`) là đơn không trễ.

- **True Positive (TP):** Đơn thực tế giao trễ và được dự đoán giao trễ.
- **True Negative (TN):** Đơn thực tế không trễ và được dự đoán đúng.
- **False Positive (FP):** Đơn thực tế không trễ nhưng bị cảnh báo giao trễ.
- **False Negative (FN):** Đơn thực tế giao trễ nhưng mô hình không phát hiện được.

**Bảng 2.3. Ma trận nhầm lẫn của Random Forest trên Validation, ngưỡng 0,25**

| Nhãn thực tế | Dự đoán không trễ (0) | Dự đoán giao trễ (1) |
|---|---:|---:|
| Không giao trễ (0) | TN = 8.730 | FP = 3.282 |
| Giao trễ (1) | FN = 317 | TP = 222 |

*Nguồn: Output Random Forest trên tập Validation, Notebook 02 – Ngọc Lan.*

![Ma trận nhầm lẫn Random Forest trên tập Validation](../figures/rf_confusion_matrix_validation.png)

*Hình 2.5. Confusion Matrix của Random Forest trên Validation tại ngưỡng 0,25. Nguồn: Notebook 02 – Ngọc Lan.*

Từ 539 đơn thực tế giao trễ, Random Forest phát hiện đúng 222 đơn và bỏ sót 317 đơn. Trong số 12.012 đơn không trễ, mô hình xác định đúng 8.730 đơn nhưng cảnh báo sai 3.282 đơn. Tổng bốn ô bằng 12.551, đúng với số mẫu Validation.

Số cảnh báo sai lớn cho thấy khi sử dụng ngưỡng 0,25, mô hình chưa phù hợp để tự động kích hoạt can thiệp cho mọi đơn được cảnh báo. Cần đối chiếu thêm với Precision, Recall và kết quả Top-K nhằm cân nhắc hiệu quả vận hành.
=======
The model correctly identifies 222 late orders but misses 317 late orders. Meanwhile, 3,190 orders that were not late are incorrectly flagged.

The confusion matrix contains 12,551 samples in total, matching the size of the Validation set.

These results show that Random Forest detects some late orders but still generates a substantial number of false alerts.
2.4.3. Precision, Recall, and F1-Score
a. Precision

Precision is the proportion of correctly predicted late orders among all orders flagged as late by the model.

Formula:

Precision = TP / (TP + FP)

For Random Forest:

Precision = 222 / (222 + 3190) = 0.065064

Precision is approximately 6.51%.

This means that only approximately 6.51% of orders flagged as late were actually delivered late.
>>>>>>> main:reports/chapters/CH02_THEORY.md

The low Precision indicates that the model generates many false alerts, limiting its direct use in operational workflows.

b. Recall

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
Precision cho biết tỷ lệ đơn giao trễ thực sự trong tổng số đơn được mô hình dự đoán giao trễ:
=======
Recall is the proportion of actual late orders that are correctly detected.

Formula:
>>>>>>> main:reports/chapters/CH02_THEORY.md

Recall = TP / (TP + FN)

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
Với kết quả Validation:

`Precision = 222 / (222 + 3282) = 0,063356 ≈ 6,34%`

Như vậy, trong 3.504 đơn được cảnh báo giao trễ, chỉ có 222 đơn thực tế giao trễ. Precision thấp phản ánh số lượng cảnh báo sai còn cao.
=======
Using the experimental results:

Recall = 222 / (222 + 317) = 0.411874

Recall is approximately 41.19%.

This indicates that Random Forest detects approximately 41.19% of actual late orders in Validation while missing approximately 58.81%.

c. F1-score
>>>>>>> main:reports/chapters/CH02_THEORY.md

F1-score is the harmonic mean of Precision and Recall, reflecting the balance between the two metrics.

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
Recall thể hiện tỷ lệ đơn giao trễ thực tế được phát hiện đúng:
=======
Formula:

F1 = 2 × Precision × Recall / (Precision + Recall)
>>>>>>> main:reports/chapters/CH02_THEORY.md

The model result is:

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
Kết quả:

`Recall = 222 / (222 + 317) = 0,411874 ≈ 41,19%`

Mô hình nhận diện được khoảng 41,19% đơn trễ trên Validation nhưng vẫn bỏ sót khoảng 58,81%. Đây là hạn chế đáng chú ý nếu mục tiêu vận hành là phát hiện sớm phần lớn các đơn có nguy cơ trễ.
=======
F1-score = 0.112377

The F1-score indicates that the combined performance in generating accurate alerts and detecting late orders remains limited.

The main reason is low Precision, despite Recall capturing a portion of late orders.
2.4.4. Precision–Recall Curve and Average Precision
The Precision–Recall Curve (PR Curve) shows the relationship between Precision and Recall as the classification threshold changes.

For imbalanced classification problems, the PR Curve provides a direct view of positive-class detection and the trade-off between correct and false alerts.
>>>>>>> main:reports/chapters/CH02_THEORY.md

Average Precision (AP) summarizes ranking performance based on the Precision–Recall relationship. In scikit-learn, AP is calculated as a weighted sum of Precision values, with the increases in Recall serving as weights.

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
F1-score là trung bình điều hòa của Precision và Recall, giúp xem xét đồng thời chất lượng cảnh báo và khả năng phát hiện lớp trễ:
=======
AP must be distinguished from PR-AUC calculated using the trapezoidal rule because the two methods can produce different results.

In the experiment, the group uses scikit-learn's average_precision_score to evaluate and select the Random Forest configuration.
>>>>>>> main:reports/chapters/CH02_THEORY.md

After training three configurations with min_samples_leaf set to 2, 5, and 10, the Validation AP results are:
min_samples_leaf	Validation AP
2	0.055444
5	0.058271
10	0.067137

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
Tại ngưỡng 0,25, Random Forest đạt `F1-score = 0,109819`. Giá trị này còn thấp, chủ yếu do Precision chỉ khoảng 6,34%, dù Recall đạt 41,19%.
=======

The configuration with min_samples_leaf=10 achieves the highest AP among the three tested configurations and is therefore selected for further evaluation.

AP = 0.067137 reflects the model's ability to rank late-delivery risk on Validation. However, this metric alone is insufficient to establish effective real-world deployment; Precision, Recall, and the costs of false alerts must also be considered.
2.4.5. False Positives and Top-K Evaluation
a. False Positives

A False Positive (FP) occurs when the model flags an order as being at risk of late delivery, but the order is actually delivered on time.
>>>>>>> main:reports/chapters/CH02_THEORY.md

In practice, false alerts may cause businesses to allocate resources to orders that do not require intervention.

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
Precision–Recall Curve (PR Curve) thể hiện sự thay đổi giữa Precision và Recall tại nhiều ngưỡng dự đoán khác nhau. Trong dữ liệu mất cân bằng, PR Curve giúp theo dõi trực tiếp chất lượng phát hiện lớp dương thay vì chỉ dựa vào Accuracy.

Average Precision (AP) là chỉ số tổng hợp chất lượng xếp hạng theo đường PR. Trong notebook, nhóm sử dụng hàm `average_precision_score` của scikit-learn; chỉ số này không nhất thiết trùng với diện tích dưới đường PR khi tính bằng phép nội suy hình thang.

Sau khi khảo sát ba cấu hình, Random Forest được lựa chọn với `min_samples_leaf=10` và đạt **AP Validation = 0,064839**. Tỷ lệ đơn trễ trên Validation là `539 / 12.551 ≈ 0,042945`, được dùng làm mức tham chiếu cho mô hình dự đoán xác suất không đổi theo chiến lược `prior`.

![Đường cong Precision Recall của Random Forest trên Validation](../figures/rf_pr_validation.png)

*Hình 2.6. Precision–Recall Curve của Random Forest trên tập Validation. Nguồn: Notebook 02 – Ngọc Lan.*

Biểu đồ cho thấy Precision và Recall có sự đánh đổi khi thay đổi ngưỡng. Kết quả AP cao hơn tỷ lệ trễ nền cho thấy Random Forest có khả năng xếp hạng nguy cơ tốt hơn mức tham chiếu; tuy nhiên AP tuyệt đối còn thấp. Vì vậy, kết quả này chưa đủ để kết luận mô hình sẵn sàng ứng dụng tự động trong thực tế.
=======
At a classification threshold of 0.25, Random Forest produces:
- 222 correct alerts (TP).
- 3,190 false alerts (FP).
- A total of 3,412 orders flagged as being at risk of late delivery.
Most alerts at this threshold are therefore incorrect. If a business checks all 3,412 flagged orders, the workload may be substantial relative to the number of actual late orders detected.

However, increasing the threshold to reduce FP may cause the model to miss additional late orders. Threshold selection should therefore consider the trade-off between Precision and Recall rather than focus exclusively on reducing false alerts.

b. Top-K evaluation

Top-K evaluation ranks orders by predicted late-delivery probability in descending order and selects the first K orders for priority monitoring.

The metrics used include:

Precision@K = Number of actual late orders in the Top-K / K

Recall@K = Number of actual late orders in the Top-K / Total number of late orders

Table 2.4. Random Forest Top-K Evaluation Results on Validation
K	TP@K	FP@K	Precision@K	Recall@K
50	9	41	18.00%	1.67%
100	14	86	14.00%	2.60%
200	27	173	13.50%	5.01%

>>>>>>> main:reports/chapters/CH02_THEORY.md

Source: Actual Random Forest execution results on the Validation set in Notebook 02.

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
**a. False Positive và chi phí cảnh báo sai**

False Positive là các đơn không giao trễ nhưng bị mô hình cảnh báo là giao trễ. Trong quy trình vận hành, nếu nhân viên phải kiểm tra thủ công những đơn được cảnh báo, FP có thể làm tăng khối lượng công việc mà không mang lại lợi ích tương ứng.

Tại ngưỡng 0,25 trên Validation, Random Forest phát ra **3.504 cảnh báo**, trong đó có **222 cảnh báo đúng (TP)** và **3.282 cảnh báo sai (FP)**. Ngưỡng thấp hơn thường có thể giúp tăng Recall, nhưng cũng có thể làm tăng FP. Ngược lại, tăng ngưỡng có thể giảm số cảnh báo sai nhưng làm bỏ sót thêm đơn trễ.
=======
When the 50 orders with the highest risk scores are selected, the model correctly identifies 9 late orders, yielding Precision@50 = 18%.

Expanding the list to 100 and 200 orders increases the number of detected late orders to 14 and 27, respectively. However, Precision@K decreases accordingly.

This shows that expanding the priority list may detect more late orders while also increasing the number of false alerts.

Top-K may support operations when a business can inspect only a limited number of orders. However, its applicability requires further evaluation on independent data.
2.4.6. Summary of Random Forest Validation Results
After training and configuration selection, the group uses Random Forest with the following parameters:
- n_estimators=200
- min_samples_leaf=10
- class_weight="balanced_subsample"
- random_state=42
Following the experimental protocol in src/experiment.py, the group tests 17 classification thresholds from 0.10 to 0.90 in increments of 0.05 on Validation.

The threshold with the highest F1-score is selected. When multiple thresholds have the same F1-score, preference is given to the one with fewer False Positives.

The experimental results select a threshold of 0.25 for Random Forest on Validation.

Table 2.5. Summary of Random Forest Results on Validation
Metric	Result
Validation orders	12,551
Actual late orders	539
AP	0.067137
Precision	0.065064
Recall	0.411874
F1-score	0.112377
Threshold	0.25
TP	222
FP	3,190
FN	317
TN	8,822
Precision@50	0.180
Precision@100	0.140
Precision@200	0.135
>>>>>>> main:reports/chapters/CH02_THEORY.md


<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
Top-K được sử dụng để mô phỏng trường hợp doanh nghiệp chỉ có khả năng kiểm tra một số lượng đơn hàng nhất định. Các đơn được xếp theo xác suất giao trễ từ cao xuống thấp; sau đó chọn K đơn đứng đầu.

`Precision@K = TP@K / K`

`Recall@K = TP@K / Tổng số đơn giao trễ thực tế`

**Bảng 2.4. Kết quả Top-K của Random Forest trên Validation**

| K | TP@K | FP@K | Precision@K | Recall@K |
|---|---:|---:|---:|---:|
| 50 | 9 | 41 | 18,00% | 1,67% |
| 100 | 12 | 88 | 12,00% | 2,23% |
| 200 | 22 | 178 | 11,00% | 4,08% |

*Nguồn: Output Top-K trên tập Validation, Notebook 02 – Ngọc Lan.*

![Biểu đồ Precision theo Top K Random Forest trên Validation](../figures/rf_precision_at_k_validation.png)

*Hình 2.7. Precision@K của Random Forest trên Validation tại K = 50, 100 và 200. Nguồn: Notebook 02 – Ngọc Lan.*

Ở Top-50, mô hình xác định đúng 9 đơn trễ, đạt Precision@50 = 18%. Khi mở rộng đến Top-100 và Top-200, số đơn trễ phát hiện được lần lượt là 12 và 22, trong khi Precision@K giảm tương ứng còn 12% và 11%.

Kết quả cho thấy việc mở rộng danh sách ưu tiên giúp phát hiện thêm đơn trễ nhưng cũng làm tăng số đơn không trễ cần kiểm tra. Vì vậy, Top-K phù hợp để minh họa bài toán phân bổ nguồn lực giám sát, song chưa chứng minh được hiệu quả vận hành nếu chưa có dữ liệu chi phí và thử nghiệm can thiệp thực tế.
=======
Source: Notebook 02 – Ngọc Lan, Validation evaluation results; split_id = 72c64fdd7b6de725a531.

The results show that Random Forest can identify some late orders, but its classification performance at the selected threshold remains limited.

In particular, Precision = 6.51% and FP = 3,190 indicate that false-alert volume is a significant concern if the model is used to assist order-monitoring staff.

Conversely, the Top-K results suggest that selecting a small list based on risk scores can yield a higher proportion of correct alerts than inspecting all orders exceeding the 0.25 threshold.
2.4.7. Comparison with Dummy Classifier and Practical Limitations
Dummy Classifier is used as a reference model in this problem.

Under a strategy that assigns constant probabilities based on the class proportions in Train (strategy="prior"), the reference AP on Validation equals that set's late-delivery prevalence, approximately 0.042945.

Random Forest achieves AP = 0.067137, exceeding the reference by approximately 0.024192.

This indicates that Random Forest has learned some useful information for ranking late-delivery risk rather than assigning the same probability to every order.

However, this comparison is limited to the reference AP for Dummy under the prior strategy. A formal comparison of Dummy, Random Forest, and MLP must be reconciled with the actual models integrated by Trúc Chi on the same Validation set.

Limitations of Random Forest

First, the number of false alerts remains high. At the 0.25 threshold, the model produces 3,190 false alerts, creating difficulties if a business must inspect every order flagged as being at risk of late delivery.

Second, Recall is 41.19%, meaning that the model still misses more than half of the actual late orders. These results therefore cannot support a comprehensive warning system.
>>>>>>> main:reports/chapters/CH02_THEORY.md

Third, the model uses only five input features whose availability times have been checked by the group. This approach helps limit data leakage but also restricts the information available for prediction.

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
Sau quá trình huấn luyện và lựa chọn cấu hình, Random Forest được chốt với `n_estimators=200`, `min_samples_leaf=10`, `class_weight="balanced_subsample"` và `random_state=42`.

Nhóm kiểm tra 17 ngưỡng từ 0,10 đến 0,90 với bước 0,05 trên Validation. Ngưỡng lựa chọn là **0,25**, dựa trên F1-score cao nhất trong phạm vi khảo sát; khi cần phân định, quy trình ưu tiên ít cảnh báo sai hơn. Việc lựa chọn ngưỡng không sử dụng Test.
=======
Fourth, the study uses data from Brazil between 2016 and 2018 and includes only orders eligible for labeling. The results therefore cannot be directly generalized to all orders or present-day e-commerce systems.

Conclusion

Random Forest training and Validation evaluation have been completed according to the group's shared protocol.

The model achieves AP = 0.067137, higher than the Dummy reference of approximately 0.042945, but remains limited in Precision, Recall, and false-alert volume.

The current results are therefore appropriate for research, evaluation, and experimentation with order prioritization support, but do not establish that the model is ready for real-world deployment.
>>>>>>> main:reports/chapters/CH02_THEORY.md

All numerical results in this section are based on Validation. Final evaluation on Test is conducted independently by Vĩnh Chi in Chapter 5.

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
| Chỉ số | Kết quả |
|---|---:|
| Số đơn Validation | 12.551 |
| Số đơn giao trễ thực tế | 539 |
| AP | **0,064839** |
| Precision | 0,063356 |
| Recall | 0,411874 |
| F1-score | 0,109819 |
| Threshold | 0,25 |
| TP | 222 |
| FP | 3.282 |
| FN | 317 |
| TN | 8.730 |
| Precision@50 | 0,180 |
| Precision@100 | 0,120 |
| Precision@200 | 0,110 |

*Nguồn: Notebook 02 – Ngọc Lan; tập Validation, split_id = `72c64fdd7b6de725a531`.*

Kết quả cho thấy Random Forest có khả năng phát hiện một phần các đơn giao trễ nhưng chưa có độ chính xác cảnh báo cao: Precision chỉ khoảng 6,34% và số cảnh báo sai lên đến 3.282 tại ngưỡng được lựa chọn. Trong khi đó, Top-K có Precision cao hơn khi ưu tiên một danh sách đơn hàng ngắn, nhưng chỉ bao phủ một tỷ lệ nhỏ trong tổng số đơn trễ.
=======
References:
- Scikit-learn – Precision, Recall, and F1-Score
- Scikit-learn – Average Precision
- Scikit-learn – DummyClassifier
- [RF Experimental Notebook – Ngọc Lan](../../notebooks/02_NGOC_LAN_chuong_2.ipynb)
- [GR02 Experimental Protocol](../../docs/EXPERIMENT_PROTOCOL.md)
2.5 Related Work
2.5.1. Study by Salari et al. (2022)
Title: Real-Time Delivery Time Forecasting and Promising in Online Retailing: When Will Your Package Arrive?

Authors: Nooshin Salari, Sheng Liu, and Zuo-Jun Max Shen (2022).

Source: https://doi.org/10.1287/msom.2022.1081

Research objective

Salari et al. (2022) investigate delivery-time forecasting in e-commerce to help businesses provide appropriate promised delivery dates to customers.
>>>>>>> main:reports/chapters/CH02_THEORY.md

The study emphasizes that delivery-time forecasting concerns not only predictive accuracy but also customer satisfaction and business performance.

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
Dummy Classifier đóng vai trò mô hình tham chiếu (baseline). Với chiến lược `prior`, mô hình cho cùng xác suất dự đoán cho mọi đơn hàng, nên AP trên Validation xấp xỉ tỷ lệ giao trễ thực tế của tập này là **0,042945**.

Random Forest đạt **AP = 0,064839**, cao hơn mức tham chiếu khoảng **0,021894 điểm AP** (tương đương khoảng 2,19 điểm phần trăm). Kết quả cho thấy RF đã khai thác được một phần thông tin có ích để xếp hạng nguy cơ so với mô hình dự đoán xác suất không đổi.

Tuy nhiên, Random Forest vẫn có những hạn chế chính:

- **Cảnh báo sai còn nhiều:** Với ngưỡng 0,25, có 3.282 đơn thực tế không trễ bị cảnh báo sai.
- **Bỏ sót đơn trễ:** Recall đạt khoảng 41,19%, đồng nghĩa gần 58,81% đơn giao trễ thực tế không được phát hiện ở ngưỡng này.
- **Thông tin đầu vào giới hạn:** Năm đặc trưng hợp lệ tại `order_approved_at` giúp hạn chế rò rỉ dữ liệu nhưng có thể chưa đủ để phản ánh đầy đủ các nguyên nhân giao hàng trễ.
- **Giới hạn về dữ liệu:** Bộ Olist phản ánh giao dịch tại Brazil giai đoạn 2016–2018 và tập mẫu được lựa chọn theo điều kiện tạo nhãn; kết quả không thể tự động khái quát sang mọi nền tảng thương mại điện tử.
=======
Data and methods

The authors use real-world data from the JD.com e-commerce platform.

The study applies tree-based forecasting methods and extends Quantile Regression Forest to estimate delivery-time distributions.

Based on the forecasts, the researchers develop a rule for selecting promised delivery dates that considers costs and sales impacts.

Research findings

Simulation results show that the proposed delivery-promise policy can improve sales by approximately 6.1% compared with the existing policy.

This suggests that delivery-time forecasting can support operational decisions rather than serve only a predictive purpose.

Limitations

The study focuses on delivery-time forecasting and promised-date optimization rather than directly addressing binary classification of late orders.

Furthermore, JD.com's data and operating conditions may differ from those represented in the Olist dataset.
>>>>>>> main:reports/chapters/CH02_THEORY.md

Applicability to this project

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
Random Forest đã hoàn thành huấn luyện trên Train và lựa chọn cấu hình, ngưỡng phân loại trên Validation theo giao thức chung. Bốn hình trực quan hóa gồm so sánh AP theo cấu hình, Confusion Matrix, Precision–Recall Curve và Precision@K giúp làm rõ hiệu quả dự đoán và các giới hạn của mô hình.

Mặc dù AP cao hơn mức tham chiếu Dummy, độ chính xác cảnh báo thấp và số FP lớn cho thấy mô hình phù hợp hơn với mục đích nghiên cứu, so sánh phương pháp và thử nghiệm danh sách ưu tiên, chưa đủ căn cứ để triển khai cảnh báo tự động.

Kết quả trên đây chỉ thuộc **Validation**. Việc so sánh chính thức giữa Dummy, Random Forest và MLP do Trúc Chi tích hợp ở Chương 4, còn Vĩnh Chi đánh giá độc lập trên **Test** ở Chương 5. Kết quả Validation và Test được báo cáo riêng, không thay thế cho nhau.
=======
The study helps the group recognize the role of early forecasting in logistics operations.

In the Olist project, the group selects order_approved_at as the time for predicting late-delivery risk. Predictions are expected to help identify high-risk orders and prioritize their monitoring.

However, the group does not directly implement the study's promised-delivery-date optimization algorithm.
2.5.2. Study by Saini et al. (2026)
Title: Interpretable and Leakage-Aware Prediction of Shipment Delays in Global Supply Chains: A Random Forest–SHAP Workflow with Multi-Model Benchmarking on the DataCo Dataset.

Authors: Divyansh Saini, Harman Singh, and Bhavya Agarwal (2026).
>>>>>>> main:reports/chapters/CH02_THEORY.md

Source: https://doi.org/10.1108/MSCRA-04-2026-0035

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
- [Scikit-learn – Precision, Recall và F1-score](https://scikit-learn.org/stable/modules/model_evaluation.html)
- [Scikit-learn – Average Precision](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.average_precision_score.html)
- [Scikit-learn – DummyClassifier](https://scikit-learn.org/stable/modules/generated/sklearn.dummy.DummyClassifier.html)
- [Notebook 02 – Ngọc Lan](../../notebooks/02_NGOC_LAN_chuong_2.ipynb)
- [Giao thức thực nghiệm GR02](../../docs/EXPERIMENT_PROTOCOL.md)
=======
Research objective
>>>>>>> main:reports/chapters/CH02_THEORY.md

Saini et al. (2026) investigate shipment dispatch delay prediction in supply chains, with a particular focus on controlling Data Leakage.

The authors argue that a model may achieve very high evaluation scores without accurately reflecting real-world predictive performance if it uses information available only after the intended prediction time.

Data and methods

The study uses 172,765 completed shipment records from the DataCo dataset.

The authors examine when each feature becomes available to identify information that can legitimately be used at order placement.

After controlling data leakage, they train and compare multiple models, including Random Forest, and use SHAP to examine model interpretability.

Research findings

Random Forest achieves R² = 0.2719 when using only features legitimately available at the prediction time.

When retrospective information is added, R² rises to 0.7589. The difference of 0.4870 demonstrates that data leakage can substantially inflate apparent model performance.

The findings emphasize the importance of checking feature availability times before training.

Limitations

The study uses the DataCo dataset and focuses on predicting shipment dispatch delays through regression.

In contrast, the group's Olist project addresses late-delivery risk classification. Therefore, the study's R² cannot be directly compared with the AP or F1-score of Random Forest on Olist.

Applicability to this project

This study is directly relevant to the group's model development methodology.

The group selects order_approved_at as the prediction time and uses only five features whose availability at that point has been examined.

Subsequent fulfillment information, such as order_delivered_customer_date, order_delivered_carrier_date, and review_score, is excluded from the input features.

Random Forest is also trained only on Train, with configuration and classification-threshold selection performed using Validation. Test remains independent for final evaluation.
2.5.3. Study by Zhang et al. (2026)
Title: A Deep Tabular Learning Framework for E-Commerce Delivery Delay Prediction and Cost-Sensitive Operational Risk Mitigation.

Authors: Yuxuan Zhang, Yangxin Wang, and Yuanyuan Wang (2026).

Source: https://doi.org/10.3390/a19070597

Research objective

Zhang et al. (2026) investigate the application of deep learning to tabular data for predicting late-delivery risk in e-commerce.

In addition to predictive performance, the study examines how model outputs can support operational decisions that account for costs.

Data and methods

The study uses a public e-commerce logistics dataset available on Kaggle.

The authors propose a Gated Feature Interaction Multilayer Perceptron (GFI-MLP) architecture that captures interactions between features in tabular data.

The model is compared with several other machine learning and deep learning methods to evaluate predictive performance.

Research findings

GFI-MLP achieves AUC = 0.8464 and F1-score = 0.8236 on the dataset examined in the study.

The findings suggest that neural networks can effectively capture relationships in e-commerce logistics data when appropriately designed and trained.

Limitations

The study uses a different dataset and data-processing approach from the Olist project.

Moreover, GFI-MLP includes a specialized feature-interaction mechanism and is more complex than the conventional MLP implemented by the group.

Therefore, the study's AUC or F1-score cannot be used directly to conclude that MLP will necessarily outperform Random Forest on Olist.

Applicability to this project

The study provides a reference for using MLP in late-delivery risk prediction.

In this project, Tấn Lên is responsible for MLP training, while Ngọc Lan handles Random Forest. The two models use the same data, features, and splitting protocol to support a fair comparison.

The suitability of either model must be determined from the group's actual Validation and Test results, rather than from a study using a different dataset.
2.5.4. Synthesis and Implications for the Project
Table 2.6. Summary and Comparison of Related Studies
Study	Main methods and findings	Limitations	Applicability
Salari et al. (2022)	Delivery-time distribution forecasting; the proposed policy improves sales by approximately 6.1% in simulation	Forecasts delivery time rather than directly classifying late deliveries	Provides a reference for the role of early forecasting in operational support
Saini et al. (2026)	Random Forest, SHAP, and Data Leakage control; R² = 0.2719 without retrospective information, increasing to 0.7589 with leakage	A shipment dispatch delay regression problem that differs from Olist	Supports checking feature availability at prediction time and preventing data leakage
Zhang et al. (2026)	GFI-MLP; AUC = 0.8464 and F1-score = 0.8236	Uses a different dataset and architecture from Olist and conventional MLP	Provides a reference for using and comparing neural networks on tabular data


Source: Compiled by the author from Salari et al. (2022), Saini et al. (2026), and Zhang et al. (2026).

These three studies indicate that late-delivery prediction depends not only on the algorithm but also on data quality, information availability, and evaluation objectives.

Salari et al. demonstrate the value of early forecasting for logistics operations. Saini et al. highlight the risk of data leakage when retrospective information is used. Meanwhile, Zhang et al. demonstrate the potential of neural networks for learning from tabular data.

Based on these findings, the group formulates a late-delivery risk classification problem at order_approved_at using the Olist dataset.

The three models used in the project are Dummy Classifier, Random Forest, and MLP. They are trained, integrated, and evaluated under the same protocol to ensure comparability.

Because the data is imbalanced between late and non-late orders, the group uses Average Precision, Precision, Recall, F1-score, False Positives, and Top-K metrics for evaluation.

The group also emphasizes leakage prevention and the separation of the roles of Train, Validation, and Test.

Related studies provide theoretical and methodological references, but the project's final findings must be based on actual experiments using Olist data.

References for Section 2.5

[1] Salari, N., Liu, S., & Shen, Z.-J. M. (2022). Real-Time Delivery Time Forecasting and Promising in Online Retailing: When Will Your Package Arrive? Manufacturing & Service Operations Management, 24(3), 1421–1436. https://doi.org/10.1287/msom.2022.1081

[2] Saini, D., Singh, H., & Agarwal, B. (2026). Interpretable and leakage-aware prediction of shipment delays in global supply chains: A Random Forest–SHAP workflow with multi-model benchmarking on the DataCo dataset. Modern Supply Chain Research and Applications, 8(3), 419–433. https://doi.org/10.1108/MSCRA-04-2026-0035

[3] Zhang, Y., Wang, Y., & Wang, Y. (2026). A Deep Tabular Learning Framework for E-Commerce Delivery Delay Prediction and Cost-Sensitive Operational Risk Mitigation. Algorithms, 19(7), 597. https://doi.org/10.3390/a19070597
APPENDIX A – Internal Acceptance Review Notes
The content below is retained from the group leader's assignment outline for progress tracking; it is not part of theoretical Sections 2.1–2.5.
Align numerical results, variable names, and citations with the corresponding implementation or notebook before opening a pull request.

<<<<<<< HEAD:reports/chapters/CH02_THEORY_da_viet_lai_RF.md
Bên cạnh khả năng dự đoán, nghiên cứu còn xem xét cách sử dụng kết quả mô hình nhằm hỗ trợ các quyết định vận hành có tính đến chi phí.

**Dữ liệu và phương pháp**

Nghiên cứu sử dụng dữ liệu logistics thương mại điện tử công khai trên Kaggle.

Các tác giả đề xuất kiến trúc Gated Feature Interaction Multilayer Perceptron (GFI-MLP), cho phép khai thác những tương tác giữa các đặc trưng trong dữ liệu bảng.

Mô hình được so sánh với nhiều phương pháp học máy và học sâu khác để đánh giá hiệu quả dự đoán.

**Kết quả nghiên cứu**

GFI-MLP đạt AUC = 0,8464 và F1-score = 0,8236 trên bộ dữ liệu được nghiên cứu.

Kết quả cho thấy mô hình mạng nơ-ron có thể khai thác hiệu quả các quan hệ trong dữ liệu logistics thương mại điện tử khi được xây dựng và huấn luyện phù hợp.

**Hạn chế**

Nghiên cứu sử dụng bộ dữ liệu và phương pháp xử lý khác với đồ án Olist.

Ngoài ra, GFI-MLP là kiến trúc có cơ chế tương tác đặc trưng chuyên biệt, phức tạp hơn MLP thông thường mà nhóm đang thực hiện.

Do đó, không thể dùng trực tiếp AUC hoặc F1-score của nghiên cứu để kết luận MLP chắc chắn tốt hơn Random Forest trên dữ liệu Olist.

**Khả năng áp dụng vào đồ án**

Nghiên cứu cung cấp cơ sở tham khảo cho việc sử dụng MLP trong bài toán dự đoán nguy cơ giao hàng trễ.

Trong đồ án, Tấn Lên phụ trách huấn luyện MLP, còn Ngọc Lan phụ trách Random Forest. Hai mô hình sử dụng chung dữ liệu, đặc trưng và giao thức chia tập để bảo đảm khả năng so sánh.

Việc mô hình nào phù hợp hơn cần dựa trên kết quả Validation và Test thực tế của nhóm, không dựa trên kết quả từ một nghiên cứu sử dụng bộ dữ liệu khác.

### 2.5.4. Tổng hợp và định hướng áp dụng vào đề tài

**Bảng 2.6. Tổng hợp và so sánh các công trình nghiên cứu liên quan**

| Nghiên cứu | Phương pháp và kết quả chính | Hạn chế | Khả năng áp dụng |
|---|---|---|---|
| Salari và cộng sự (2022) | Dự báo phân phối thời gian giao hàng; chính sách đề xuất cải thiện doanh số khoảng 6,1% trong mô phỏng | Dự báo thời gian giao, không trực tiếp phân loại giao trễ | Tham khảo vai trò của dự báo sớm trong hỗ trợ vận hành |
| Saini và cộng sự (2026) | Random Forest, SHAP và kiểm soát Data Leakage; R² = 0,2719 khi không dùng thông tin hậu nghiệm, tăng lên 0,7589 khi có leakage | Bài toán hồi quy về độ trễ xuất hàng, khác Olist | Kiểm soát đặc trưng theo thời điểm dự báo và tránh rò rỉ dữ liệu |
| Zhang và cộng sự (2026) | GFI-MLP; AUC = 0,8464 và F1-score = 0,8236 | Khác dữ liệu Olist và khác MLP thông thường | Tham khảo việc sử dụng và so sánh mô hình mạng nơ-ron trên dữ liệu bảng |

*Nguồn: Tác giả tổng hợp từ Salari và cộng sự (2022), Saini và cộng sự (2026), Zhang và cộng sự (2026).*

Qua ba nghiên cứu trên, nhóm nhận thấy rằng dự đoán giao hàng trễ không chỉ phụ thuộc vào thuật toán mà còn liên quan đến chất lượng dữ liệu, thời điểm có thông tin và mục tiêu đánh giá.

Nghiên cứu của Salari và cộng sự cho thấy giá trị của dự báo sớm đối với hoạt động logistics. Saini và cộng sự nhấn mạnh nguy cơ rò rỉ dữ liệu khi sử dụng thông tin hậu nghiệm. Trong khi đó, Zhang và cộng sự cho thấy tiềm năng của mô hình mạng nơ-ron trong việc khai thác dữ liệu dạng bảng.

Từ các kết quả nghiên cứu này, nhóm lựa chọn xây dựng bài toán phân loại nguy cơ giao hàng trễ tại thời điểm `order_approved_at` trên bộ dữ liệu Olist.

Ba mô hình được sử dụng trong đồ án gồm Dummy Classifier, Random Forest và MLP. Các mô hình được huấn luyện, tích hợp và đánh giá theo cùng giao thức nhằm bảo đảm khả năng so sánh.

Do dữ liệu có sự mất cân bằng giữa đơn giao trễ và không giao trễ, nhóm sử dụng các chỉ số Average Precision, Precision, Recall, F1-score, False Positive và Top-K để đánh giá.

Bên cạnh đó, nhóm chú trọng kiểm soát rò rỉ thông tin và tách biệt vai trò của Train, Validation và Test.

Những nghiên cứu liên quan cung cấp cơ sở lý thuyết và phương pháp tham khảo, nhưng kết quả cuối cùng của đồ án phải dựa trên thực nghiệm thực tế với bộ dữ liệu Olist.

**Tài liệu tham khảo cho mục 2.5**

[1] Salari, N., Liu, S., & Shen, Z.-J. M. (2022). Real-Time Delivery Time Forecasting and Promising in Online Retailing: When Will Your Package Arrive? *Manufacturing & Service Operations Management, 24*(3), 1421–1436. https://doi.org/10.1287/msom.2022.1081

[2] Saini, D., Singh, H., & Agarwal, B. (2026). Interpretable and leakage-aware prediction of shipment delays in global supply chains: A Random Forest–SHAP workflow with multi-model benchmarking on the DataCo dataset. *Modern Supply Chain Research and Applications, 8*(3), 419–433. https://doi.org/10.1108/MSCRA-04-2026-0035

[3] Zhang, Y., Wang, Y., & Wang, Y. (2026). A Deep Tabular Learning Framework for E-Commerce Delivery Delay Prediction and Cost-Sensitive Operational Risk Mitigation. *Algorithms, 19*(7), 597. https://doi.org/10.3390/a19070597

> Đồng bộ số liệu, tên biến và trích dẫn với phần triển khai / notebook liên quan trước khi tạo PR.

**Cập nhật phân công 2.3–2.4:** Ngọc Lan trực tiếp huấn luyện Random Forest trên Train chung và đánh giá Precision/Recall/F1/AP/FP/Top-K trên Validation. Bổ sung vào các mục 2.3–2.4 thông số RF, bảng Validation, `split_id`, giải thích kết quả và link notebook (chỉ sau khi chạy). Không báo kết quả Test trong Chương 2; bàn giao artifact cho Trúc Chi.
=======
Updated responsibilities for Sections 2.3–2.4: Ngọc Lan directly trains Random Forest on the shared Train set and evaluates Precision/Recall/F1/AP/FP/Top-K on Validation. Add the RF parameters, Validation tables, split_id, interpretation of results, and notebook link to Sections 2.3–2.4 only after execution. Do not report Test results in Chapter 2; hand over the artifacts to Trúc Chi.
>>>>>>> main:reports/chapters/CH02_THEORY.md
