# APPENDIX CHAPTER 3. DATA AND SCHEMA CHECKS
Back to [Chapter 3](CH03_DATA.md).

## A. Quality checks for the nine tables
**Table PL3.1. Rows, missing cells, and QA flags before and after processing**
*Source: Team analysis of the nine Olist CSV files [1]. Missing cells after processing are calculated across the original columns.*

**Table PL3.2. Foreign-key checks**
**Table PL3.3. Reconciliation after aggregation to order level**

[View the cleaning log](../tables/cleaning_log.csv) ? [Check join keys](../tables/join_audit.csv) ? [Review cardinality reconciliation](../tables/cardinality_audit.csv) ? [View raw-column profiles](../tables/raw_column_profile.csv) ? [View the data dictionary](../tables/data_dictionary.csv)

### Data integration flow
```mermaid
flowchart LR
    O[Orders and customers] --> B[Order-level table]
    I[Items, products and sellers] --> A[Item aggregation by order]
    P[Payments] --> T[Payment aggregation by order]
    B --> L[Sample selection and label creation]
```

The team aggregates items and payments separately before joining. For example, an order with three item rows and two payment rows can become six rows if joined directly by `order_id`. After aggregation, each table contributes at most one row per order. Geolocation by ZIP, category translation, and reviews are processed as lookup or analysis tables.

**Table PL3.4. Orders at each integration step**

[Price, fee, and weight statistics](../tables/eda_numeric_overview.csv)

## B. Role of 37 order-level data columns
**Table PL3.5. Column directory in `orders_model_ready.csv`**
*Source: Team construction from Olist [1]. The ?Used in X? column has five values marked ?Yes?.*

[CSV schema](../tables/model_data_schema.csv) ? [Feature registry](../tables/feature_registry.csv) ? [SHA256 of raw data](../tables/source_manifest.csv) ? [Output validation](../tables/final_validation.csv)

[1] Olist. *Brazilian E-Commerce Public Dataset by Olist*. Kaggle. https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce (accessed November 13, 2026).
