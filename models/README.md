# Thư mục mô hình (`models/`) — DataCo Smart Supply Chain

Các tệp `.joblib` được sinh tự động bởi `src/pipeline_dataco.py` và **không commit lên GitHub** (xem `.gitignore`):
- `dummy_truc_chi.joblib` — `DummyClassifier(strategy="prior")`
- `logistic_regression.joblib` — `LogisticRegression(C=5.0, penalty="l2")`
- `ngoc_lan_random_forest.joblib` — `RandomForestClassifier(n_estimators=250, min_samples_leaf=5, class_weight=None)`
- `tan_len_mlp.joblib` — `MLPClassifier(hidden_layer_sizes=(32,), alpha=0.001, early_stopping=True)`
- `champion.joblib` — bản sao của mô hình **Champion** (**Random Forest**, `val_AP = 0,8566`)
