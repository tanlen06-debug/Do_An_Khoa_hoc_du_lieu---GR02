# CH05 RESULTS – Results, Evaluation, and Discussion

**Owner:** Vĩnh Chi  
**Status:** Chapter 5 experimental results have been compiled and require a final check against the notebook and handoff files before opening a pull request.

## 5.1 Results on the Test Set

- **Objective:** Verify and compare the Dummy Classifier, Random Forest (RF), and Multilayer Perceptron (MLP) on the same frozen Test set of **14,469 orders**, including **619 late deliveries (4.28%)**.
- **Method:** Verify the `split_id`, labels, and `order_id` sequence. Load the trained models and recompute probabilities with `predict_proba(X_test)`. Use the thresholds fixed on Validation. Test is reserved for evaluation after model training and threshold selection. **MLP was selected as the Champion based on Validation AP** (MLP **0.065428**, RF **0.064839**) with a threshold of **0.10**.
- **Evidence:** `reports/tables/model_metrics.csv`, Figure 5.3 (metrics table), Figure 5.4 (confusion matrices), Figure 5.5 (Precision–Recall curves), and code cells 3, 5, and 7–9 in the Chapter 5 notebook.

| Model | Test AP | Precision | Recall | F1 | TP | FP | FN | TN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Dummy | 0.042781 | 0 | 0 | 0 | 0 | 0 | 619 | 13,850 |
| RF | **0.046804** | **0.050000** | **0.229402** | **0.082105** | 142 | 2,698 | 477 | 11,152 |
| MLP | 0.039463 | 0.036244 | 0.213247 | 0.061957 | 132 | 3,510 | 487 | 10,340 |

**Interpretation:** RF scored higher than MLP on all four reported Test metrics. The Champion selection was based on Validation, where MLP had the higher AP. On Test, MLP missed **487** late deliveries and generated **3,510** false alerts, indicating limited effectiveness in detecting late orders.

## 5.2 Error Analysis by Segment

- **Objective:** Identify segments in which the **MLP Champion** frequently misses late deliveries (FN) or generates false alerts (FP).
- **Method:** Join predictions with order features by `order_id`. Calculate TP, FP, FN, TN, FPR, and FNR by `customer_state`, order value group (`order_value_group`, derived from `total_price`), weight group (`weight_group`, derived from `avg_weight_g`), and seller group (`seller_group`, derived from `seller_count`).
- **Evidence:** `reports/tables/error_analysis_segments.csv`, Figures 5.8–5.11, and code cell 12.
- **Key findings:** **São Paulo (SP)** recorded **371 false negatives**, accounting for **76.18%** of all MLP false negatives. The order value group **above BRL 149** recorded **1,004 false positives**, with an FPR of **29.23%**. FNR across the four weight groups ranged from **74.83% to 82.43%**. The multiple-seller group contained **242 orders**, all delivered on time, so Recall and FNR were undefined.

**Interpretation:** Errors were unevenly distributed across segments. These descriptive statistics show where errors occurred and leave their causes unresolved.

## 5.3 Operational Implications

- **Objective:** Assess how well the models prioritize orders with the highest predicted risk of late delivery when review capacity is limited.
- **Method:** Rank orders by predicted probability for RF, MLP, and Dummy. Evaluate **Top-K** at **K = 50, 100, 200, and 500** using Precision@K, Recall@K, and Lift@K.
- **Evidence:** `reports/tables/topk_analysis.csv`, Figures 5.12–5.13, and code cell 15.

| K | RF TP | MLP TP | Dummy TP | MLP Precision@K | MLP Recall@K |
|---:|---:|---:|---:|---:|---:|
| 50 | 4 | 4 | 0 | 8.0% | 0.65% |
| 100 | 7 | 6 | 2 | 6.0% | 0.97% |
| 200 | 14 | 9 | 2 | 4.5% | 1.45% |
| 500 | 24 | **26** | 4 | 5.2% | 4.20% |

**Interpretation:** RF identified more late deliveries at K = 100 and K = 200. MLP identified more at K = 500. MLP's Top-500 included **474 false positives** and captured only **26 of 619** late deliveries. The ranking is therefore most useful for **supporting review prioritization**, with the operational review process still needed.

## 5.4 Discussion of Limitations

- **Data:** The classes are imbalanced, with late deliveries accounting for only **4.28%** of Test orders. The Olist dataset contains historical records from Brazil covering **2016–2018**.
- **Models:** Test AP was low. MLP was selected as the Champion on Validation, while RF performed better on Test. MLP generated many false positives and false negatives.
- **Features and segmentation:** The models use only features available at `order_approved_at`. Performance varies by segment, and the causes of these errors remain undetermined.
- **Operations:** The Top-K evaluation excludes review costs, losses from late delivery, and the effects of real-world interventions. Operational effectiveness remains unverified.

**Summary:** Chapter 5 independently verified the Test results and assessed how the models could support order-review prioritization. These limitations inform the **conclusions and future work in Section 6.3**, where the discussion continues.

---

**Reference materials:** The Chapter 5 Word report, the `05_VINH_CHI_chuong_5.ipynb` notebook, and the CSV tables and figures cited above. Obvious typographical and numerical errors in the Word report were corrected using the results tables in that report.

**Responsibilities:** Vĩnh Chi performed the independent verification. Ngọc Lan was responsible for RF, Tấn Lên for MLP, and Trúc Chi for Dummy. Test was used exclusively to evaluate the trained models at the thresholds fixed on Validation.