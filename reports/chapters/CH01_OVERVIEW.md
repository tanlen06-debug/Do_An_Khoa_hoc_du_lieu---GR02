# CHAPTER 1. PROJECT OVERVIEW

**Project title:** Order Data Analysis and Late-Delivery Risk Prediction in E-Commerce.  
**Responsible member:** Tấn Lên.

## 1.1. E-Commerce Context and the Late-Delivery Problem

In e-commerce, the purchasing process does not end when customers complete their payment. It also includes order processing, transportation, and delivery. Therefore, delivery service quality is an important component of the online shopping experience.

According to DHL’s *E-Commerce Trends Report 2025*, which surveyed 24,000 online shoppers across 24 markets, 81% of respondents stated that they would abandon a purchase if their preferred delivery option was unavailable [1]. This finding highlights the importance of delivery services in purchasing decisions; it does not represent the percentage of orders delivered late.

Within this project, a late delivery occurs when a customer receives an order after its recorded estimated delivery date. From an operational perspective, identifying orders at risk of delay early may provide additional information for prioritizing checks, monitoring progress, and coordinating corrective actions. However, the effectiveness of these interventions must be evaluated separately during actual deployment.

Order data supports two approaches to this problem. First, historical data analysis helps describe delivery performance and identify differences between groups of orders. Second, predictive models can use information available at a specified time to estimate the late-delivery risk of individual orders.

Based on these considerations, the group selected the project **“Order Data Analysis and Late-Delivery Risk Prediction in E-Commerce.”** The project applies data analysis, data mining, machine learning, and MLP neural networks to develop a workflow covering data processing, model evaluation, and the presentation of results through a dashboard.

## 1.2. Problem Description and Statement

### 1.2.1. Dataset and Unit of Analysis

The project uses the **Brazilian E-Commerce Public Dataset by Olist**, published on Kaggle. According to the dataset provider, it contains approximately 100,000 orders placed across multiple marketplaces in Brazil between 2016 and 2018. It consists of anonymized real-world commercial data, including information about orders, customers, sellers, products, payments, shipping, and reviews [2].

The unit of analysis and prediction is **an individual order**, identified by `order_id`. When integrating tables containing multiple records per order, the data must first be aggregated to the appropriate level, ensuring that the modeling dataset contains one row per order.

### 1.2.2. Prediction Time and Target Variable

The prediction time is defined as:

\[
t_0 = \texttt{order\_approved\_at}
\]

This is the time when an order’s payment is approved. The model only uses information available at this point.

The target variable, `is_late`, indicates whether an order was delivered after its estimated delivery date. Let:

- \(d_{\text{actual}}\): the calendar date extracted from `order_delivered_customer_date`.
- \(d_{\text{estimated}}\): the calendar date extracted from `order_estimated_delivery_date`.

For orders eligible for labeling:

\[
\texttt{is\_late} =
\begin{cases}
1, & d_{\text{actual}} > d_{\text{estimated}} \\
0, & d_{\text{actual}} \leq d_{\text{estimated}}
\end{cases}
\]

Here, `1` indicates a late delivery, while `0` indicates delivery on or before the estimated date.

**The labeling rule compares calendar dates rather than complete timestamps.** Therefore, an order delivered at any time on its estimated delivery date is considered on time.

Labels are assigned only to orders with a `delivered` status and valid approval, actual delivery, and estimated delivery timestamps. Canceled orders, orders not successfully delivered, and orders missing required timestamps remain unlabeled; they are not automatically assigned a label of `0` [3].

### 1.2.3. Model Inputs and Outputs

Under the current experimental configuration, all models use the same five input features [4]:

| Feature | Description |
|---|---|
| `purchase_month_number` | Month in which the order was placed. |
| `purchase_weekday` | Day of the week on which the order was placed. |
| `purchase_hour` | Hour at which the order was placed. |
| `approval_delay_hours` | Time between order placement and payment approval, measured in hours. |
| `customer_state` | The customer’s state in Brazil. |

Other information in the dataset may be used for descriptive analysis or considered for future development. However, it must not automatically be treated as an input to the current predictive models.

In particular, the actual delivery date is used only to construct labels and verify when those labels became available. Information such as the actual carrier handover date, final order status, and post-purchase review scores is excluded from the predictive inputs at `order_approved_at`.

