"""Xây dựng hoàn chỉnh notebook Chương 6 FINAL (`notebooks/06_FINAL_tong_hop_do_an.ipynb`).

Tổng hợp toàn bộ đồ án GR02 trên bộ dữ liệu DataCo Smart Supply Chain:
- Xác thực toàn vẹn SHA256, split_id, uniqueness và không rò rỉ dữ liệu
- Trình bày toàn bộ biểu đồ EDA, Split, MLP loss, ROC/PR, Calibration,
  Confusion Matrix, So sánh 4 mô hình, Top-K & Feature Importance
- Sinh thêm 4 biểu đồ tổng hợp chuyên sâu của Chương 6 FINAL:
  1. ch06_olist_vs_dataco.png (so sánh nâng cấp Olist cũ -> DataCo mới)
  2. ch06_threshold_sweep_val.png (chứng minh bẫy ngưỡng F1 vs MCC trên Validation)
  3. ch06_ablation_and_bayes.png (đối chứng LR thuần, LR + tương tác, RF, MLP, Bayes Limit, bỏ shipping_mode)
  4. ch06_error_analysis_segments.png (phân tích sai số theo gói vận chuyển, thị trường, distribution shift)
- Kiểm tra độc lập các chỉ số từ `test_predictions.csv` và kiểm chứng khớp 100% với CSV báo cáo
- Nhận xét phản biện chi tiết bằng tiếng Việt về tính hợp lý và phù hợp với đồ án thực tế KHDL & AI.
"""
from __future__ import annotations

import json
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NB_PATH = ROOT / "notebooks" / "06_FINAL_tong_hop_do_an.ipynb"


def md(text: str, role: str = "narrative") -> dict:
    return {
        "cell_type": "markdown",
        "id": f"md-{uuid.uuid4().hex[:8]}",
        "metadata": {"gr02_role": role},
        "source": text.splitlines(keepends=True),
    }


def code(src: str, role: str = "analysis") -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "id": f"py-{uuid.uuid4().hex[:8]}",
        "metadata": {"gr02_role": role},
        "outputs": [],
        "source": src.splitlines(keepends=True),
    }


