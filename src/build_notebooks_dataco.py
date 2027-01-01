"""Sinh đồng bộ 6 notebook GR02 chuẩn DataCo Smart Supply Chain (nbformat=4, clean outputs)."""
from __future__ import annotations

import json
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NB_DIR = ROOT / "notebooks"


def md_cell(text: str, role: str | None = None) -> dict:
    meta = {"gr02_role": role} if role else {}
    return {
        "cell_type": "markdown",
        "id": uuid.uuid4().hex[:8],
        "metadata": meta,
        "source": text.splitlines(keepends=True),
    }


def code_cell(code: str, role: str | None = None) -> dict:
    meta = {"gr02_role": role} if role else {}
    return {
        "cell_type": "code",
        "execution_count": None,
        "id": uuid.uuid4().hex[:8],
        "metadata": meta,
        "outputs": [],
        "source": code.splitlines(keepends=True),
    }


def save_nb(filename: str, cells: list[dict]) -> None:
    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.11"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    (NB_DIR / filename).write_text(json.dumps(nb, indent=2, ensure_ascii=False), encoding="utf-8")


def main() -> None:
    NB_DIR.mkdir(parents=True, exist_ok=True)

    # 01: Tấn Lên — Ch1, Ch6 & MLP
    save_nb("01_TAN_LEN_chuong_1_6.ipynb", [
        md_cell("# 01 · Tấn Lên — Chương 1, Chương 6 & Huấn luyện MLP (DataCo)\n\nBộ dữ liệu: **DataCo Smart Supply Chain** (01/2015–01/2018), mốc dự báo `t0 = order date (DateOrders)`."),
        code_cell("import json\nfrom pathlib import Path\nimport pandas as pd\n\nROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\nmeta = json.loads((ROOT / 'data' / 'processed' / 'experiment_metadata.json').read_text(encoding='utf-8'))\nprint('Champion:', meta['champion'].upper(), '| split_id:', meta['split_id'])\nprint('MLP best_params:', meta['best_params']['mlp'])\n"),
        md_cell("## Đường cong hội tụ & kết quả MLP trên Validation / Frozen Test"),
        code_cell("loss_df = pd.read_csv(ROOT / 'reports' / 'tables' / 'mlp_loss_curve.csv')\nprint(loss_df.tail())\nmetrics = pd.read_csv(ROOT / 'reports' / 'tables' / 'model_metrics_mcc.csv')\nprint(metrics.loc[metrics['model'] == 'mlp'])\n"),
        md_cell("## Kiểm tra cấu trúc bảng tổng hợp cho Dashboard Streamlit\nChạy `streamlit run app/app.py` tại thư mục gốc để mở ứng dụng demo 4 tab tiếng Việt."),
    ])

    # 02: Ngọc Lan — Ch2 lý thuyết Toán–ML & Random Forest
    save_nb("02_NGOC_LAN_chuong_2.ipynb", [
        md_cell("# 02 · Ngọc Lan — Chương 2: Lý thuyết Toán–ML & Random Forest (DataCo)\n\nBao gồm Gini impurity, xác suất hậu nghiệm ensemble, chỉ số ROC-AUC, AP, Log-Loss, Brier Score, ECE, MCC và Top-K."),
        code_cell("from pathlib import Path\nimport pandas as pd\n\nROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\ntuning = pd.read_csv(ROOT / 'reports' / 'tables' / 'validation_tuning_log.csv')\nprint(tuning.loc[tuning['model'] == 'rf', ['params', 'ROC_AUC', 'AP', 'log_loss', 'brier_score']].to_string(index=False))\n"),
        md_cell("## Top 15 đặc trưng quan trọng của Random Forest & Hệ số hồi quy Logistic Regression"),
        code_cell("rf_imp = pd.read_csv(ROOT / 'reports' / 'tables' / 'rf_feature_importance.csv').head(15)\nlr_coef = pd.read_csv(ROOT / 'reports' / 'tables' / 'lr_coefficients.csv').head(15)\nprint('--- Random Forest ---')\nprint(rf_imp.to_string(index=False))\nprint('\\n--- Logistic Regression ---')\nprint(lr_coef.to_string(index=False))\n"),
    ])

    # 03: Lam Linh — Ch3 dữ liệu DataCo, làm sạch, nhãn, EDA & leakage audit
    save_nb("03_LAM_LINH_chuong_3.ipynb", [
        md_cell("# 03 · Lam Linh — Chương 3: Dữ liệu DataCo, EDA & Leakage Audit\n\nKiểm tra 180.519 dòng → 65.752 `Order Id` duy nhất → loại 2.855 đơn `CANCELED`/`SUSPECTED_FRAUD` → **62.897 đơn hợp lệ**."),
        code_cell("from pathlib import Path\nimport pandas as pd\n\nROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\nprint('--- Cleaning Summary ---')\nprint(pd.read_csv(ROOT / 'reports' / 'tables' / 'cleaning_summary.csv').to_string(index=False))\nprint('\\n--- Order Consistency Audit (phải bằng 0) ---')\nprint(pd.read_csv(ROOT / 'reports' / 'tables' / 'order_consistency_audit.csv').to_string(index=False))\n"),
        md_cell("## Phát hiện cốt lõi: Tương tác `Shipping Mode × mốc giờ 12:00`"),
        code_cell("print(pd.read_csv(ROOT / 'reports' / 'tables' / 'eda_sla_cutoff.csv').to_string(index=False))\nprint('\\n--- Feature Registry (Leakage Audit) ---')\nprint(pd.read_csv(ROOT / 'reports' / 'tables' / 'feature_registry.csv')[['field', 'availability_time', 'decision']].to_string(index=False))\n"),
    ])

    # 04: Trúc Chi — Ch4 Temporal Split, Dummy, tích hợp 4 mô hình & chọn Champion
    save_nb("04_TRUC_CHI_chuong_4.ipynb", [
        md_cell("# 04 · Trúc Chi — Chương 4: Temporal Split, 4 mô hình & Chọn Champion (Validation)\n\nChốt `split_id = 5fecbc70414ee4d77635`, huấn luyện `Dummy` + `Logistic Regression` + `Random Forest` + `MLP` trên cùng Train/Validation."),
        code_cell("import json\nfrom pathlib import Path\nimport pandas as pd\n\nROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\nsplit_meta = json.loads((ROOT / 'data' / 'processed' / 'split_metadata.json').read_text(encoding='utf-8'))\nprint(json.dumps(split_meta, indent=2, ensure_ascii=False))\n"),
        md_cell("## Bảng so sánh 4 mô hình trên Validation (chốt Champion & ngưỡng)"),
        code_cell("val_m = pd.read_csv(ROOT / 'reports' / 'tables' / 'model_metrics_val.csv')\nprint(val_m[['model', 'ROC_AUC', 'AP', 'log_loss', 'brier_score', 'ECE', 'threshold', 'f1', 'threshold_mcc', 'mcc_at_opt_mcc']].round(4).to_string(index=False))\n"),
    ])

    # 05: Vĩnh Chi — Ch5 Đánh giá độc lập Frozen Test, Calibration, Top-K & Error Analysis
    save_nb("05_VINH_CHI_chuong_5.ipynb", [
        md_cell("# 05 · Vĩnh Chi — Chương 5: Đánh giá độc lập trên Frozen Test (n = 9.435)\n\nĐầy đủ chỉ số: ROC-AUC, AP, Log-Loss, Brier Score, ECE, Precision, Recall, F1, Balanced Accuracy, MCC, Bootstrap 95% CI, Bayes Limit, Ablation, Top-K & phân tích lỗi."),
        code_cell("from pathlib import Path\nimport pandas as pd\n\nROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\nprint('--- Frozen Test (ngưỡng F1-opt từ Validation) ---')\nprint(pd.read_csv(ROOT / 'reports' / 'tables' / 'model_metrics.csv')[['model','threshold_val','ROC_AUC','AP','log_loss','brier_score','ECE','accuracy','balanced_accuracy','f1','mcc']].round(4).to_string(index=False))\nprint('\\n--- Frozen Test (ngưỡng MCC-opt từ Validation) ---')\nprint(pd.read_csv(ROOT / 'reports' / 'tables' / 'model_metrics_mcc.csv')[['model','threshold_val_mcc','accuracy','balanced_accuracy','precision','recall','specificity','f1','mcc']].round(4).to_string(index=False))\nprint('\\n--- Bayes Limit ---')\nprint(pd.read_csv(ROOT / 'reports' / 'tables' / 'bayes_limit.csv')[['label','ROC_AUC','AP','log_loss','brier_score','accuracy','f1','mcc']].round(4).to_string(index=False))\n"),
        md_cell("## Ablation Study, Bootstrap 95% CI, Top-K và Phân tích lỗi theo nhóm"),
        code_cell("print('--- Ablation Study (τ=0.50) ---')\nprint(pd.read_csv(ROOT / 'reports' / 'tables' / 'ablation_metrics.csv')[['experiment','ROC_AUC','AP','log_loss','brier_score','accuracy','mcc']].round(4).to_string(index=False))\nprint('\\n--- Top-K Analysis (RF) ---')\ntk = pd.read_csv(ROOT / 'reports' / 'tables' / 'topk_analysis.csv')\nprint(tk.loc[tk['model'] == 'rf', ['k_label','K','TP_at_K','FP_at_K','Precision_at_K','Recall_at_K','Lift_at_K']].round(4).to_string(index=False))\nprint('\\n--- Error Analysis (RF) ---')\nprint(pd.read_csv(ROOT / 'reports' / 'tables' / 'error_analysis_segments.csv').round(4).to_string(index=False))\n"),
    ])

    # 06: FINAL integration notebook
    save_nb("06_FINAL_tong_hop_do_an.ipynb", [
        md_cell("# 06 · FINAL — Tổng hợp toàn bộ Đồ án thực tế KHDL (GR02 · DataCo)\n\n"
                "**WHAT / WHY / WHERE / WHEN / HOW / AI WORKFLOW**\n\n"
                "- **WHAT:** Phân tích đơn hàng & dự đoán nguy cơ giao hàng trễ tại thời điểm đặt đơn (`t0`).\n"
                "- **WHY:** Thay thế Olist cũ (4,28% trễ, RF AP=0,0468) bằng **DataCo Smart Supply Chain** (57,31% trễ, 17 đặc trưng sạch, RF AP=0,8561, ROC-AUC=0,7735, MCC=0,5047).\n"
                "- **WHERE:** [Kaggle DataCo](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis) · Mendeley DOI `10.17632/8gx2fvg2k6.5`.\n"
                "- **WHEN:** 01/2015–01/2018 · Temporal Split 70/15/15 có Label Maturity (`split_id = 5fecbc70414ee4d77635`).\n"
                "- **HOW:** `src/pipeline_dataco.py` chạy tái lập Ch3 → Ch4 → Ch5 với 4 mô hình (`Dummy`, `LogisticRegression`, `RandomForestClassifier`, `MLPClassifier`) và scikit-learn.\n"
                "- **AI WORKFLOW:** Trợ lý AI hỗ trợ kiểm toán code, tái cấu trúc pipeline, kiểm thử `pytest` và biên tập báo cáo; toàn bộ số liệu được đối soát trực tiếp từ `reports/tables/*.csv`."),
        code_cell("from pathlib import Path\nimport json\nimport pandas as pd\n\nROOT = Path.cwd().parent if Path.cwd().name == 'notebooks' else Path.cwd()\nprint('=== KIỂM CHỨNG ĐỒNG BỘ DỮ LIỆU & MÔ HÌNH ===')\nmeta = json.loads((ROOT / 'data' / 'processed' / 'experiment_metadata.json').read_text(encoding='utf-8'))\nsplit_meta = json.loads((ROOT / 'data' / 'processed' / 'split_metadata.json').read_text(encoding='utf-8'))\nassert meta['split_id'] == split_meta['split_id']\nprint('OK split_id:', meta['split_id'], '| champion:', meta['champion'].upper())\n"),
        md_cell("## Tóm tắt kết quả Frozen Test — 4 mô hình & Bayes Limit"),
        code_cell("m_mcc = pd.read_csv(ROOT / 'reports' / 'tables' / 'model_metrics_mcc.csv')\nprint(m_mcc[['label','ROC_AUC','AP','log_loss','brier_score','ECE','threshold_val_mcc','accuracy','balanced_accuracy','precision','recall','f1','mcc']].round(4).to_string(index=False))\nprint('\\n=== Top-K (Champion RF) ===')\ntk = pd.read_csv(ROOT / 'reports' / 'tables' / 'topk_analysis.csv')\nprint(tk.loc[tk['model'] == 'rf', ['k_label','Precision_at_K','Recall_at_K','Lift_at_K']].round(4).to_string(index=False))\n"),
        md_cell("## KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN\n\n"
                "- **Random Forest** là Champion với `ROC-AUC = 0,7735` (sát Bayes Limit `0,7747`), `AP = 0,8561`, `MCC = 0,5047` và `Accuracy = 72,38%` tại $\\tau_{\\text{MCC}}=0{,}55$.\n"
                "- **Logistic Regression** hiệu chuẩn xác suất tốt nhất (`ECE = 0,0175`) và đạt `ROC-AUC = 0,7756` khi bổ sung biến tương tác `shipping_mode × afternoon`.\n"
                "- **Giá trị vận hành (Top-K):** Top 10% (944 đơn) đạt **Precision 100,0% (Lift 1,74×)**; Top 20% (1.887 đơn) đạt **Precision 97,24% (Lift 1,69×)**.\n"
                "- **Demo:** chạy `streamlit run app/app.py` để trình diễn trực tiếp."),
    ])
    print("Đã sinh thành công 6 notebook DataCo sạch trong notebooks/.")


if __name__ == "__main__":
    main()
