# CH04 MODELING

**Owner:** Trúc Chi  
**Report status:** Draft covering Sections 4.1–4.6.

## Chapter overview

This chapter develops and compares three models for predicting late-delivery risk at order approval (`order_approved_at`). The Dummy Classifier serves as the baseline. Ngọc Lan trains the Random Forest in Notebook 02, and Tấn Lên trains the Multilayer Perceptron (MLP) in Notebook 01. Trúc Chi trains the Dummy Classifier and verifies and integrates the two trained models using the shared data split and feature whitelist.

The experiment starts with 96,456 labeled orders from Chapter 3 and uses a chronological split of 70% Train, 15% Validation, and 15% Test. Label maturity checks retain only orders whose delivery outcomes were known by the relevant cutoff. After filtering, the split contains 64,416 Train orders, 12,551 Validation orders, and 14,469 Test orders.

Model selection uses Average Precision (AP) on Validation. The MLP is selected as the Champion with a Validation AP of **0.065428** and a classification threshold of **0.10**. The Test predictions are then frozen and handed over to Vĩnh Chi for independent evaluation in Chapter 5.

- **4.1 Temporal evaluation protocol** — Define the shared split, cutoff dates, label maturity rules, and feature whitelist.
- **4.2 Dummy Classifier** — Establish the baseline and evaluate it on Validation.
- **4.3 Random Forest** — Verify and integrate the model and Validation predictions from Ngọc Lan.
- **4.4 Multilayer Perceptron** — Review MLP training and verify the files handed over by Tấn Lên.
- **4.5 Model comparison and selection** — Compare Validation metrics, select the Champion and its threshold, and assess Top-K performance.
- **4.6 Frozen Test predictions and handoff** — Export predictions, experiment metadata, and model files for Chapter 5.