The model outputs include:

- **Late-delivery risk score:** a value between 0 and 1 used to rank orders.
- **Predicted label:** an alert indicating a risk of late delivery, or no alert, determined by comparing the risk score with a threshold selected on the validation set.

### 1.2.4. Problem Statement and Workflow

The problem is formulated as follows:

> For each order at `order_approved_at`, use features available at that time to build a binary classification model that estimates the risk of delivery after the estimated date and supports prioritization for order monitoring.

The project adopts a **retrospective simulation** approach: inputs at the approval time are reconstructed from historical data, and predictions are then compared with actual delivery outcomes recorded later.

```mermaid
flowchart TD
    A["Olist data"] --> B["Validate and aggregate by order"]
    B --> C["Features available at approval"]
    B --> D["Actual delivery outcomes"]
    D --> E["Assign is_late to eligible orders"]
    C --> F["Combine data and split chronologically"]
    E --> F
    F --> G["Train: fit models"]
    G --> H["Validation: select settings and thresholds"]
    H --> I["Test: final evaluation"]
    I --> J["Dashboard and risk ranking"]
```

*Figure 1.1. Overall project workflow. Source: Developed by the group based on the experimental protocol [5].*

Chronological data splitting simulates the use of historical information to predict subsequently placed orders. At the split boundaries, the group also checks whether delivery outcomes were already observed, preventing the use of labels that were not yet available at the simulated time.

## 1.3. Research Objectives and Questions

### 1.3.1. General Objective

The project aims to analyze Olist order data to describe delivery performance and characteristics associated with late deliveries. It also develops and compares models for predicting late-delivery risk at `order_approved_at`. Results are presented through a dashboard to demonstrate how they may support order monitoring and prioritization.

### 1.3.2. Specific Objectives

**First, prepare data for analysis and modeling.** Integrate the source tables, assess data quality, address identified issues, and aggregate records to the order level. Construct the `is_late` label using a consistent rule while checking feature eligibility at the prediction time.

**Second, analyze delivery performance.** Examine the late-delivery rate, the extent of delays, and differences between order groups by time, geographical area, and other relevant attributes. Present the findings through tables and charts to support interpretations based on observational data.

**Third, build and compare models.** Use Dummy Classifier as a baseline and implement Random Forest and an MLP neural network. Evaluate all models using the same data splits, labels, and input feature list.

**Fourth, evaluate the ability to detect and prioritize late deliveries.** Use Precision, Recall, F1-score, Average Precision, confusion matrices, and Top-K metrics. Analyze the trade-offs between correct detection, missed late deliveries, and false alerts when selecting a decision threshold.

**Fifth, develop a demonstration product.** Present analytical indicators and prediction results through a dashboard that supports reviewing orders by risk level. Clarify the conditions of use and limitations of the results.

### 1.3.3. Research Questions

| Code | Research question | Supporting evidence |
|---|---|---|
| **RQ1** | What are the characteristics of late deliveries in the Olist dataset, and how do they differ across order groups? | Descriptive statistics, summary tables, and analytical charts in Chapter 3. |
| **RQ2** | To what extent do the five features available at approval time support late-delivery prediction compared with the baseline model? | Comparisons of Dummy Classifier, Random Forest, and MLP using the same experimental data. |
| **RQ3** | How do Random Forest and MLP differ in their ability to detect and rank late deliveries? | Precision, Recall, F1-score, Average Precision, and Top-K results. |
| **RQ4** | How does the alert threshold affect the number of detected late deliveries, missed late deliveries, and false alerts? | Threshold analysis on the validation set and evaluation of the selected threshold on the test set. |
| **RQ5** | How can analytical and predictive results be presented to support order monitoring and prioritization? | The dashboard and illustrative usage scenarios in Chapter 6. |

These questions are answered using the group’s experimental results. Whether a more complex model performs better must be established through evaluation rather than assumed in advance.

## 1.4. Scope, Contributions, and Limitations

### 1.4.1. Research Scope

