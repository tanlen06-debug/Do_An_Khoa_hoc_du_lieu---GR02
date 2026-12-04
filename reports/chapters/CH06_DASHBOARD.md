# Chapter 6. Dashboard, Testing, and Conclusions

**Owner** Tấn Lên. **Status as of November 28, 2026** The dashboard passed the retrospective demonstration tests listed in Table 6.1.

## 6.1 Streamlit Dashboard Design

The dashboard supports Olist order analysis and prioritizes orders for review based on their predicted risk of late delivery at order approval (`order_approved_at`). The **Historical Analysis (EDA)** tab shows the number of labeled orders, the number of late deliveries, the late-delivery rate, and charts by month, customer state, and order value group. Users can filter by month and state. State-level late-delivery rates are displayed for states with at least 30 orders in the filtered data.

The **Prediction & Top-K** tab loads the trained model and verifies the data split ID (`split_id`), the dataset's SHA-256 hash, and the list of five features against the handoff metadata. It accepts orders from the frozen Test set or from a CSV containing `order_id` and all five feature columns. Orders are ranked by descending risk score. Users select how many orders to review with the K slider and can download the results as a CSV. The alert threshold is the value fixed on Validation. Chapter 5 computes Test metrics offline. [Dashboard source code](../../app/app.py)

## 6.2 Testing and Usage Instructions

From the project root, install the dependencies and prepare the dataset, metadata, and model according to the team's instructions. Run `python -m streamlit run app/app.py` and open the local URL displayed by Streamlit. [Setup instructions and required input files](../../app/README.md)

**Table 6.1. Dashboard test results using the handoff data and model**

| Test | Observed result | Status |
| --- | --- | --- |
| Startup, EDA display, and filtering | EDA displayed 96,456 labeled orders, including 6,534 late deliveries (6.77%). Filtering for SP in the first three months of 2018 returned 8,578 orders, including 575 late deliveries (6.70%). | Pass |
| Model loading and Test ranking | The dashboard verified the MLP model with `split_id` `72c64fdd7b6de725a531` and a threshold of 0.10. It scored 14,469 orders. Changing K from 100 to 50 returned exactly the 50 highest-ranked orders. | Pass |
| CSV export | The Streamlit server provided downloads of the monthly EDA table and the Top-100 list. The Top-100 CSV contained `rank`, `order_id`, `risk_probability`, and `warning`. | Pass |
| Feature CSV upload | The dashboard scored a valid CSV. Adding a label column produced identical scores because the dashboard ignored that column. Missing required columns, nonnumeric values, and negative approval delays produced error messages. | Pass |
| Missing model file | With `champion.joblib` temporarily unavailable, the EDA tab still displayed its results and the prediction tab reported the missing model. | Pass |
| Blank customer state | The model's missing-value imputer handled `customer_state` cells that were empty or contained only whitespace. The dashboard scored and ranked all three orders in the test file. | Pass |

The results come from a local Streamlit session and interactive tests run with `AppTest` on November 28, 2026. After the team fixed how blank customer states were handled, both Cell 3 and Cell 4 ran successfully in Jupyter. All 19 automated project tests passed. [Chapter 6 notebook](../../notebooks/01_TAN_LEN_chuong_1_6.ipynb) · [Dashboard tests](../../tests/test_dashboard_utils.py)

## 6.3 Conclusions and Future Work

The project produced a prototype for historical analysis and for prioritizing orders for review at approval time. According to `experiment_metadata.json` for the model files used in this run, Tấn Lên's MLP was selected because it achieved the highest Average Precision (AP) on Validation, at 0.065428, compared with 0.064839 for Random Forest. The dashboard uses the frozen MLP with an alert threshold of 0.10. The Validation and Test metrics in this section were verified by rerunning the trained models on the same data split. [Experiment protocol](../../docs/EXPERIMENT_PROTOCOL.md)

On the chronological Test set of **14,469 orders, including 619 late deliveries (4.28%)**, Random Forest achieved an AP of 0.046804, Dummy achieved 0.042781, and MLP achieved 0.039463. The model ranking by AP therefore changed between Validation and Test. At a threshold of 0.10, MLP generated 3,642 alerts, covering **132 late deliveries and 3,510 on-time deliveries**, for a Precision of 3.62% and a Recall of 21.32%. At this threshold, the model missed 487 late deliveries. [Test metrics table](../tables/model_metrics.csv)

With the review budget limited to the **Top-100**, MLP ranked 6 late deliveries and 94 on-time deliveries for review. Late deliveries made up 6.00% of the list, or 1.40 times the Test baseline rate. The list covered only 0.97% of all late deliveries. This result illustrates how ranking can prioritize reviews and shows the limited coverage when review capacity is constrained. [Top-K analysis table](../tables/topk_analysis.csv)

The dashboard passed the tests required for a retrospective demonstration. The false-alert rate, limited coverage, and sample restricted to labeled delivered orders in Brazil from 2016 to 2018 limit its applicability to real-world operations. Future work includes evaluating the model on newer logistics data, checking the calibration of risk scores, and measuring the effectiveness of interventions in relation to review costs.

**Reconciliation before finalizing the consolidated report.** The saved result in the Chapter 4 notebook selects Random Forest with a Validation AP of 0.067137. The files used for dashboard acceptance testing identify MLP as the selected model. The Chapter 5 notebook commentary reports 136 true positives for Random Forest on Test. Recomputing the results with the models used in this run gives 142 true positives, matching the CSV table. The chapters need to use the same model files and results before the consolidated report is finalized. [Chapter 4 notebook](../../notebooks/04_TRUC_CHI_chuong_4.ipynb) · [Chapter 5 notebook](../../notebooks/05_VINH_CHI_chuong_5.ipynb)