# CHAPTER 3. DATA AND PROCESSING METHODS
Author: Lam Linh ? Group 02

## 3.1. Data sources and structure
The team uses nine CSV files from the Brazilian E-Commerce Public Dataset by Olist [1]. The data describe orders in Brazil from 2016?2018. The Kaggle page publishes the CC BY-NC-SA 4.0 license. The team preserves the original data and stores a SHA256 checksum for each file for version reconciliation.

Download the Olist dataset from Kaggle [1] and extract the nine CSV files into `data/raw/`. If Git LFS is configured, the files may be available on `main`. See the [data download guide](../../data/README.md).

**Table 3.1. Size and quality of the raw data**
*Source: Team analysis of the nine Olist CSV files [1].*

![Figure 3.1. Relationship diagram for the nine Olist tables](../figures/ch03_erd.png)
*Figure 3.1. ERD prepared by Lam Linh using draw.io. See the [diagram file](../diagrams/ERD.drawio).*

The `orders` table is central. Olist assigns a separate `customer_id` to each order, so the relationship through `customer_id` is one-to-one. A customer may place multiple orders and is identified by `customer_unique_id`. The `items` and `payments` tables may contain multiple rows per order. The team verifies `review_id` and `order_id` joins in the reviews table. Geolocation has multiple rows per ZIP prefix, so the team uses one representative coordinate row for lookups.

## 3.2. Integration and cleaning
The team normalizes strings, ZIP codes, dates, and numbers, then verifies keys and flags anomalous values. Missing delivery dates are preserved for sample-selection rules. Missing review comments are retained because review scores remain useful for post-delivery analysis.

**Table 3.2. Main data-cleaning issues**
*Source: Team analysis of Olist [1]. Details appear in the [Chapter 3 Appendix](CH03_APPENDIX.md).*

The team joins items with products and sellers, then aggregates by `order_id`. Payments are aggregated separately. The two aggregate tables are joined to `orders`. There are 99.441 rows before and after the joins, and each `order_id` appears exactly once. Product value, shipping cost, payment amount, and item count reconcile correctly.

## 3.3. Labels and sample selection
For a `delivered` order with approval time, actual delivery date, and estimated delivery date, `is_late` is 1 when actual delivery is later than estimated delivery. Delivery on the estimated date is considered on time. Orders outside these conditions are excluded from the labeled set.

**Table 3.3. Orders excluded at each step**
*Source: Team analysis of the Olist order table [1]. Reasons are applied in table order.*

![Figure 3.2. Sample-selection flow](../figures/ch03_label_flow.png)

## 3.4. Exploratory data analysis
The rates below are calculated across 96.456 labeled delivered orders. The team interprets each rate together with the associated sample size.

### By month

![Figure 3.3. By month](../figures/ch03_monthly.png)

*Figure 3.3. By month. Source: Team analysis of Olist [1].*


### Customer state

![Figure 3.4. Customer state](../figures/ch03_customer_states.png)

*Figure 3.4. Customer state. Source: Team analysis of Olist [1].*


### Seller state

![Figure 3.5. Seller state](../figures/ch03_seller_region.png)

*Figure 3.5. Seller state. Source: Team analysis of Olist [1].*


### Product catalog

![Figure 3.6. Product catalog](../figures/ch03_product_category.png)

*Figure 3.6. Product catalog. Source: Team analysis of Olist [1].*


### Product value in the order

![Figure 3.7. Product value in the order](../figures/ch03_order_value_group.png)

*Figure 3.7. Product value in the order. Source: Team analysis of Olist [1].*


### Distribution of product prices and shipping fees

![Figure 3.8. Distribution of product prices and shipping fees](../figures/ch03_price_freight_distribution.png)

*Figure 3.8. Distribution of product prices and shipping fees. Source: Team analysis of Olist [1].*


### Average volume by item

![Figure 3.9. Average volume by item](../figures/ch03_weight_group.png)

*Figure 3.9. Average volume by item. Source: Team analysis of Olist [1].*

### Four findings relevant to Chapter 4
1. The late-delivery class represents **{display_percent(n_late / n_labeled)}**. Dummy is the reference baseline. Chapter 4 tracks AP, Precision, and Recall to evaluate the ability to identify late orders.
2. Among months with at least 1,000 orders, {peak['purchase_month']} has the highest late-order rate at **{display_percent(peak['late_rate'])}**, while {low['purchase_month']} has **{display_percent(low['late_rate'])}**. This variation supports time-based model evaluation rather than random splitting alone.
3. The late-order rate among customers in SP is **{display_percent(by_customer_state.loc['SP', 'late_rate'])}**, compared with **{display_percent(by_customer_state.loc['RJ', 'late_rate'])}** in RJ. Customer state is known at approval time and is included in the baseline feature set.
4. Price and seller groups show descriptive differences in late-order rates. The team uses these findings to formulate error-analysis questions. Using them as Chapter 4 inputs requires verification that the information is available at approval time.

## 3.5. Features and information-leakage control
The forecast is made at `order_approved_at`. The order-level table has {model_data.shape[1]} columns for training, splitting, and reconciliation. Chapter 4 uses exactly the five input columns listed below.

**Table 3.4. Five features available at approval time**
*Source: Team construction from the Olist `orders` and `customers` tables [1].*

| Column group | Purpose |
|---|---|
| Label | `is_late` is the target variable `y`. |
| Keys, timestamps, and QA flags | Used for reconciliation and split verification. The actual delivery date is post-outcome and is used only to verify that the label was formed before the cutoff. |
| Post-outcome information | Final status, carrier delivery date, and review information support label creation, sample selection, or retrospective reconciliation. |
| EDA-only or not yet verifiable at approval | Price, fees, item count, seller and product attributes, payments, and estimated delivery date. |

See the complete column roles in [Chapter 3 Appendix](CH03_APPENDIX.md). Notebook 04 reads `orders_model_ready.csv` to split the data and builds `X` from the feature list below. The imputer, encoder, and scaler are fitted on Train.

### Chapter conclusion
The team integrated nine Olist tables and obtained {display_number(n_labeled)} labeled orders, including {display_number(n_late)} late deliveries ({display_percent(n_late / n_labeled)}). The QA tables support tracing changes made during cleaning. The results describe the labeled delivered-order population in Brazil for 2016?2018. Late-order rates and timestamp quality should be rechecked before expanding the application scope.

## References
[1] Olist. *Brazilian E-Commerce Public Dataset by Olist*. Kaggle. https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce (accessed November 13, 2026).