| Aspect | Scope |
|---|---|
| Geographical and temporal coverage | E-commerce data from Brazil between 2016 and 2018. |
| Unit of analysis | An individual order identified by `order_id`. |
| Labeled sample | Successfully delivered orders with all timestamps required by the labeling policy. |
| Prediction time | `order_approved_at`. |
| Target variable | `is_late`, determined by comparing the actual and estimated delivery dates. |
| Models | Dummy Classifier, Random Forest, and MLP. |
| Evaluation approach | Retrospective simulation using chronologically separated training, validation, and test sets. |
| Deliverables | Data processing workflow, experimental notebooks, result tables and figures, a report, and a demonstration dashboard. |

Descriptive analysis may examine a broad range of Olist attributes. However, the current predictive modeling scope is limited to the five features presented in Section 1.2.3.

### 1.4.2. Project Contributions

The project aims to provide four practical contributions:

1. **An auditable and reproducible data workflow:** consistent order-level data, labeling rules, feature lists, and handoffs between stages.
2. **An analysis of late-delivery patterns:** descriptions of their distribution and associated characteristics within the Olist dataset.
3. **A consistent model comparison framework:** evaluation of the baseline, Random Forest, and MLP using the same samples and metrics.
4. **A demonstration of how predictions can be used:** presentation of risk scores and order priorities through a dashboard.

The project’s contributions focus on applying and combining methods learned in previous courses to address a real-world data problem. Any improvement achieved by a model is determined from experimental results.

### 1.4.3. Assumptions and Constraints

**Historical data:** fields used in the analysis must represent information appropriate to the prediction time. The estimated delivery date is treated as the promised date used to determine whether delivery was on time or late. The absence of a revision history for this date is an acknowledged limitation.

**Input information:** only features approved in the shared configuration may be used. Information generated after payment approval must not be included as predictive input.

**Labeling:** labels are determined using calendar dates. Orders without sufficient outcome information must not be treated as on-time deliveries.

**Experimental design:** models must use the same orders and data splits. Preprocessing is fitted on the training set. Model configuration, model selection, and alert thresholds are determined using the validation set. The test set is reserved for final evaluation after these decisions have been fixed.

**Label availability:** data used for training or model selection at a particular cutoff must have delivery outcomes recorded before the corresponding cutoff.

### 1.4.4. Research Limitations

**First, limited generalizability.** The dataset covers Brazil between 2016 and 2018. Consequently, the findings do not automatically represent Vietnamese e-commerce or current operating conditions.

**Second, sample selection limitations.** The labeled dataset includes only successfully delivered orders with sufficient information. Evaluation results therefore do not establish performance across all placed orders, including canceled or undelivered orders.

**Third, limited feature coverage.** The five features used in the current models do not fully capture operational factors that may be associated with delays, such as warehouse processing capacity, transportation conditions, and unexpected disruptions.

**Fourth, limitations in interpretation.** Associations identified through observational data or predictive models are insufficient to establish causality. A feature’s association with a prediction does not imply that changing the feature would reduce delivery delays.

**Fifth, limited operational validation.** The project evaluates predictive performance through retrospective simulation and a demonstration dashboard. No live operational experiment has been conducted to establish whether the system reduces late deliveries, lowers costs, or improves customer satisfaction.

## Chapter References

[1] DHL Group. (2025). [*DHL’s E-Commerce Trends Report 2025: AI and social media reshaping online shopping*](https://group.dhl.com/en/media-relations/press-releases/2025/dhl-e-commerce-trends-report-2025.html).

[2] Olist. [*Brazilian E-Commerce Public Dataset by Olist*](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce). Kaggle.

[3] GR02 Group. [*Late-Delivery Labeling Policy*](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/main/docs/label_policy.md).

[4] GR02 Group. [*Shared Experimental Protocol Source Code — src/experiment.py*](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/main/src/experiment.py).

[5] GR02 Group. [*Experimental Protocol and Model Training Responsibilities*](https://github.com/tanlen06-debug/Do_An_Khoa_hoc_du_lieu---GR02/blob/main/docs/EXPERIMENT_PROTOCOL.md).

---

> **Cross-chapter assignment note:** Tấn Lên is also responsible for implementing the MLP training code in Notebook 01 and handing off the results for Section 4.4 of Chapter 4, which is written by Trúc Chi. The MLP implementation and results are presented in the corresponding chapter. Chapter 1 retains its role of introducing the research context, problem, objectives, and scope.