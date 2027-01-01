# Phụ lục · Tái lập, tài liệu tham khảo và minh bạch quy trình

## A. Bản đồ Artifact và khả năng tái lập
- **Nguồn dữ liệu thô (`data/raw/` — không commit lên GitHub):**
  - `DataCoSupplyChainDataset.csv` (`180.519` dòng × `53` cột, `latin1`)
  - `DescriptionDataCoSupplyChain.csv` (từ điển dữ liệu)
- **Mã nguồn chính (`src/`):**
  - [`src/contracts.py`](../../src/contracts.py) — kiểm tra tính duy nhất của `order_id`.
  - [`src/labels.py`](../../src/labels.py) — chính sách nhãn `make_dataco_late_label` (loại `CANCELED`/`SUSPECTED_FRAUD`).
  - [`src/experiment.py`](../../src/experiment.py) — Temporal Split + Label Maturity, bộ chỉ số đầy đủ, `calibration_bins`/ECE, Top-K/Lift.
  - [`src/pipeline_dataco.py`](../../src/pipeline_dataco.py) — pipeline tự động Ch3 → Ch4 → Ch5 + sinh bảng & biểu đồ.
- **Bảng số liệu kiểm chứng (`reports/tables/`):** `model_metrics.csv`, `model_metrics_t050.csv`, `model_metrics_mcc.csv`, `model_metrics_val.csv`, `test_bootstrap_ci.csv`, `calibration_metrics.csv`, `calibration_bins.csv`, `bayes_limit.csv`, `ablation_metrics.csv`, `topk_analysis.csv`, `error_analysis_segments.csv`, `lecturer_review_comparison.csv`, `lecturer_review_bootstrap.csv`, `test_certainty_breakdown.csv`, `feature_registry.csv`, `rf_feature_importance.csv`, `lr_coefficients.csv`, `validation_tuning_log.csv`, `temporal_shift_summary.csv`, `eda_*.csv`.
- **Fingerprint khóa thực nghiệm:**
  - `protocol`: `gr02-dataco-temporal-v1`
  - `split_id`: `5fecbc70414ee4d77635`
  - `orders_model_ready.csv SHA256`: `a8eb420365164de03b9e0ee0114a70b1a33c31cb6fcf11c0585782c71ce9a460`

## B. Tài liệu tham khảo
1. Constante, F., Silva, F., & Pereira, A. (2019). *DataCo Smart Supply Chain for Big Data Analysis* (Version 5). Mendeley Data. DOI: `10.17632/8gx2fvg2k6.5`.
2. Kaggle Mirror: https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis
3. Pedregosa, F. et al. (2011). *Scikit-learn: Machine Learning in Python*. JMLR 12, 2825–2830 (v1.7.2).
4. Chicco, D., & Jurman, G. (2020). *The advantages of the Matthews correlation coefficient (MCC) over F1 score and accuracy in binary classification evaluation*. BMC Genomics, 21(1), 6.
5. Guo, C., Pleiss, G., Sun, Y., & Weinberger, K. Q. (2017). *On Calibration of Modern Neural Networks*. ICML.
6. Saito, T., & Rehmsmeier, M. (2015). *The Precision-Recall Plot Is More Informative than the ROC Plot When Evaluating Binary Classifiers on Imbalanced Datasets*. PLOS ONE.
7. Deisenroth, M. P., Faisal, A. A., & Ong, C. S. (2020). *Mathematics for Machine Learning*. Cambridge University Press.
8. Streamlit Documentation: https://docs.streamlit.io/

## C. Công bố sử dụng công cụ AI minh bạch
Nhóm sử dụng trợ lý AI để hỗ trợ rà soát dữ liệu, tái cấu trúc pipeline Python, viết kiểm thử tự động, biên tập trình bày báo cáo Markdown và giao diện demo Streamlit. Toàn bộ số liệu trong báo cáo được sinh trực tiếp từ lần chạy thực nghiệm `src/pipeline_dataco.py` trên file `DataCoSupplyChainDataset.csv` thật và được đối chiếu chéo qua các bảng CSV trong `reports/tables/`.