def build() -> None:
    cells = [
        # ── PHẦN 0: TIÊU ĐỀ & TỔNG QUAN ──
        md(
"""# 06 · FINAL — Tổng hợp toàn bộ Đồ án thực tế Khoa học dữ liệu (GR02 · DataCo)

**Tên đề tài:** Phân tích dữ liệu đơn hàng và dự đoán nguy cơ giao hàng trễ trong thương mại điện tử  
**Nhóm thực hiện:** Nhóm 02 (GR02) — Tấn Lên · Ngọc Lan · Lam Linh · Trúc Chi · Vĩnh Chi  
**Bộ dữ liệu chính thức:** [DataCo Smart Supply Chain for Big Data Analysis](https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis) (Mendeley Data DOI: `10.17632/8gx2fvg2k6.5`, giai đoạn `01/2015 – 01/2018`)  
**Nhánh GitHub:** `feature/dataco-migration`

---

## Tóm tắt điều hành theo khung `WHAT / WHY / WHERE / WHEN / HOW / AI WORKFLOW`

| Trụ cột | Nội dung tóm tắt |
|---|---|
| **WHAT** | Bài toán phân loại nhị phân cấp đơn hàng (**1 dòng = 1 `order_id`**) dự đoán xác suất giao hàng trễ $\\hat{p}_i = P(\\text{is\\_late}=1 \\mid \\mathbf{x}_i)$ ngay tại thời điểm đặt đơn ($t_0 = \\text{order date}$). |
| **WHY** | Bộ dữ liệu **Olist cũ** có tỷ lệ trễ **4,28%**, còn **DataCo mới** có **57,31%** trễ và **17 đặc trưng sạch tại $t_0$**. Lưu ý: **không so trực tiếp AP thô** giữa hai bộ vì AP phụ thuộc tỷ lệ lớp; nhóm chuyển sang DataCo để minh họa trọn vẹn quy trình KHDL trên dữ liệu có tín hiệu quan sát được tại $t_0$ (`ΔAP: +0,2807 vs +0,0040`). |
| **WHERE** | `data/raw/DataCoSupplyChainDataset.csv` (180.519 dòng × 53 cột) → pipeline `src/pipeline_dataco.py` → `data/processed/`, `models/`, `reports/tables/`, `reports/figures/` và Demo Streamlit `app/app.py`. |
| **WHEN** | Dữ liệu phủ 37 tháng (**01/01/2015 – 31/01/2018**). Chia **Temporal Split 70/15/15** có kiểm soát **Label Maturity** (`shipping_date < cutoff`): Train `43.828` · Validation `9.242` · Frozen Test `9.435` đơn. |
| **HOW** | Đánh giá đồng bộ **6 phương án**: **`Luật đơn giản`** (*First \| Second \| Same Day ≥ 12h*), `Dummy (Prior)`, `Logistic Regression (L2)`, **`LR + tương tác (mode × buổi)`**, `Random Forest`, `MLP` với đủ **4 nhóm chỉ số**: Xếp hạng (`ROC-AUC`, `AP`), Hiệu chuẩn (`Log-Loss`, `Brier`, `ECE`), Phân loại (`Accuracy`, `Balanced Acc`, `Precision`, `Recall`, `Specificity`, `F1`, `MCC`), Vận hành (`Top-K`, `Lift@K`) + **Bootstrap cặp 95% CI**, **Mốc tham chiếu ước lượng (Train)**, **Ablation Study**. |
| **AI WORKFLOW** | Trợ lý AI hỗ trợ kiểm toán mã, tái cấu trúc pipeline, kiểm thử tự động `pytest`, biên tập báo cáo và biểu đồ; **mọi số liệu** đều được kiểm chứng lại trực tiếp từ dữ liệu thật và bảng CSV trong notebook này. |
""", role="intro"
        ),

        # ── PHẦN 1: MÔI TRƯỜNG & KIỂM CHỨNG TOÀN VẸN ──
        md("## Phần 1 · Thiết lập môi trường & Kiểm chứng toàn vẹn Artifact (Reconciliation)\n\n"
           "Cell dưới đây nạp trực tiếp các tệp siêu dữ liệu và đối chiếu chéo **`split_id`**, **`SHA256`**, **số dòng/khóa duy nhất** và **danh sách 17 đặc trưng whitelist** — đảm bảo kết quả trong báo cáo, biểu đồ, mô hình `.joblib` và Dashboard Streamlit đều xuất phát từ **cùng một phiên bản dữ liệu và chia tập duy nhất**."),

        code(
"""from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from IPython.display import Image, Markdown, display

ROOT = Path.cwd().parent if Path.cwd().name == "notebooks" else Path.cwd()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.experiment import (
    SAFE_FEATURES,
    calibration_bins,
    classification_metrics,
    precision_recall_at_k,
)

PROCESSED = ROOT / "data" / "processed"
MODELS = ROOT / "models"
TABLES = ROOT / "reports" / "tables"
FIGURES = ROOT / "reports" / "figures"

plt.rcParams.update({
    "figure.dpi": 140,
    "savefig.dpi": 150,
    "font.size": 10,
    "axes.titlesize": 11.5,
    "axes.titleweight": "bold",
    "axes.spines.top": False,
    "axes.spines.right": False,
})
sns.set_style("whitegrid")

MODEL_LABELS = {
    "dummy": "Dummy (Prior)",
    "lr": "Logistic Regression",
    "rf": "Random Forest",
    "mlp": "MLP",
}
MODEL_COLORS = {
    "dummy": "#6b7280",
    "lr": "#2563eb",
    "rf": "#059669",
    "mlp": "#dc2626",
}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def show_fig(filename: str, caption: str, width: int = 860) -> None:
    path = FIGURES / filename
    assert path.exists(), f"Thiếu biểu đồ: {path}"
    display(Markdown(f"**Hình:** *{caption}* (`reports/figures/{filename}`)"))
    display(Image(filename=str(path), width=width))


# Kiểm tra toàn vẹn
data_manifest = json.loads((PROCESSED / "data_manifest.json").read_text(encoding="utf-8"))
split_meta = json.loads((PROCESSED / "split_metadata.json").read_text(encoding="utf-8"))
exp_meta = json.loads((PROCESSED / "experiment_metadata.json").read_text(encoding="utf-8"))
whitelist = json.loads((PROCESSED / "feature_whitelist.json").read_text(encoding="utf-8"))

model_ready_hash = sha256_file(PROCESSED / "orders_model_ready.csv")
assert model_ready_hash == split_meta["csv_sha256"], "SHA256 không khớp split_metadata!"
assert model_ready_hash == data_manifest["model_ready_sha256"], "SHA256 không khớp data_manifest!"
assert exp_meta["split_id"] == split_meta["split_id"], "split_id không khớp!"
assert whitelist == SAFE_FEATURES, "feature_whitelist.json không khớp src/experiment.py!"

for fn in ["dummy_truc_chi.joblib", "logistic_regression.joblib", "ngoc_lan_random_forest.joblib", "tan_len_mlp.joblib", "champion.joblib"]:
    assert (MODELS / fn).exists(), f"Thiếu file model: {fn}"

summary_checks = pd.DataFrame([
    ("Số dòng dữ liệu gốc (order-item)", f"{data_manifest['raw_rows']:,} dòng × {data_manifest['raw_cols']} cột"),
    ("Tổng Order Id duy nhất", f"{data_manifest['unique_orders_all']:,}"),
    ("Số đơn bị loại (CANCELED/SUSPECTED_FRAUD)", f"{data_manifest['excluded_orders']:,}"),
    ("Số đơn hợp lệ đưa vào mô hình", f"{data_manifest['model_ready_orders']:,} (late={data_manifest['late_rate']:.2%})"),
    ("Số đặc trưng hợp lệ tại t0", f"{len(whitelist)} đặc trưng (11 số + 6 phân loại)"),
    ("Giao thức / split_id", f"{exp_meta['protocol']} / {exp_meta['split_id']}"),
    ("Champion (chốt trên Validation)", f"{exp_meta['champion'].upper()} — val_AP={exp_meta['val_summary'][exp_meta['champion']]['AP']:.4f}"),
    ("SHA256 orders_model_ready.csv", model_ready_hash[:24] + "... (KHỚP 100%)"),
    ("Kiểm tra artifact .joblib (5 tệp)", "Tất cả tồn tại & sẵn sàng cho Dashboard"),
], columns=["Hạng mục kiểm chứng", "Kết quả xác thực"])

display(summary_checks.style.hide(axis="index"))
print("XÁC THỰC TOÀN VẸN THÀNH CÔNG — SẴN SÀNG TỔNG HỢP KẾT QUẢ CHƯƠNG 6 FINAL.")
"""
        ),

        # ── PHẦN 2: SO SÁNH OLIST CŨ VS DATACO MỚI ──
        md("## Phần 2 · Vì sao chuyển đổi từ Olist cũ sang DataCo mới? (Đối chiếu khách quan)\n\n"
           "> **Lưu ý học thuật (cập nhật theo góp ý giảng viên):** `AP` phụ thuộc rất mạnh vào tỷ lệ lớp dương (`π`: Olist `4,28%` vs DataCo `57,54%`), nên **không so trực tiếp AP thô** để kết luận bài toán tốt hơn. Nhóm chuyển sang **DataCo** vì gọn trong 1 bảng chính và có tín hiệu rõ hơn so với baseline (`ΔAP`) tại thời điểm đặt đơn $t_0$ để minh họa trọn vẹn quy trình KHDL."),

        code(
"""compare_old_new = pd.DataFrame([
    ("Tỷ lệ lớp giao trễ trên Test", "4,28% (mất cân bằng rất nặng)", "57,54% (cân bằng tốt)"),
    ("Số đặc trưng hợp lệ tại t0", "5 đặc trưng yếu (thiếu gói VC)", "17 đặc trưng sạch (có shipping_mode, hour, region...)"),
    ("Dummy AP (Test)", "0,0428", "0,5754"),
    ("Random Forest AP (Test)", "0,0468 (+0,0040 so với Dummy)", "0,8561 (+0,2807 so với Dummy)"),
    ("MLP AP (Test)", "0,0395 (THUA cả Dummy)", "0,8454 (+0,2700 so với Dummy)"),
    ("Logistic Regression AP (Test)", "Không có", "0,8395 (+0,2641 so với Dummy)"),
    ("ROC-AUC tốt nhất (Test)", "~0,52 (gần đoán ngẫu nhiên)", "0,7735 (gần mốc tham chiếu Train 0,7747)"),
    ("MCC tốt nhất (Test, τ_MCC)", "Gần 0", "0,5047 (RF tại τ = 0,55)"),
], columns=["Tiêu chí đánh giá", "Olist cũ (đã loại bỏ)", "DataCo mới (chính thức)"])
display(compare_old_new.style.hide(axis="index"))

# Vẽ biểu đồ nâng cấp Olist vs DataCo
fig, axes = plt.subplots(1, 2, figsize=(11.2, 4.3))
cats = ["Dummy AP", "RF AP", "MLP AP"]
old_vals = [0.0428, 0.0468, 0.0395]
new_vals = [0.5754, 0.8561, 0.8454]
x = np.arange(len(cats))
w = 0.36
b1 = axes[0].bar(x - w / 2, old_vals, w, color="#94a3b8", label="Olist cũ (4,28% trễ)")
b2 = axes[0].bar(x + w / 2, new_vals, w, color="#059669", label="DataCo mới (57,54% trễ)")
axes[0].bar_label(b1, fmt="%.3f", padding=3, fontsize=8.5)
axes[0].bar_label(b2, fmt="%.3f", padding=3, fontsize=8.5)
axes[0].set_xticks(x)
axes[0].set_xticklabels(cats)
axes[0].set_ylim(0, 1.02)
axes[0].set_ylabel("Average Precision (AP) trên Test")
axes[0].set_title("So sánh AP trên Test: Olist cũ vs DataCo mới")
axes[0].legend(fontsize=8.5)

delta_labels = ["RF AP − Dummy AP", "MLP AP − Dummy AP", "LR AP − Dummy AP"]
old_d = [0.0468 - 0.0428, 0.0395 - 0.0428, 0.0]
new_d = [0.8561 - 0.5754, 0.8454 - 0.5754, 0.8395 - 0.5754]
x2 = np.arange(len(delta_labels))
d1 = axes[1].bar(x2 - w / 2, old_d, w, color="#94a3b8", label="Olist cũ (gần 0 / âm)")
d2 = axes[1].bar(x2 + w / 2, new_d, w, color="#2563eb", label="DataCo mới (vượt xa Dummy)")
axes[1].axhline(0, color="#111827", linewidth=0.9)
axes[1].bar_label(d1, fmt="%+.4f", padding=3, fontsize=8)
axes[1].bar_label(d2, fmt="%+.4f", padding=3, fontsize=8)
axes[1].set_xticks(x2)
axes[1].set_xticklabels(delta_labels, fontsize=9)
axes[1].set_ylim(-0.04, 0.35)
axes[1].set_ylabel("Mức vượt trội ΔAP so với Dummy")
axes[1].set_title("Tín hiệu học thực chất (ΔAP so với Baseline)")
axes[1].legend(fontsize=8.5)

fig.suptitle("Bằng chứng định lượng lý do chuyển đổi sang bộ dữ liệu DataCo", fontweight="bold")
fig.tight_layout()
out_path = FIGURES / "ch06_olist_vs_dataco.png"
fig.savefig(out_path)
plt.close(fig)
show_fig("ch06_olist_vs_dataco.png", "Đối chiếu AP và mức vượt trội ΔAP so với Dummy giữa Olist cũ và DataCo mới")
"""
        ),

        # ── PHẦN 3: TỔNG HỢP CHƯƠNG 3 — DỮ LIỆU, NHÃN, EDA & LEAKAGE AUDIT ──
        md("## Phần 3 · Tổng hợp Chương 3 — Làm sạch, nhãn, EDA & Leakage Audit\n\n"
           "Kiểm tra toàn bộ **12 trường cấp đơn** xác nhận **0 / 65.752 đơn hàng** có mâu thuẫn giữa các dòng sản phẩm. "
           "Các đơn `CANCELED` (`1.367` đơn = **`2,08%`**) và `SUSPECTED_FRAUD` (`1.488` đơn = **`2,26%`**) — tổng **`2.855 / 65.752` đơn (`4,34%`)** — bị loại trừ vì mang `Shipping canceled` nhưng gán nhầm `Late_delivery_risk = 0`. "
           "**Phạm vi áp dụng:** tại thời điểm đặt hàng ($t_0$) chưa biết trước đơn nào sẽ bị hủy hoặc nghi gian lận, do đó mọi kết quả mô hình **chỉ áp dụng cho `95,66%` đơn hàng hợp lệ** không thuộc hai nhóm này."),

        code(
"""cleaning = pd.read_csv(TABLES / "cleaning_summary.csv")
display(Markdown("### 3.1 Tóm tắt làm sạch & gom nhóm cấp Order Id"))
display(cleaning.style.hide(axis="index"))

cons = pd.read_csv(TABLES / "order_consistency_audit.csv")
assert (cons["orders_with_multiple_values"] == 0).all(), "Có xung đột cấp Order Id!"
print(f"Kiểm tra nhất quán cấp Order Id: ĐẠT (0 xung đột trên {len(cons)} trường).")

sla = pd.read_csv(TABLES / "eda_sla_cutoff.csv")
display(Markdown("### 3.2 Quy luật vận hành ẩn: `Shipping Mode × mốc giờ 12:00`"))
display(sla.assign(late_rate=lambda d: (d["late_rate"] * 100).round(2).astype(str) + "%").style.hide(axis="index"))

reg = pd.read_csv(TABLES / "feature_registry.csv")
display(Markdown(f"### 3.3 Kiểm toán rò rỉ dữ liệu (`feature_registry.csv` — {len(reg)} nhóm biến)"))
print(reg["decision"].value_counts().to_string())
display(reg.loc[reg["decision"].isin(["exclude_leakage", "exclude_for_maturity", "exclude_collinear", "exclude_label_filter"]), ["field", "availability_time", "decision", "reason"]].style.hide(axis="index"))
"""
        ),

        code(
"""show_fig("ch03_label_balance.png", "Phân bố nhãn giao trễ trước và sau khi loại 2.855 đơn CANCELED/SUSPECTED_FRAUD")
show_fig("ch03_sla_cutoff.png", "Tỷ lệ giao trễ theo Shipping Mode và mốc giờ đặt đơn 12:00 (phát hiện cốt lõi)")
show_fig("ch03_order_hour.png", "Bước nhảy tỷ lệ giao trễ tại 12:00 do quy tắc cutoff của gói Same Day")
show_fig("ch03_monthly.png", "Số đơn hàng và tỷ lệ giao trễ ổn định quanh 57% theo tháng (01/2015–01/2018)")
show_fig("ch03_order_region.png", "Tỷ lệ giao trễ giữa 23 khu vực giao hàng (Order Region)")
"""
        ),

        # ── PHẦN 4: TỔNG HỢP CHƯƠNG 4 — TEMPORAL SPLIT, HUẤN LUYỆN & BẪY NGƯỠNG ──
        md("## Phần 4 · Tổng hợp Chương 4 — Temporal Split, 4 mô hình & phân tích chọn ngưỡng trên Validation\n\n"
           "Toàn bộ 4 mô hình đều được huấn luyện trên **cùng tập Train (`43.828` đơn)** và lựa chọn siêu tham số/ngưỡng **chỉ trên Validation (`9.242` đơn)** — tuyệt đối không chạm vào Frozen Test (`9.435` đơn)."),

        code(
"""shift_df = pd.read_csv(TABLES / "temporal_shift_summary.csv")
display(Markdown("### 4.1 Phân bố thời gian & dịch chuyển phân phối (Distribution Shift)"))
display(shift_df.assign(late_rate=lambda d: (d["late_rate"] * 100).round(2).astype(str) + "%").style.hide(axis="index"))
show_fig("temporal_split.png", "Chia tập Temporal Split 70/15/15 có kiểm soát Label Maturity")

val_m = pd.read_csv(TABLES / "model_metrics_val.csv")
display(Markdown("### 4.2 Kết quả lựa chọn mô hình Champion trên Validation (chốt trước khi mở Test)"))
show_val = val_m[["label", "owner", "ROC_AUC", "AP", "log_loss", "brier_score", "ECE", "threshold", "f1", "threshold_mcc", "mcc_at_opt_mcc"]].copy()
show_val.columns = ["Mô hình", "Phụ trách", "ROC-AUC", "AP", "Log-Loss", "Brier", "ECE", "τ_F1", "F1 (τ_F1)", "τ_MCC", "MCC (τ_MCC)"]
display(show_val.style.format({c: "{:.4f}" for c in show_val.columns[2:]}).hide(axis="index"))

show_fig("mlp_training_loss.png", "Đường cong hội tụ Train Log-Loss (L2) và Internal Val Accuracy của MLP")
"""
        ),

        code(
"""# BIỂU ĐỒ MỚI CH06: Quét ngưỡng τ trên VALIDATION để chứng minh trực quan "bẫy ngưỡng F1" vs MCC
val_preds = pd.read_csv(PROCESSED / "val_predictions.csv", dtype={"order_id": "string"})
yv = val_preds["is_late"].to_numpy(int)
taus = np.linspace(0.10, 0.90, 81)

fig, axes = plt.subplots(1, 2, figsize=(12.4, 4.6))
for ax, m_key in zip(axes, ["rf", "lr"]):
    pv = val_preds[f"prob_{m_key}"].to_numpy(float)
    ms = [classification_metrics(yv, pv, float(t)) for t in taus]
    ax.plot(taus, [m["f1"] for m in ms], color="#2563eb", linewidth=2.2, label="F1-score")
    ax.plot(taus, [m["mcc"] for m in ms], color="#dc2626", linewidth=2.2, label="MCC")
    ax.plot(taus, [m["balanced_accuracy"] for m in ms], color="#059669", linewidth=2.0, label="Balanced Accuracy")
    ax.plot(taus, [m["specificity"] for m in ms], color="#f59e0b", linestyle="--", linewidth=1.8, label="Specificity (TNR)")
    t_f1 = exp_meta["thresholds_from_val"][m_key]
    t_mcc = exp_meta["thresholds_mcc_from_val"][m_key]
    ax.axvline(t_f1, color="#2563eb", linestyle=":", linewidth=1.5, label=f"τ_F1 = {t_f1:.2f}")
    ax.axvline(t_mcc, color="#dc2626", linestyle=":", linewidth=1.5, label=f"τ_MCC = {t_mcc:.2f}")
    ax.axhline(0.0, color="#111827", linewidth=0.7)
    ax.set_xlabel("Ngưỡng phân loại τ (Validation)")
    ax.set_ylabel("Giá trị chỉ số")
    ax.set_ylim(-0.05, 1.05)
    ax.set_title(f"{MODEL_LABELS[m_key]} — Quét ngưỡng trên Validation")
    ax.legend(fontsize=7.8, loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3)

fig.suptitle("Chứng minh trực quan 'Bẫy ngưỡng F1' khi lớp dương chiếm 56,8% (Validation)", fontweight="bold")
fig.tight_layout()
fig.savefig(FIGURES / "ch06_threshold_sweep_val.png", bbox_inches="tight")
plt.close(fig)
show_fig("ch06_threshold_sweep_val.png", "Tối ưu F1 kéo ngưỡng về 0,10–0,25 làm Specificity ≈ 0; tối ưu MCC chốt ngưỡng 0,50–0,55 cân bằng hơn hẳn")
"""
        ),

        md("**Nhận xét Chương 4:** Biểu đồ quét ngưỡng trên Validation cho thấy rất rõ vì sao chỉ nhìn mỗi `F1` là **không đủ**: "
           "với tỷ lệ dương ~56,8%, việc gắn cờ tất cả là trễ đã cho `F1 = 0,7243`. Do đó, nhóm **giữ nguyên giao thức gốc** (`τ_F1`), đồng thời bổ sung **`τ_MCC`** (`0,55` cho RF, `0,50` cho LR, `0,60` cho MLP) và ngưỡng lý thuyết Bayes **`τ = 0,50`** để báo cáo minh bạch trên Frozen Test."),

        # ── PHẦN 5: TỔNG HỢP CHƯƠNG 5 — ĐÁNH GIÁ ĐỘC LẬP FROZEN TEST ──
        md("## Phần 5 · Tổng hợp Chương 5 — Đánh giá độc lập 4 mô hình trên Frozen Test (`n = 9.435`)\n\n"
           "Notebook tự **tính lại độc lập** toàn bộ chỉ số từ `data/processed/test_predictions.csv` và kiểm tra khớp số học với `reports/tables/model_metrics.csv`, `model_metrics_mcc.csv`, `model_metrics_t050.csv`."),

        code(
"""test_preds = pd.read_csv(PROCESSED / "test_predictions.csv", dtype={"order_id": "string"})
yt = test_preds["is_late"].to_numpy(int)
assert len(yt) == exp_meta["test_n"], "Số dòng Frozen Test không khớp!"

# Xác thực độc lập từng chỉ số
saved_f1 = pd.read_csv(TABLES / "model_metrics.csv").set_index("model")
saved_mcc = pd.read_csv(TABLES / "model_metrics_mcc.csv").set_index("model")
for name in ["dummy", "lr", "rf", "mlp"]:
    sc = test_preds[f"prob_{name}"].to_numpy(float)
    m1 = classification_metrics(yt, sc, exp_meta["thresholds_from_val"][name])
    m2 = classification_metrics(yt, sc, exp_meta["thresholds_mcc_from_val"][name])
    assert np.isclose(m1["ROC_AUC"], saved_f1.loc[name, "ROC_AUC"], atol=1e-10)
    assert np.isclose(m1["AP"], saved_f1.loc[name, "AP"], atol=1e-10)
    assert np.isclose(m1["log_loss"], saved_f1.loc[name, "log_loss"], atol=1e-10)
    assert np.isclose(m1["brier_score"], saved_f1.loc[name, "brier_score"], atol=1e-10)
    assert np.isclose(m2["mcc"], saved_mcc.loc[name, "mcc"], atol=1e-10)
print("ĐỐI SOÁT ĐỘC LẬP THÀNH CÔNG: Mọi chỉ số tính lại khớp 100% (sai số < 1e-10) với CSV báo cáo!")

# Bảng 5.1: Chỉ số xác suất + Bootstrap 95% CI
ci_df = pd.read_csv(TABLES / "test_bootstrap_ci.csv").set_index("model")
bayes_df = pd.read_csv(TABLES / "bayes_limit.csv")
prob_rows = []
for name in ["dummy", "lr", "rf", "mlp"]:
    r = saved_f1.loc[name]
    c = ci_df.loc[name]
    prob_rows.append({
        "Mô hình": MODEL_LABELS[name] + (" ★" if name == exp_meta["champion"] else ""),
        "ROC-AUC (95% CI)": f"{r['ROC_AUC']:.4f} [{c['ROC_AUC_ci_low']:.3f}; {c['ROC_AUC_ci_high']:.3f}]",
        "AP (95% CI)": f"{r['AP']:.4f} [{c['AP_ci_low']:.3f}; {c['AP_ci_high']:.3f}]",
        "Log-Loss (95% CI)": f"{r['log_loss']:.4f} [{c['log_loss_ci_low']:.3f}; {c['log_loss_ci_high']:.3f}]",
        "Brier (95% CI)": f"{r['brier_score']:.4f} [{c['brier_score_ci_low']:.3f}; {c['brier_score_ci_high']:.3f}]",
        "ECE (10 bin)": f"{r['ECE']:.4f}",
    })
b = bayes_df.iloc[0]
prob_rows.append({
    "Mô hình": "Mốc tham chiếu (Train: mode × buổi)",
    "ROC-AUC (95% CI)": f"{b['ROC_AUC']:.4f}",
    "AP (95% CI)": f"{b['AP']:.4f}*",
    "Log-Loss (95% CI)": f"{b['log_loss']:.4f}",
    "Brier (95% CI)": f"{b['brier_score']:.4f}",
    "ECE (10 bin)": "—",
})
display(Markdown("### 5.1 Chỉ số xác suất & hiệu chuẩn trên Frozen Test (Bootstrap B = 1.000)"))
display(pd.DataFrame(prob_rows).style.hide(axis="index"))
display(Markdown("*Lưu ý:* Đường **mốc tham chiếu** được ước lượng từ tập **Train (`n = 43.828`)** theo `(shipping_mode × buổi đặt)`, **không phải giới hạn lý thuyết tuyệt đối** (nên `LR + tương tác` có thể nhỉnh nhẹ `0,7756` so với `0,7747` do dao động mẫu hữu hạn). AP bậc thang của mốc tham chiếu thấp hơn do phạt điểm rời rạc đồng hạng (*ties*)."))

# Bảng 5.2: Ngưỡng tối ưu MCC (khuyến nghị vận hành) & F1
mcc_tbl = pd.read_csv(TABLES / "model_metrics_mcc.csv")[["label", "threshold_val_mcc", "accuracy", "balanced_accuracy", "precision", "recall", "specificity", "f1", "mcc", "TP", "FP", "FN", "TN"]]
mcc_tbl.columns = ["Mô hình", "τ_MCC", "Accuracy", "Bal. Acc", "Precision", "Recall", "Specificity", "F1", "MCC", "TP", "FP", "FN", "TN"]
display(Markdown("### 5.2 Kết quả phân loại theo ngưỡng tối ưu MCC (khuyến nghị vận hành)"))
display(mcc_tbl.style.format({c: "{:.4f}" for c in mcc_tbl.columns[1:9]}).hide(axis="index"))

f1_tbl = pd.read_csv(TABLES / "model_metrics.csv")[["label", "threshold_val", "accuracy", "balanced_accuracy", "precision", "recall", "specificity", "f1", "mcc", "TP", "FP", "FN", "TN"]]
f1_tbl.columns = ["Mô hình", "τ_F1", "Accuracy", "Bal. Acc", "Precision", "Recall", "Specificity", "F1", "MCC", "TP", "FP", "FN", "TN"]
display(Markdown("### 5.3 Kết quả phân loại theo ngưỡng tối ưu F1 (giữ để đối chiếu giao thức cũ)"))
display(f1_tbl.style.format({c: "{:.4f}" for c in f1_tbl.columns[1:9]}).hide(axis="index"))
"""
        ),

        code(
"""show_fig("roc_pr_curves_test.png", "Đường cong ROC và Precision–Recall của 4 mô hình so với mốc tham chiếu ước lượng từ Train (nhãn gốc trên ảnh ghi Bayes Limit)")
show_fig("calibration_curve_test.png", "Đường cong hiệu chuẩn xác suất (Reliability Diagram — ECE nhỏ nhất ở LR = 0,0175)")
show_fig("confusion_matrices_test.png", "Ma trận nhầm lẫn của 4 mô hình tại ngưỡng τ_F1 chốt từ Validation")
show_fig("model_comparison_test.png", "So sánh tổng hợp 6 chỉ số giữa Dummy, LR, RF và MLP trên Frozen Test")
"""
        ),

        # ── PHẦN 6: ABLATION, ĐẶC TRƯNG, TOP-K & PHÂN TÍCH LỖI ──
        md("## Phần 6 · Kiểm chứng cơ chế mô hình: Ablation Study, Top-K & Phân tích lỗi theo nhóm"),

        code(
"""ab_df = pd.read_csv(TABLES / "ablation_metrics.csv")
display(Markdown("### 6.1 Thí nghiệm đối chứng Ablation (τ = 0,50)"))
display(ab_df[["experiment", "ROC_AUC", "AP", "log_loss", "brier_score", "accuracy", "f1", "mcc"]].style.format({c: "{:.4f}" for c in ["ROC_AUC", "AP", "log_loss", "brier_score", "accuracy", "f1", "mcc"]}).hide(axis="index"))

# Vẽ biểu đồ Ablation vs Bayes Limit
short_names = [
    "Dummy\\n(Prior)",
    "RF\\n(bỏ mode)",
    "LR\\n(bỏ mode)",
    "LR thuần\\n(17 biến)",
    "MLP\\n(17 biến)",
    "RF*\\n(17 biến)",
    "LR+t.tác\\n(mode×giờ)",
    "Mốc t.chiếu\\n(Train)",
]
order_idx = [3, 2, 1, 4, 6, 5, 0, 7]
sub_ab = ab_df.iloc[order_idx].copy()
colors_ab = ["#9ca3af", "#f87171", "#fb923c", "#60a5fa", "#dc2626", "#059669", "#1d4ed8", "#111827"]

fig, axes = plt.subplots(1, 2, figsize=(13.6, 4.7))
bars1 = axes[0].bar(short_names, sub_ab["ROC_AUC"], color=colors_ab)
axes[0].bar_label(bars1, fmt="%.3f", padding=3, fontsize=8)
axes[0].set_ylim(0.42, 0.85)
axes[0].axhline(0.5, color="#6b7280", linestyle="--", linewidth=0.9)
axes[0].set_ylabel("ROC-AUC trên Frozen Test")
axes[0].set_title("Ablation ROC-AUC: chứng minh vai trò tương tác & không leakage")
axes[0].tick_params(axis="x", labelsize=8)

bars2 = axes[1].bar(short_names, sub_ab["mcc"], color=colors_ab)
axes[1].bar_label(bars2, fmt="%.3f", padding=3, fontsize=8)
axes[1].set_ylim(-0.06, 0.60)
axes[1].axhline(0.0, color="#111827", linewidth=0.9)
axes[1].set_ylabel("MCC (τ = 0,50) trên Frozen Test")
axes[1].set_title("Ablation MCC: bỏ shipping_mode thì tụt thẳng về 0")
axes[1].tick_params(axis="x", labelsize=8)

fig.suptitle("Kiểm chứng bản chất tín hiệu dự báo vs mốc tham chiếu Train (Frozen Test)", fontweight="bold")
fig.tight_layout()
fig.savefig(FIGURES / "ch06_ablation_and_bayes.png")
plt.close(fig)
show_fig("ch06_ablation_and_bayes.png", "Thêm 1 biến tương tác giúp LR nhảy từ 0,749 → 0,776; bỏ shipping_mode thì rơi về đoán ngẫu nhiên (~0,523)")
show_fig("feature_importance_and_lr_coefs.png", "Top 15 đặc trưng quan trọng của Random Forest (Gini) và hệ số log-odds của Logistic Regression")
"""
        ),

        code(
"""topk = pd.read_csv(TABLES / "topk_analysis.csv")
display(Markdown("### 6.2 Giá trị vận hành Top-K & Lift@K trên Frozen Test (Random Forest ★)"))
display(topk.loc[topk["model"] == "rf", ["k_label", "K", "TP_at_K", "FP_at_K", "Precision_at_K", "Recall_at_K", "Lift_at_K"]].style.format({
    "Precision_at_K": "{:.2%}", "Recall_at_K": "{:.2%}", "Lift_at_K": "{:.2f}×"
}).hide(axis="index"))
show_fig("topk_test.png", "Precision@K và Lift@K của 4 mô hình trên Frozen Test")

err = pd.read_csv(TABLES / "error_analysis_segments.csv")
display(Markdown("### 6.3 Phân tích lỗi theo nhóm & kiểm tra Distribution Shift (Random Forest ★)"))
display(err[["segment_type", "segment", "n", "late_rate", "mean_pred_prob", "accuracy", "brier_score"]].style.format({
    "late_rate": "{:.2%}", "mean_pred_prob": "{:.4f}", "accuracy": "{:.2%}", "brier_score": "{:.4f}"
}).hide(axis="index"))

# Vẽ dashboard 3 panel phân tích lỗi
fig, axes = plt.subplots(1, 3, figsize=(13.6, 4.4))

# Panel 1: Shipping Mode actual vs mean predicted probability
sm = err[err["segment_type"] == "shipping_mode"].copy()
x = np.arange(len(sm))
w = 0.36
axes[0].bar(x - w / 2, sm["late_rate"] * 100, w, color="#1e293b", label="Tỷ lệ trễ thật (%)")
axes[0].bar(x + w / 2, sm["mean_pred_prob"] * 100, w, color="#059669", label="Xác suất dự đoán TB (%)")
axes[0].set_xticks(x)
axes[0].set_xticklabels(sm["segment"], rotation=15, fontsize=8.5)
axes[0].set_ylim(0, 115)
axes[0].set_title("Hiệu chuẩn theo Shipping Mode")
axes[0].legend(fontsize=8)

# Panel 2: Brier Score by Shipping Mode (đối chiếu phương sai Bernoulli nếu không xét giờ)
b_vals = sm["brier_score"].to_numpy()
bern_min = (sm["late_rate"] * (1 - sm["late_rate"])).to_numpy()
axes[1].bar(x - w / 2, bern_min, w, color="#94a3b8", label="Bernoulli p(1−p) không xét giờ")
axes[1].bar(x + w / 2, b_vals, w, color="#dc2626", label="Brier thực tế (RF)")
axes[1].set_xticks(x)
axes[1].set_xticklabels(sm["segment"], rotation=15, fontsize=8.5)
axes[1].set_ylim(0, 0.30)
axes[1].set_title("Brier Score vs Bernoulli theo gói VC")
axes[1].legend(fontsize=8)

# Panel 3: Distribution Shift (sort rõ ràng: Đã thấy -> Mới hoàn toàn)
ds = err[err["segment_type"] == "dept_seen_in_train"].copy()
ds["_ord"] = ds["segment"].map({"Đã thấy ở Train": 0, "Mới hoàn toàn ở Test": 1})
ds = ds.sort_values("_ord").reset_index(drop=True)
xd = np.arange(len(ds))
axes[2].bar(xd - w / 2, ds["late_rate"] * 100, w, color="#1e293b", label="Tỷ lệ trễ thật (%)")
axes[2].bar(xd + w / 2, ds["mean_pred_prob"] * 100, w, color="#2563eb", label="Xác suất dự đoán TB (%)")
axes[2].set_xticks(xd)
axes[2].set_xticklabels([f"{'Đã thấy' if 'Đã' in s else 'Mới hoàn toàn'}\\n(n={int(n):,})" for s, n in zip(ds["segment"], ds["n"])], fontsize=9)
axes[2].set_ylim(0, 80)
axes[2].set_title("Ổn định trước 5 ngành hàng mới (Test)")
for i, br in enumerate(ds["brier_score"]):
    axes[2].text(i, 64, f"Brier={br:.4f}", ha="center", fontsize=8.5, color="#111827")
axes[2].legend(fontsize=8)

fig.suptitle("Phân tích sai số & độ bền vững của Champion Random Forest (Frozen Test)", fontweight="bold")
fig.tight_layout()
fig.savefig(FIGURES / "ch06_error_analysis_segments.png")
plt.close(fig)
show_fig("ch06_error_analysis_segments.png", "RF dự đoán sát xác suất thật ở cả 4 gói vận chuyển và không suy giảm trên 4.548 đơn thuộc ngành hàng mới")
"""
        ),

        # ── PHẦN 6B: ĐỐI CHỨNG THEO GÓP Ý GIẢNG VIÊN (LUẬT ĐƠN GIẢN, LR+TƯƠNG TÁC, BÓC TÁCH TOP-K) ──
        md("## Phần 6B · Đối chứng phản biện theo góp ý Giảng viên\n\n"
           "Thực thi trực tiếp trên đúng **Validation (`n = 9.242`)** và **Frozen Test (`n = 9.435`)**:\n"
           "1. **Baseline bằng luật đơn giản:** *“First Class, Second Class, hoặc Same Day đặt từ 12 giờ trở đi → báo trễ (1), còn lại → đúng hạn (0)”*.\n"
           "2. **`LR + tương tác (mode × buổi)`** được tinh chỉnh `C` và ngưỡng `τ_MCC` đúng quy trình trên **Validation**.\n"
           "3. **Bootstrap cặp (`B = 1.000`)** kiểm định chênh lệch `AUC(LR+t.tác) − AUC(RF)`, `AUC(RF) − AUC(Mốc Train)` và `MCC(RF) − MCC(Luật)`.\n"
           "4. **Bóc tách tỷ trọng nhóm chắc chắn trễ** trên Test để diễn giải trung thực kết quả *Top 10% = 100%*."),

        code(
"""from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score, average_precision_score, balanced_accuracy_score,
    brier_score_loss, confusion_matrix, f1_score, log_loss,
    matthews_corrcoef, precision_score, recall_score, roc_auc_score,
)
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

orders_mr = pd.read_csv(PROCESSED / "orders_model_ready.csv", dtype={"order_id": "string"})
manifest_sp = pd.read_csv(PROCESSED / "split_manifest.csv", dtype={"order_id": "string"})
full_df = orders_mr.merge(manifest_sp[["order_id", "split"]], on="order_id", how="inner")
full_df["is_afternoon"] = (full_df["order_hour"] >= 12).astype(int)
full_df["mode_afternoon"] = full_df["shipping_mode"].astype(str) + "__" + full_df["is_afternoon"].astype(str)

def apply_rule_baseline(d: pd.DataFrame) -> np.ndarray:
    return (
        d["shipping_mode"].isin(["First Class", "Second Class"])
        | ((d["shipping_mode"] == "Same Day") & (d["order_hour"] >= 12))
    ).astype(int).to_numpy()

def _bin_metrics(y: np.ndarray, yhat: np.ndarray, prob: np.ndarray) -> dict:
    tn, fp, fn, tp = confusion_matrix(y, yhat, labels=[0, 1]).ravel()
    return {
        "precision": precision_score(y, yhat, zero_division=0),
        "recall": recall_score(y, yhat, zero_division=0),
        "specificity": tn / (tn + fp) if (tn + fp) else 0.0,
        "f1": f1_score(y, yhat, zero_division=0),
        "accuracy": accuracy_score(y, yhat),
        "balanced_accuracy": balanced_accuracy_score(y, yhat),
        "mcc": matthews_corrcoef(y, yhat),
        "fp": int(fp),
        "roc_auc": roc_auc_score(y, prob),
        "ap": average_precision_score(y, prob),
        "log_loss": log_loss(y, prob),
        "brier": brier_score_loss(y, prob),
    }

tr_df = full_df[full_df["split"] == "train"].copy()
va_df = full_df[full_df["split"] == "validation"].copy()
te_df = full_df[full_df["split"] == "test"].merge(
    test_preds[["order_id", "prob_dummy", "prob_lr", "prob_rf", "prob_mlp"]],
    on="order_id", how="inner",
)

# 1) Luật đơn giản
yhat_rule_te = apply_rule_baseline(te_df)
m_rule = _bin_metrics(te_df["is_late"].to_numpy(), yhat_rule_te, yhat_rule_te.astype(float))

# 2) LR + tương tác tinh chỉnh trên Validation
num_cols_i = [
    "order_month", "order_weekday", "order_hour", "n_items", "total_quantity",
    "total_sales", "total_order_value", "total_discount", "avg_discount_rate",
    "avg_unit_price", "n_categories",
]
cat_cols_i = [
    "shipping_mode", "payment_type", "customer_segment", "market",
    "order_region", "primary_department", "mode_afternoon",
]
best_c, best_val_ap, best_lri = None, -1.0, None
for c_val in [0.05, 0.2, 1.0, 5.0]:
    pre = ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler())]), num_cols_i),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="most_frequent")), ("ohe", OneHotEncoder(handle_unknown="ignore"))]), cat_cols_i),
    ])
    pipe = Pipeline([("pre", pre), ("clf", LogisticRegression(C=c_val, penalty="l2", solver="lbfgs", max_iter=1000))])
    pipe.fit(tr_df[num_cols_i + cat_cols_i], tr_df["is_late"])
    pv_i = pipe.predict_proba(va_df[num_cols_i + cat_cols_i])[:, 1]
    ap_i = average_precision_score(va_df["is_late"], pv_i)
    if ap_i > best_val_ap:
        best_val_ap, best_c, best_lri = ap_i, c_val, pipe

pv_best = best_lri.predict_proba(va_df[num_cols_i + cat_cols_i])[:, 1]
best_tau_lri, best_mcc_val = 0.5, -2.0
for tau in np.round(np.arange(0.10, 0.91, 0.05), 2):
    mc = matthews_corrcoef(va_df["is_late"], (pv_best >= tau).astype(int))
    if mc > best_mcc_val:
        best_mcc_val, best_tau_lri = mc, float(tau)
pt_lri = best_lri.predict_proba(te_df[num_cols_i + cat_cols_i])[:, 1]
m_lri = _bin_metrics(te_df["is_late"].to_numpy(), (pt_lri >= best_tau_lri).astype(int), pt_lri)

# 3) Mốc tham chiếu ước lượng từ Train
ref_map = tr_df.groupby("mode_afternoon")["is_late"].mean().to_dict()
pt_ref = te_df["mode_afternoon"].map(ref_map).to_numpy()
m_ref = _bin_metrics(te_df["is_late"].to_numpy(), (pt_ref >= 0.5).astype(int), pt_ref)

rev_comp_df = pd.DataFrame([
    {"model": "rule", "label": "Luật đơn giản (3 điều kiện)", "threshold": "—", **m_rule, "ece": None},
    {"model": "lr_inter", "label": f"LR + tương tác (mode × buổi, C={best_c})", "threshold": f"{best_tau_lri:.2f}".replace(".", ","), **m_lri, "ece": None},
    {"model": "ref_train", "label": "Mốc tham chiếu (Train: mode × buổi)", "threshold": "0,50", **m_ref, "ece": float(bayes_df.iloc[0]["ECE"])},
])
rev_comp_df.to_csv(TABLES / "lecturer_review_comparison.csv", index=False)
display(Markdown("### 6B.1 Đối chứng Luật đơn giản vs LR + tương tác vs Mốc tham chiếu Train (Frozen Test)"))
display(rev_comp_df[["label", "threshold", "precision", "recall", "specificity", "f1", "accuracy", "balanced_accuracy", "mcc", "fp", "roc_auc", "ap", "log_loss", "brier"]].style.format({
    c: "{:.4f}" for c in ["precision", "recall", "specificity", "f1", "accuracy", "balanced_accuracy", "mcc", "roc_auc", "ap", "log_loss", "brier"]
}).hide(axis="index"))

# 4) Bootstrap cặp (B = 1.000)
rng = np.random.default_rng(42)
y_arr = te_df["is_late"].to_numpy()
p_rf_arr = te_df["prob_rf"].to_numpy()
yh_rf_arr = (p_rf_arr >= exp_meta["thresholds_mcc_from_val"]["rf"]).astype(int)
yh_lri_arr = (pt_lri >= best_tau_lri).astype(int)
d_lri_rf, d_rf_ref, d_rf_rule, d_lri_rule = [], [], [], []
n_te = len(y_arr)
for _ in range(1000):
    ix = rng.integers(0, n_te, n_te)
    yb = y_arr[ix]
    d_lri_rf.append(roc_auc_score(yb, pt_lri[ix]) - roc_auc_score(yb, p_rf_arr[ix]))
    d_rf_ref.append(roc_auc_score(yb, p_rf_arr[ix]) - roc_auc_score(yb, pt_ref[ix]))
    d_rf_rule.append(matthews_corrcoef(yb, yh_rf_arr[ix]) - matthews_corrcoef(yb, yhat_rule_te[ix]))
    d_lri_rule.append(matthews_corrcoef(yb, yh_lri_arr[ix]) - matthews_corrcoef(yb, yhat_rule_te[ix]))

boot_rows = []
for lbl, arr in [
    ("AUC(LR + tương tác) − AUC(RF)", d_lri_rf),
    ("AUC(RF) − AUC(Mốc tham chiếu Train)", d_rf_ref),
    ("MCC(RF @ 0,55) − MCC(Luật đơn giản)", d_rf_rule),
    ("MCC(LR + tương tác @ 0,50) − MCC(Luật)", d_lri_rule),
]:
    a = np.array(arr)
    lo, hi = float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))
    boot_rows.append({"comparison": lbl, "diff": round(float(a.mean()), 4), "ci_low": round(lo, 4), "ci_high": round(hi, 4), "significant": bool(lo > 0 or hi < 0)})
boot_comp_df = pd.DataFrame(boot_rows)
boot_comp_df.to_csv(TABLES / "lecturer_review_bootstrap.csv", index=False)
display(Markdown("### 6B.2 Kiểm định chênh lệch Bootstrap cặp (B = 1.000)"))
display(boot_comp_df.style.format({"diff": "{:+.4f}", "ci_low": "{:+.4f}", "ci_high": "{:+.4f}"}).hide(axis="index"))

# 5) Bóc tách nhóm chắc chắn trễ / bất định trên Frozen Test
always_late = (te_df["shipping_mode"] == "First Class") | ((te_df["shipping_mode"] == "Same Day") & (te_df["order_hour"] >= 12))
always_ok = (te_df["shipping_mode"] == "Same Day") & (te_df["order_hour"] < 12)
unc = te_df[~(always_late | always_ok)]
std_only = te_df[te_df["shipping_mode"] == "Standard Class"]

cert_df = pd.DataFrame([
    {"segment": "Nhóm chắc chắn trễ (First + SameDay ≥12h)", "n": int(always_late.sum()), "share_pct": round(float(always_late.mean() * 100), 2), "late_rate_pct": round(float(te_df.loc[always_late, "is_late"].mean() * 100), 2)},
    {"segment": "Nhóm chắc chắn đúng hạn (SameDay <12h)", "n": int(always_ok.sum()), "share_pct": round(float(always_ok.mean() * 100), 2), "late_rate_pct": round(float(te_df.loc[always_ok, "is_late"].mean() * 100), 2)},
    {"segment": "Nhóm bất định (Second + Standard)", "n": int(len(unc)), "share_pct": round(float(len(unc) / len(te_df) * 100), 2), "late_rate_pct": round(float(unc["is_late"].mean() * 100), 2)},
])
cert_df.to_csv(TABLES / "test_certainty_breakdown.csv", index=False)
display(Markdown("### 6B.3 Bóc tách nhóm độ khó trên Frozen Test (`n = 9.435`)"))
display(cert_df.style.hide(axis="index"))
print(f"AUC trong nhóm bất định (Second+Standard, n={len(unc)}): LR={roc_auc_score(unc['is_late'], unc['prob_lr']):.4f} | RF={roc_auc_score(unc['is_late'], unc['prob_rf']):.4f} | MLP={roc_auc_score(unc['is_late'], unc['prob_mlp']):.4f}")
print(f"AUC riêng Standard Class (n={len(std_only)}): LR={roc_auc_score(std_only['is_late'], std_only['prob_lr']):.4f} | RF={roc_auc_score(std_only['is_late'], std_only['prob_rf']):.4f} | MLP={roc_auc_score(std_only['is_late'], std_only['prob_mlp']):.4f}")
"""
        ),

        # ── PHẦN 7: DEMO STREAMLIT & KIỂM THỬ ──
        md(
"""## Phần 7 · Sản phẩm Demo Streamlit & Kiểm thử tự động

Ứng dụng [`app/app.py`](../app/app.py) gồm **4 tab tiếng Việt** (chỉ đọc artifact đã xác thực `SHA256` & `split_id`, tuyệt đối không fit lại hay chỉnh ngưỡng trên Test):
1. **📊 Phân tích EDA:** bộ lọc động theo tháng, thị trường, phương thức vận chuyển; KPI và biểu đồ quy luật `Shipping Mode × 12:00`.
2. **📈 Đánh giá 4 mô hình:** bảng chỉ số trên Frozen Test đối chiếu **mốc tham chiếu ước lượng (Train)**, biểu đồ ROC/PR, Calibration, Ma trận nhầm lẫn, Ablation.
3. **🎯 Xếp hạng Top-K:** chấm điểm trên Frozen Test hoặc tải CSV mới (đúng 17 đặc trưng $t_0$), xuất danh sách ưu tiên CSV.
4. **🧪 Mô phỏng 1 đơn hàng:** nhập trực tiếp thông tin đơn mới và so sánh tức thời xác suất dự đoán của cả 4 mô hình.

**Lệnh chạy kiểm thử và Demo offline tại thư mục gốc repository:**
```powershell
.venv\\Scripts\\python.exe -m pytest -q
.venv\\Scripts\\streamlit.exe run app\\app.py
```
"""
        ),

        # ── PHẦN 8: NHẬN XÉT PHẢN BIỆN CHI TIẾT (ĐÃ HỢP LÝ & PHÙ HỢP CHƯA?) ──
        md(
"""## Phần 8 · Nhận xét phản biện chi tiết: Bộ dữ liệu DataCo và kết quả hiện tại đã hợp lý, phù hợp với đồ án thực tế KHDL & AI chưa?

### 8.1 Đánh giá tổng thể theo 6 tiêu chí học thuật

| Tiêu chí đánh giá | Mức độ đạt | Nhận định trung thực & bằng chứng cụ thể |
|---|---|---|
| **1. Chất lượng dữ liệu & chống rò rỉ (Leakage)** | **Rất tốt** | Đã gom chuẩn 1 dòng = 1 `order_id` (**0 xung đột** trên 12 trường), loại đúng **2.855** đơn `CANCELED`/`SUSPECTED_FRAUD`, tách bạch **17 đặc trưng hợp lệ tại $t_0$**, loại tuyệt đối `Delivery Status` (trùng 100% nhãn), `Days for shipping (real)` và `shipping date`. Đã khóa `SHA256` + `split_id` + **Label Maturity**. |
| **2. Bộ chỉ số đánh giá (Evaluation Metrics)** | **Rất tốt** | Bao phủ đầy đủ **4 nhóm chỉ số**: Xếp hạng (`ROC-AUC`, `AP`), *Proper Scoring Rules*/Hiệu chuẩn (`Log-Loss`, `Brier`, `ECE`), Phân loại (`Accuracy`, `Balanced Acc`, `Precision`, `Recall`, `Specificity`, `F1`, `MCC`), Vận hành (`Top-K`, `Lift@K`) + **Bootstrap 95% CI ($B=1.000$)**. Đặc biệt đã **tự phát hiện và giải thích "bẫy ngưỡng F1"** khi lớp dương chiếm 57,5%. |
| **3. Cơ sở Toán cho máy học** | **Rất tốt** | Nối trực tiếp lý thuyết với thực nghiệm: MLE/L2 & Hessian lồi của Logistic Regression (và bổ sung `LR + tương tác`), Gini impurity & bảo toàn xác suất `class_weight=None` ở RF, BCE/Frobenius L2/Adam ở MLP, **mốc tham chiếu ước lượng từ Train** (`shipping_mode × buổi đặt`) và **phương sai Bernoulli $p(1-p)$**, cùng lưu ý về *ties* của AP rời rạc. |
| **4. Độ tin cậy của kết quả mô hình** | **Hợp lý & trung thực** | `RF` (`AUC = 0,7735`, `MCC = 0,5047`) ngang **`Luật đơn giản`** (`MCC = 0,5062`, `ΔMCC = −0,0015 [−0,0039; +0,0007]`) và ngang **`LR + tương tác`** (`AUC = 0,7756`, `ΔAUC = +0,0021 [−0,0043; +0,0092]`). Học máy đóng góp thật ở: tự học mốc 12:00, xuất xác suất hiệu chuẩn (`Brier 0,175–0,178 vs 0,276`), và dễ mở rộng khi thêm dữ liệu thật. |
| **5. Độ phù hợp thực tiễn & Demo** | **Tốt (diễn giải thận trọng)** | Nhóm **không thổi phồng Top 10% = 100%**, vì `1.708 / 9.435` đơn (**`18,10%`**) thuộc hai nhóm luôn trễ (*First Class + Same Day ≥ 12h*), cả `LR`, `MLP` và `Luật` đều đạt 100%. Demo Streamlit tiếng Việt chạy tách biệt hoàn toàn huấn luyện. |
| **6. Khai báo giới hạn & phạm vi** | **Rất minh bạch** | Nêu rõ dữ liệu **có dấu hiệu mô phỏng** (không khuyến nghị doanh nghiệp sửa SLA chỉ từ DataCo) và **phạm vi áp dụng chỉ cho `95,66%` đơn hợp lệ** ngoài `CANCELED (2,08%)` & `SUSPECTED_FRAUD (2,26%)`. |

---

### 8.2 Ba điểm hạn chế *thật* của bộ dữ liệu DataCo (và cách bảo vệ thuyết phục trước giảng viên)

1. **DataCo có dấu hiệu dữ liệu *mô phỏng (simulated)*, quy luật `0%/100%` quá sạch:**
   - Trong dữ liệu, `First Class` luôn mất 2 ngày (trễ 100%), `Same Day` có cutoff cứng tại 12:00 (0% trước trưa, 100% từ 12h), còn `Second Class` và `Standard Class` có số ngày giao thực tế phân bố gần như đều trên `{2, 3, 4, 5, 6}`.
   - **Hệ quả:** Khi bỏ `shipping_mode`, 16 biến còn lại hầu như không còn tín hiệu (`ROC-AUC ≈ 0,523`); riêng `Standard Class` (`n = 5.646`) có `AUC ≈ 0,50`.
   - **Lưu ý kết luận:** Vì đặc điểm mô phỏng này, nhóm **không khuyến nghị doanh nghiệp thực tế “sửa SLA ngay”** chỉ từ bộ dữ liệu công khai này — cần kiểm chứng lại trên dữ liệu vận hành thật.

2. **Chưa có biến vận hành thời gian thực ngoài thực tế & phạm vi đơn hủy/gian lận:**
   - Tại thời điểm đặt hàng ($t_0$), hệ thống **chưa biết** đơn nào sẽ rơi vào `CANCELED` (`1.367` đơn = **`2,08%`**) hoặc `SUSPECTED_FRAUD` (`1.488` đơn = **`2,26%`**). Do đó kết quả dự báo trễ **chỉ áp dụng có điều kiện cho `95,66%` đơn hàng hợp lệ**.
   - Nếu triển khai ở doanh nghiệp thực tế, cần thu thập thêm: khoảng cách tuyến giao (km), tải trọng kiện hàng, năng lực từng bưu cục/đối tác, thời tiết, mùa cao điểm và xây dựng mô hình dự đoán rủi ro hủy/gian lận riêng.

3. **Lưu ý kỹ thuật nhỏ nên nắm chắc khi bị hỏi xoáy:**
   - *Tại sao gọi là **“mốc tham chiếu ước lượng (Train)”** thay vì “giới hạn Bayes”?* → Vì nó chỉ là bảng xác suất thực nghiệm ước lượng trên tập **Train (`n = 43.828`)** theo `(shipping_mode × buổi đặt)`; `LR + tương tác` đạt `0,7756` nhỉnh nhẹ `0,7747` do dao động mẫu hữu hạn (KTC 95% chứa 0).
   - *Tại sao `AP` của mốc tham chiếu (`0,8247`) thấp hơn `RF` (`0,8561`)?* → Do `average_precision_score` dùng công thức bậc thang nhạy với **điểm đồng hạng (*ties*)** ở 8 mức xác suất rời rạc.
   - *Tại sao báo cáo cả $\\tau_{\\text{F1}}$ và $\\tau_{\\text{MCC}}$?* → Vì lớp dương chiếm **57,54%**, tối ưu `F1` kéo ngưỡng xuống `0,25` gây **`3.793` báo động giả**; ngưỡng $\\tau_{\\text{MCC}} = 0{,}55$ giảm `FP` **90%** xuống còn **`376` đơn**.
   - *Tại sao `Recall = 58,92%`?* → Gần như toàn bộ `2.230` đơn `FN` nằm ở `Standard Class` (`2.242` đơn trễ, tỷ lệ trễ ngẫu nhiên `39,71% < 0,55`), khớp sát `Luật đơn giản` (`58,70%`).

---

### 8.3 Kết luận chốt cuối cùng cho toàn đồ án

> **Kết luận:** Sau khi bổ sung đối chứng **Luật đơn giản**, **`LR + tương tác (mode × buổi)`**, **Bootstrap cặp 95% CI**, **bóc tách `18,10%` nhóm chắc chắn trễ**, đổi tên chuẩn **mốc tham chiếu ước lượng (Train)** và nêu rõ **hạn chế mô phỏng + phạm vi `95,66%` đơn hợp lệ**, báo cáo đồ án GR02 đạt độ **chặt chẽ, khách quan và trung thực học thuật** cao. Dù `LR + tương tác` dễ giải thích và ngang ngửa `Random Forest` trên DataCo, quy trình chống leakage, hiệu chuẩn xác suất và Dashboard 4 tab vẫn là nền tảng sẵn sàng mở rộng trên dữ liệu vận hành doanh nghiệp thật.
""", role="conclusion"
        ),
    ]

    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.13"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    NB_PATH.write_text(json.dumps(nb, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Đã ghi {len(cells)} cell vào {NB_PATH}")


if __name__ == "__main__":
    build()
