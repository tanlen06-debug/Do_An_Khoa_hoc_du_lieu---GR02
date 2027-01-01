"""Sinh bộ slide HTML tự chứa (single-file offline, 18 slide) TẬP TRUNG CHUYÊN SÂU vào:
  (A) Phân tích bộ dữ liệu thực tế DataCo Smart Supply Chain (3 CSV, 53 cột, phễu lọc, SLA, Shift)
  (B) Đánh giá các mô hình phù hợp nhất với đồ án thực tế Khoa học Dữ liệu
      (Validation tuning, Bẫy ngưỡng F1 vs τ_MCC, ROC/PR vs Bayes Limit, Calibration/ECE,
       Ablation Study chống leakage, XAI, Top-K/Lift@K & Phân tích lỗi lát cắt).

Khác với slides_GR02_DataCo.html (giữ nguyên để tham khảo code/Q&A), bộ slide này
được thiết kế gọn, giàu tương tác (bộ lọc bảng tuning, nút đổi ngưỡng τ_MCC/τ_0.50/τ_F1,
chuyển góc nhìn EDA phân loại), tối ưu cho thuyết trình học thuật & phản biện trực tiếp.

Chạy:
    .venv\\Scripts\\python.exe src\\build_html_slides_focused_dataco.py
"""
from __future__ import annotations

import base64
import html
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "reports" / "tables"
FIGURES = ROOT / "reports" / "figures"
OUT_HTML = ROOT / "reports" / "slides_DataCo_PhanTich_Va_DanhGia_GR02.html"


def img_uri(filename: str) -> str:
    path = FIGURES / filename
    if not path.exists():
        raise FileNotFoundError(f"Thiếu biểu đồ: {path}")
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def vn_num(x: float, dec: int = 4) -> str:
    return f"{x:.{dec}f}".replace(".", ",")


def vn_int(x: int | float) -> str:
    return f"{int(round(x)):,}".replace(",", ".")


def vn_pct(x: float, dec: int = 2) -> str:
    return f"{x * 100:.{dec}f}%".replace(".", ",")


def fig_card(filename: str, caption: str, note: str = "", max_h: str = "") -> str:
    style = f' style="max-height:{max_h}"' if max_h else ""
    note_html = f'<div class="fig-note">{note}</div>' if note else ""
    return (
        f'<figure class="fig-card">'
        f'<img src="{img_uri(filename)}"{style} alt="{html.escape(caption)}" '
        f'onclick="openLightbox(this.src, this.alt)">'
        f'<figcaption>{html.escape(caption)}</figcaption>'
        f'{note_html}'
        f'</figure>'
    )


def html_table(headers: list[str], rows: list[list[str]], hl_row: int | None = None,
               compact: bool = False, extra_cls: str = "") -> str:
    cls = "data-tbl"
    if compact:
        cls += " compact"
    if extra_cls:
        cls += f" {extra_cls}"
    th = "".join(f"<th>{h}</th>" for h in headers)
    trs = []
    for i, r in enumerate(rows):
        rcls = ' class="hl-row"' if hl_row is not None and i == hl_row else ""
        tds = "".join(f"<td>{c}</td>" for c in r)
        trs.append(f"<tr{rcls}>{tds}</tr>")
    return f'<div class="tbl-wrap"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'


def slide_wrap(idx: int, total: int, section_tag: str, badge: str, title: str, body: str,
               notes: str, dark: bool = False, subtitle: str = "") -> str:
    cls = "slide dark" if dark else "slide"
    if dark and idx == 1:
        header_html = ""
        title_html = ""
    else:
        sub_html = f'<div class="slide-sub">{subtitle}</div>' if subtitle else ""
        header_html = (
            f'<div class="slide-hdr">'
            f'<span class="badge {section_tag}">{badge}</span>'
            f'<span class="hdr-right">GR02 · DataCo Smart Supply Chain · split_id: 5fecbc70414ee4d77635</span>'
            f'</div>'
        )
        title_html = f'<h2 class="slide-title">{title}</h2>{sub_html}'
    ftr = (
        f'<div class="slide-ftr">'
        f'<span>UTH · Đồ án thực tế KHDL &amp; AI (012012710702) · Nhóm 02</span>'
        f'<span>Slide {idx} / {total}</span>'
        f'</div>'
    )
    return (
        f'<section class="{cls}" data-slide="{idx}" data-part="{section_tag}" data-notes="{html.escape(notes)}">'
        f'{header_html}{title_html}<div class="slide-body">{body}</div>{ftr}'
        f'</section>'
    )


def build_eda_cat_json() -> str:
    datasets = {}
    specs = [
        ("market", "Thị trường giao hàng (5 vùng)", "market"),
        ("payment", "Phương thức thanh toán (4 loại)", "payment_type"),
        ("segment", "Phân khúc khách hàng (3 nhóm)", "customer_segment"),
        ("value", "Nhóm giá trị đơn USD (5 mức)", "value_group"),
    ]
    files = {
        "market": "eda_market.csv",
        "payment": "eda_payment_type.csv",
        "segment": "eda_customer_segment.csv",
        "value": "eda_order_value_group.csv",
    }
    for key, label, col in specs:
        df = pd.read_csv(TABLES / files[key])
        datasets[key] = {
            "label": label,
            "items": [
                {
                    "name": str(r[col]),
                    "orders": int(r["orders"]),
                    "late": int(r["late_orders"]),
                    "rate": round(float(r["late_rate"]) * 100, 2),
                }
                for _, r in df.iterrows()
            ],
        }
    return json.dumps(datasets, ensure_ascii=False)


def build_threshold_json(test_mcc: pd.DataFrame, test_050: pd.DataFrame, test_f1: pd.DataFrame) -> str:
    order = ["dummy", "lr", "rf", "mlp"]
    labels = {
        "dummy": "Dummy (Prior)",
        "lr": "Logistic Regression (L2)",
        "rf": "Random Forest ★",
        "mlp": "MLP Neural Net",
    }
    modes = {}
    for mode_key, df, desc in [
        ("mcc", test_mcc, "Khuyến nghị vận hành — chọn ngưỡng tối ưu MCC trên Validation (cân bằng cả TP và TN)"),
        ("t050", test_050, "Ngưỡng lý thuyết mặc định τ = 0,50 (tham chiếu so sánh công bằng với Bayes Limit)"),
        ("f1", test_f1, "Minh họa Bẫy ngưỡng F1 — tối ưu F1 bị kéo xuống 0,10–0,30 làm bùng nổ báo động giả (FP)"),
    ]:
        rows = []
        for m in order:
            r = df.loc[m]
            rows.append({
                "model": m,
                "label": labels[m],
                "tau": vn_num(float(r["threshold"]), 2),
                "acc": vn_num(float(r["accuracy"]), 4),
                "bacc": vn_num(float(r["balanced_accuracy"]), 4),
                "prec": vn_num(float(r["precision"]), 4),
                "rec": vn_num(float(r["recall"]), 4),
                "spec": vn_num(float(r["specificity"]), 4),
                "f1": vn_num(float(r["f1"]), 4),
                "mcc": vn_num(float(r["mcc"]), 4),
                "tp": vn_int(r["TP"]),
                "fp": vn_int(r["FP"]),
                "fn": vn_int(r["FN"]),
                "tn": vn_int(r["TN"]),
            })
        modes[mode_key] = {"desc": desc, "rows": rows}
    return json.dumps(modes, ensure_ascii=False)


def main() -> None:
    data_manifest = json.loads((PROCESSED / "data_manifest.json").read_text(encoding="utf-8"))
    split_meta = json.loads((PROCESSED / "split_metadata.json").read_text(encoding="utf-8"))

    clean_df = pd.read_csv(TABLES / "cleaning_summary.csv")
    del_audit = pd.read_csv(TABLES / "delivery_status_label_audit.csv")
    num_df = pd.read_csv(TABLES / "eda_numeric_overview.csv")
    sla_df = pd.read_csv(TABLES / "eda_sla_cutoff.csv")
    tuning_df = pd.read_csv(TABLES / "validation_tuning_log.csv")
    test_f1 = pd.read_csv(TABLES / "model_metrics.csv").set_index("model")
    test_mcc = pd.read_csv(TABLES / "model_metrics_mcc.csv").set_index("model")
    test_050 = pd.read_csv(TABLES / "model_metrics_t050.csv").set_index("model")
    boot_ci = pd.read_csv(TABLES / "test_bootstrap_ci.csv").set_index("model")
    cal_df = pd.read_csv(TABLES / "calibration_metrics.csv").set_index("model")
    bayes = pd.read_csv(TABLES / "bayes_limit.csv").iloc[0]
    ab_df = pd.read_csv(TABLES / "ablation_metrics.csv")
    topk_df = pd.read_csv(TABLES / "topk_analysis.csv")
    err_df = pd.read_csv(TABLES / "error_analysis_segments.csv")
    shift_df = pd.read_csv(TABLES / "temporal_shift_summary.csv")

    eda_cat_json = build_eda_cat_json()
    threshold_json = build_threshold_json(test_mcc, test_050, test_f1)

    slides: list[tuple[str, str, str, str, str, bool, str]] = []

    # ── SLIDE 1: TRANG BÌA ──
    slides.append((
        "cover", "BÌA", "",
        f"""
        <div class="cover">
          <div class="cover-uni">BỘ XÂY DỰNG · TRƯỜNG ĐẠI HỌC GIAO THÔNG VẬN TẢI TP.HCM · VIỆN ĐÀO TẠO CHẤT LƯỢNG CAO</div>
          <div class="cover-pill">ĐỒ ÁN THỰC TẾ KHOA HỌC DỮ LIỆU &amp; AI · CHUYÊN ĐỀ DỮ LIỆU &amp; ĐÁNH GIÁ MÔ HÌNH</div>
          <h1 class="cover-title">Phân tích bộ dữ liệu thực tế DataCo<br>&amp; Đánh giá mô hình dự đoán giao hàng trễ</h1>
          <div class="cover-sub">
            Từ kiểm toán <strong>3 tệp CSV · 180.519 dòng · 53 cột</strong> đến đánh giá độc lập <strong>4 mô hình</strong><br>
            (Dummy · Logistic Regression · Random Forest · MLP) theo chuẩn thực nghiệm Khoa học Dữ liệu
          </div>
          <div class="cover-kpis">
            <div class="ck"><div class="ck-v">{vn_int(data_manifest['model_ready_orders'])}</div><div class="ck-l">Đơn hàng hợp lệ (57,31% trễ)</div></div>
            <div class="ck"><div class="ck-v">{vn_num(test_mcc.loc['rf','ROC_AUC'])}</div><div class="ck-l">RF ROC-AUC (Bayes {vn_num(bayes['ROC_AUC'])})</div></div>
            <div class="ck"><div class="ck-v">{vn_num(test_mcc.loc['rf','AP'])}</div><div class="ck-l">RF AP (ΔAP +{vn_num(test_mcc.loc['rf','AP'] - test_mcc.loc['dummy','AP'])})</div></div>
            <div class="ck"><div class="ck-v">{vn_num(test_mcc.loc['rf','mcc'])}</div><div class="ck-l">RF MCC (τ_MCC = 0,55)</div></div>
          </div>
          <div class="cover-meta">
            <span><strong>GVHD:</strong> TS. Trần Thế Vinh</span>
            <span><strong>Mã HP:</strong> 012012710702</span>
            <span><strong>Nhóm:</strong> Nhóm 02 (GR02)</span>
            <span><strong>Frozen Test:</strong> n = {vn_int(split_meta['n_test'])}</span>
          </div>
          <div class="cover-hint">Phím <b>→ / ← / Space</b> chuyển slide · <b>N</b> lời thoại · <b>G</b> lưới xem nhanh · <b>F</b> toàn màn hình · <b>Click ảnh</b> phóng to · <b>Ctrl+P</b> xuất PDF</div>
        </div>
        """,
        "Chào Thầy/Cô! Bộ slide này tập trung hoàn toàn vào hai trụ cột quan trọng nhất của một đồ án thực tế Khoa học Dữ liệu: (1) hiểu sâu và làm sạch đúng bản chất bộ dữ liệu DataCo, và (2) đánh giá 4 mô hình một cách trung thực, chặt chẽ, chống rò rỉ và gắn với giá trị vận hành.",
        True, "",
    ))

    # ── SLIDE 2: LỘ TRÌNH 2 PHẦN & THÀNH VIÊN ──
    members = [
        ("1", "Dư Tấn Lên", "096206004014", "Nhóm trưởng · Ch1, Ch6, MLP & Dashboard"),
        ("2", "Lê Thị Ngọc Lan", "079306017714", "Ch2 Lý thuyết Toán–ML · Random Forest ★"),
        ("3", "Huỳnh Thị Lam Linh", "089306002004", "Ch3 Dữ liệu DataCo, EDA & Leakage Audit"),
        ("4", "Võ Trúc Chi", "052306005167", "Ch4 Temporal Split, Dummy & chọn Champion"),
        ("5", "Nguyễn Lương Vĩnh Chi", "054306005382", "Ch5 Frozen Test, Calibration, Top-K & Lỗi"),
    ]
    mem_html = "".join(
        f'<div class="mem-row"><div class="mem-av">{m[0]}</div>'
        f'<div class="mem-info"><strong>{m[1]}</strong> <span class="mem-id">({m[2]})</span>'
        f'<div class="mem-role">{m[3]}</div></div><div class="mem-pct">100%</div></div>'
        for m in members
    )
    slides.append((
        "intro", "LỘ TRÌNH & NHÓM", "Cấu trúc trình bày 2 phần trọng tâm & Thành viên Nhóm 02",
        f"""
        <div class="two-col" style="grid-template-columns:1.15fr 0.85fr">
          <div class="stack">
            <div class="pillar-card part-a">
              <div class="pillar-hdr"><span>PHẦN A · SLIDE 3–9</span><strong>Phân tích bộ dữ liệu thực tế DataCo</strong></div>
              <ul class="tight">
                <li>Kiểm kê <strong>3 tệp CSV</strong> gốc &amp; lý do vượt trội hoàn toàn so với Olist cũ</li>
                <li>Phễu làm sạch <code>180.519 → 65.752 → 62.897</code> &amp; kiểm toán <strong>0 xung đột</strong></li>
                <li>Phân loại <strong>53 cột gốc</strong> → chọn đúng <strong>17 đặc trưng sạch tại t₀</strong></li>
                <li>Thống kê 11 biến số, 4 chiều phân loại &amp; phát hiện <strong>SLA cutoff 12:00</strong></li>
                <li>Tính dừng 37 tháng, 23 vùng, <strong>Temporal Split</strong> &amp; <strong>Distribution Shift</strong></li>
              </ul>
            </div>
            <div class="pillar-card part-b">
              <div class="pillar-hdr"><span>PHẦN B · SLIDE 10–17</span><strong>Đánh giá mô hình chuẩn Khoa học Dữ liệu</strong></div>
              <ul class="tight">
                <li>Khung <strong>4 tầng chỉ số</strong> &amp; kiến trúc 4 mô hình dùng chung <code>split_id</code></li>
                <li>Tinh chỉnh <strong>18 cấu hình</strong> trên Validation &amp; hội tụ MLP (Early Stopping)</li>
                <li><strong>Bẫy ngưỡng F1</strong> vs <strong>ngưỡng tối ưu MCC</strong> (tương tác đổi trực tiếp!)</li>
                <li>ROC/PR + <strong>Bootstrap 95% CI</strong> vs <strong>Bayes Limit</strong> &amp; Hiệu chuẩn ECE/Brier</li>
                <li><strong>Ablation Study</strong> chống leakage, XAI, <strong>Top-K / Lift@K</strong> &amp; 5 ngành mới</li>
              </ul>
            </div>
          </div>
          <div class="panel">
            <h3>Nhóm 02 (GR02) — Đóng góp 100% mỗi thành viên</h3>
            <div class="mem-list">{mem_html}</div>
            <div class="mini-note"><strong>Kiểm chứng tái lập:</strong> mọi số liệu lấy trực tiếp từ <code>reports/tables/*.csv</code>, mã nguồn mở trên GitHub, bộ kiểm thử tự động <strong>pytest 20/20 passed</strong>.</div>
          </div>
        </div>
        """,
        "Trình bày nhanh bố cục 2 phần rõ ràng: 7 slide đầu mổ xẻ bộ dữ liệu thực tế DataCo; 8 slide sau đánh giá mô hình đúng chuẩn Khoa học Dữ liệu. Cả 5 thành viên đều hoàn thành 100% khối lượng công việc.",
        False, "Thời lượng gợi ý: ~10 phút (Phần A: 4 phút · Phần B: 5 phút · Kết luận: 1 phút)",
    ))

    # ── SLIDE 3: KIỂM KÊ 3 FILE CSV & SO SÁNH OLIST ──
    csv_rows = [
        ["<strong>DataCoSupplyChainDataset.csv</strong>", "91,47 MB", "180.519 × 53", "<code>latin1</code>", '<span class="pill-ok">★ Chính · Bắt buộc ETL</span>'],
        ["DescriptionDataCoSupplyChain.csv", "3,4 KB", "53 × 2", "<code>utf-8</code>", '<span class="pill-info">Từ điển cột (audit)</span>'],
        ["tokenized_access_logs.csv", "91,02 MB", "469.977 × 8", "<code>utf-8</code>", '<span class="pill-muted">Clickstream (không nối)</span>'],
    ]
    slides.append((
        "data", "PHẦN A · KIỂM KÊ DỮ LIỆU", "Tổng quan 3 tệp CSV DataCo & Lý do thay thế Olist cũ",
        f"""
        <div class="two-col" style="grid-template-columns:1.05fr 0.95fr">
          <div class="stack">
            <div class="panel">
              <h3>Gói dữ liệu gốc Kaggle / Mendeley (3 tệp CSV · ~182,5 MiB)</h3>
              {html_table(["Tệp CSV", "Dung lượng", "Kích thước", "Mã hóa", "Vai trò trong đồ án"], csv_rows, hl_row=0, compact=True)}
              <div class="mini-note"><strong>Vì sao không dùng <code>tokenized_access_logs.csv</code>?</strong> Đây là log truy cập web ẩn danh (<code>ip, url, Product, Date</code>), hoàn toàn <strong>không có khóa <code>Order Id</code> hay <code>Customer Id</code></strong> để ghép với nhãn giao trễ.</div>
            </div>
            <div class="panel accent-left">
              <h3>Đối chiếu Olist cũ vs DataCo mới</h3>
              <ul class="tight">
                <li><strong>Bảng dữ liệu:</strong> Olist nối 9 file phức tạp → DataCo gọn trong <strong>1 bảng chính 53 cột</strong>.</li>
                <li><strong>Cân bằng nhãn:</strong> Olist <strong>4,28%</strong> trễ (quá lệch) → DataCo <strong>57,31%</strong> trễ (entropy cao ≈ 0,985 bit).</li>
                <li><strong>Tín hiệu dự báo (ΔAP):</strong> Olist RF <strong>+0,0040</strong>, MLP <strong>−0,0033</strong> → DataCo RF <strong>+0,2807</strong> (~70× mạnh hơn!).</li>
              </ul>
            </div>
          </div>
          <div>
            {fig_card("ch06_olist_vs_dataco.png", "Hình 1. Bằng chứng định lượng chuyển đổi từ Olist sang DataCo", "Khung phải trừ Dummy AP để loại bỏ ảnh hưởng của tỷ lệ lớp nền — DataCo học tín hiệu thật vượt trội.")}
          </div>
        </div>
        """,
        "Giải thích rành mạch: gói DataCo gốc có 3 file CSV (~650k dòng nếu tính cả clickstream web), nhưng chỉ duy nhất DataCoSupplyChainDataset.csv (180.519×53) là cần tiền xử lý cho bài toán dự đoán giao trễ. Nhấn mạnh ΔAP khử ảnh hưởng tỷ lệ lớp nền.",
        False, "DOI gốc: 10.17632/8gx2fvg2k6.5 · Kaggle: shashwatwork/dataco-smart-supply-chain-for-big-data-analysis",
    ))

    # ── SLIDE 4: PHỄU LÀM SẠCH & KIỂM TOÁN NHÃN ──
    clean_rows = [[str(r["step"]), vn_int(r["rows"]), str(r["note"])] for _, r in clean_df.iterrows()]
    del_rows = [[str(r["Delivery Status"]), vn_int(r["0"]), vn_int(r["1"]), vn_int(r["All"])] for _, r in del_audit.iterrows()]
    slides.append((
        "data", "PHẦN A · TIỀN XỬ LÝ & NHÃN", "Phễu làm sạch dữ liệu & Phát hiện 2.855 đơn gắn nhầm nhãn",
        f"""
        <div class="two-col" style="grid-template-columns:1.08fr 0.92fr">
          <div class="stack">
            <div class="panel">
              <h3>Phễu ETL: từ dòng sản phẩm (order-item) về đơn hàng (order_id)</h3>
              {html_table(["Bước xử lý", "Số dòng", "Kết quả kiểm toán"], clean_rows, hl_row=3, compact=True)}
              <div class="stat-strip">
                <div class="ss-item"><strong>0 / 65.752</strong><span>xung đột ở 12 trường cấp đơn</span></div>
                <div class="ss-item warn"><strong>2.855 đơn</strong><span>hủy/gian lận bị gán nhầm y=0</span></div>
                <div class="ss-item ok"><strong>57,31%</strong><span>tỷ lệ trễ sau làm sạch</span></div>
              </div>
            </div>
            <div class="panel">
              <h3>Kiểm toán <code>Delivery Status</code> ↔ <code>Late_delivery_risk</code> (rò rỉ 100%)</h3>
              {html_table(["Delivery Status", "y = 0", "y = 1", "Tổng dòng item"], del_rows, hl_row=1, compact=True)}
              <div class="mini-note"><strong>CANCELED</strong> (1.367 đơn / 3.692 item) &amp; <strong>SUSPECTED_FRAUD</strong> (1.488 đơn / 4.062 item) đều nằm ở <code>Shipping canceled</code> với <code>y=0</code> → bắt buộc loại khỏi tập mô hình!</div>
            </div>
          </div>
          <div>
            {fig_card("ch03_label_balance.png", "Hình 2. Cân bằng nhãn trước (65.752) và sau (62.897) lọc hủy & gian lận", "Sau khi làm sạch nhãn, bài toán giữ nguyên 36.048 đơn trễ (57,3%) và 26.849 đơn đúng hạn (42,7%).")}
          </div>
        </div>
        """,
        "Nhấn mạnh 2 lỗi chí mạng nếu sinh viên bỏ qua bước này: (1) không gom Order Id sẽ làm nhân bản đơn hàng và rò rỉ Train-Test; (2) giữ lại 2.855 đơn hủy/gian lận sẽ làm sai nghĩa xác suất giao trễ.",
        False, "Đọc bảng thô bắt buộc với encoding='latin1' để tránh lỗi ký tự địa danh tiếng Pháp/Tây Ban Nha.",
    ))

    # ── SLIDE 5: KIỂM TOÁN 53 CỘT → 17 ĐẶC TRƯNG SẠCH ──
    col_bar_segments = [
        ("17 biến nguồn → X(t₀)", 17, "#059669", "8 cột số gom cấp đơn + 6 phân loại + order_date + Order Item Id + Category Name (tạo 17 đặc trưng)"),
        ("1 khóa gom đơn", 1, "#0284c7", "Order Id: chỉ dùng gom 180.519 → 65.752 đơn"),
        ("4 rò rỉ / hậu nghiệm / lọc y", 4, "#dc2626", "Delivery Status, days_real, shipping_date, Order Status"),
        ("1 đa cộng tuyến", 1, "#d97706", "Days for shipment (scheduled) khớp 1-1 Shipping Mode"),
        ("2 thiếu nặng (100% / 86%)", 2, "#7c3aed", "Product Description (100% null), Order Zipcode (86,24% null)"),
        ("3 lợi nhuận đối soát", 3, "#ea580c", "Benefit per order, Order Profit, Profit Ratio"),
        ("25 PII / hằng / URL / ID / địa lý", 25, "#64748b", "Email/Password/Tên/Đường, Product Status=0, ảnh, 3.597 city..."),
    ]
    bar_html = "".join(
        f'<div class="seg-item" style="flex:{s[1]};background:{s[2]}" title="{s[0]}: {s[3]}">{s[1]}</div>'
        for s in col_bar_segments
    )
    legend_html = "".join(
        f'<div class="leg-card"><span class="leg-dot" style="background:{s[2]}"></span><div><strong>{s[0]}</strong><div class="leg-desc">{s[3]}</div></div></div>'
        for s in col_bar_segments
    )
    feat_rows = [
        ["<strong>11 đặc trưng số</strong><br>(StandardScaler)", "<code>order_month</code>, <code>order_weekday</code>, <code>order_hour</code>, <code>n_items</code>, <code>total_quantity</code>, <code>total_sales</code>, <code>total_order_value</code>, <code>total_discount</code>, <code>avg_discount_rate</code>, <code>avg_unit_price</code>, <code>n_categories</code>"],
        ["<strong>6 đặc trưng phân loại</strong><br>(OneHotEncoder)", "<code>shipping_mode</code> (4), <code>payment_type</code> (4), <code>customer_segment</code> (3), <code>market</code> (5), <code>order_region</code> (23), <code>primary_department</code> (11 → unseen ở Test!)"],
        ["<strong>Tổng sau Fit Train-only</strong>", "<strong>17 đặc trưng gốc → 56 cột số hóa</strong> (<code>SimpleImputer</code> + <code>StandardScaler</code> + <code>OHE handle_unknown='ignore'</code> chỉ <code>.fit()</code> trên Train)"],
    ]
    slides.append((
        "data", "PHẦN A · KIỂM TOÁN 53 CỘT", "Phân loại 53 cột gốc: Chống rò rỉ dữ liệu & Chọn 17 đặc trưng tại t₀",
        f"""
        <div class="panel" style="margin-bottom:10px">
          <h3>Phân bổ toàn bộ 53 cột gốc của <code>DataCoSupplyChainDataset.csv</code> (tổng = 53 cột)</h3>
          <div class="seg-bar">{bar_html}</div>
          <div class="leg-grid">{legend_html}</div>
        </div>
        <div class="two-col" style="grid-template-columns:1.1fr 0.9fr">
          <div class="panel">
            <h3>Danh sách trắng (Whitelist) 17 đặc trưng sạch tại <code>t₀ = order_date</code></h3>
            {html_table(["Nhóm", "Chi tiết biến đầu vào mô hình"], feat_rows, hl_row=2, compact=True)}
          </div>
          <div>
            {fig_card("diag_pipeline_overview.png", "Hình 3. Kiến trúc tách nhánh X(t₀) và nhãn hồi cứu y", "Khóa chống leakage tuyệt đối: không một biến hậu nghiệm nào được phép đi vào X.", max_h="230px")}
          </div>
        </div>
        """,
        "Cho giảng viên thấy nhóm đã kiểm toán TOÀN BỘ 53 cột chứ không chọn bừa: 4 cột hậu nghiệm/lọc nhãn bị cấm tuyệt đối, 2 cột thiếu nặng (100% và 86,2%), 25 cột PII/hằng/cardinality cao bị loại, chỉ giữ đúng 17 đặc trưng có thật tại giây đặt đơn.",
        False, "Thiếu dữ liệu nhỏ lẻ duy nhất ở cột bỏ: Customer Lname (8 null), Customer Zipcode (3 null). 17 biến sạch đều 0 null!",
    ))

    # ── SLIDE 6: THỐNG KÊ MÔ TẢ 11 BIẾN SỐ & 4 CHIỀU PHÂN LOẠI (TƯƠNG TÁC) ──
    vn_feat_label = {
        "order_month": "Tháng đặt (1–12)",
        "order_weekday": "Thứ (0=T2..6=CN)",
        "order_hour": "Giờ đặt (0–23h)",
        "n_items": "Số dòng SP/đơn",
        "total_quantity": "Tổng SL SP/đơn",
        "total_sales": "Doanh thu (USD)",
        "total_order_value": "Giá trị sau CK (USD)",
        "total_discount": "Tiền CK (USD)",
        "avg_discount_rate": "Tỷ lệ CK TB",
        "avg_unit_price": "Đơn giá TB (USD)",
        "n_categories": "Số danh mục/đơn",
    }
    num_rows = []
    for _, r in num_df.iterrows():
        f = str(r["feature"])
        dec = 3 if f == "avg_discount_rate" else (1 if f in {"total_sales", "total_order_value", "total_discount", "avg_unit_price"} else 2)
        num_rows.append([
            f"<code>{f}</code>",
            vn_num(float(r["mean"]), dec),
            vn_num(float(r["std"]), dec),
            vn_num(float(r["min"]), dec),
            vn_num(float(r["50%"]), dec),
            vn_num(float(r["max"]), dec),
        ])
    slides.append((
        "data", "PHẦN A · THỐNG KÊ MÔ TẢ", "Chân dung 11 đặc trưng số & Phân bố tỷ lệ trễ theo các biến phụ",
        f"""
        <div class="two-col" style="grid-template-columns:1.12fr 0.88fr">
          <div class="panel">
            <h3>Thống kê mô tả 11 biến số trên 62.897 đơn hợp lệ (0 missing)</h3>
            {html_table(["Biến số", "TB", "Độ lệch chuẩn", "Min", "Trung vị", "Max"], num_rows, compact=True)}
            <div class="mini-note"><strong>Nhận xét phân phối:</strong> <code>total_sales</code>/<code>total_order_value</code>/<code>avg_unit_price</code> lệch phải mạnh (max 3.450 USD) → cần <code>StandardScaler</code> cho LR &amp; MLP.</div>
          </div>
          <div class="panel">
            <h3>Tỷ lệ giao trễ theo chiều phân loại phụ (bấm chuyển góc nhìn!)</h3>
            <div class="tab-bar" id="edaTabs">
              <button class="tab-btn active" onclick="renderEdaCat('market', this)">Thị trường (5)</button>
              <button class="tab-btn" onclick="renderEdaCat('payment', this)">Thanh toán (4)</button>
              <button class="tab-btn" onclick="renderEdaCat('segment', this)">Khách hàng (3)</button>
              <button class="tab-btn" onclick="renderEdaCat('value', this)">Giá trị đơn (5)</button>
            </div>
            <div id="edaCatSubtitle" class="mini-sub"></div>
            <div id="edaCatBars" class="cat-bars"></div>
            <div class="mini-note ok-note"><strong>Phát hiện nhất quán:</strong> Mọi thị trường, hình thức thanh toán, phân khúc KH và nhóm giá trị đơn đều <strong>phẳng quanh 56,5%–57,7%</strong> → tín hiệu dự báo KHÔNG nằm ở quy mô tiền hay kênh thanh toán!</div>
          </div>
        </div>
        """,
        "Bạn có thể bấm trực tiếp 4 nút tab để cho thầy/cô thấy dù cắt theo thị trường, thanh toán, phân khúc khách hàng hay giá trị đơn hàng, tỷ lệ trễ vẫn phẳng lì quanh 57,3% — mở đường tự nhiên sang Slide 7 tìm biến thực sự quyết định.",
        False, "Trung bình đơn hàng: 2,75 dòng SP · 5,84 sản phẩm · 503,1 USD sau chiết khấu · chiết khấu TB 10,2%.",
    ))

    # ── SLIDE 7: PHÁT HIỆN CỐT LÕI SLA & CUTOFF 12:00 ──
    sla_rows = []
    for _, r in sla_df.iterrows():
        khung = "Sáng (00–11h)" if int(r["is_afternoon"]) == 0 else "Chiều/Tối (12–23h)"
        real_rng = f"{int(r['days_real_min'])}" if int(r["days_real_min"]) == int(r["days_real_max"]) else f"{int(r['days_real_min'])}–{int(r['days_real_max'])}"
        rate = float(r["late_rate"])
        badge_r = f'<strong style="color:#dc2626">100,0%</strong>' if rate == 1.0 else (f'<strong style="color:#059669">0,0%</strong>' if rate == 0.0 else vn_pct(rate, 1))
        sla_rows.append([str(r["shipping_mode"]), khung, vn_int(r["orders"]), str(int(r["days_scheduled"])), real_rng, badge_r])
    slides.append((
        "data", "PHẦN A · PHÁT HIỆN CỐT LÕI", "Quy luật SLA ẩn: Tương tác phi tuyến Shipping Mode × mốc giờ 12:00",
        f"""
        <div class="two-col" style="grid-template-columns:1fr 1fr">
          <div>{fig_card("ch03_sla_cutoff.png", "Hình 4. Tỷ lệ giao trễ theo Shipping Mode × khung giờ", "Same Day tách đôi tuyệt đối 0% (sáng) vs 100% (chiều)! First Class luôn trễ 100%.", max_h="230px")}</div>
          <div>{fig_card("ch03_order_hour.png", "Hình 5. Bước nhảy hàm bậc thang tại đúng 12:00", "11h: 53,74% → 12h: 62,28% (+8,54 điểm % toàn cục chỉ trong 1 giờ!).", max_h="230px")}</div>
        </div>
        <div class="panel" style="margin-top:8px">
          <h3>Bảng xác suất thực nghiệm gốc <code>P(trễ | Shipping Mode, Khung giờ)</code> — bằng chứng dữ liệu mô phỏng</h3>
          {html_table(["Gói vận chuyển", "Khung giờ đặt", "Số đơn", "Hẹn (ngày)", "Thực tế (ngày)", "Tỷ lệ trễ"], sla_rows, compact=True)}
        </div>
        """,
        "Đây là phát hiện EDA quan trọng nhất toàn đồ án! Second Class và Standard Class có số ngày giao thực tế trải đều ngẫu nhiên {2,3,4,5,6} (nguyên nhân tồn tại sai số bất khả giảm ở Slide 13 & 17), còn Same Day chứa bước nhảy cutoff đúng 12:00 trưa.",
        False, "Hệ quả Toán–ML: tương tác phi tuyến mode × is_afternoon giải thích vì sao LR thuần thua RF/MLP.",
    ))

    # ── SLIDE 8: TÍNH DỪNG 37 THÁNG & 23 KHU VỰC ──
    slides.append((
        "data", "PHẦN A · THỜI GIAN & ĐỊA LÝ", "Xu hướng 37 tháng (tính dừng Y) & Biến thiên 23 khu vực giao hàng",
        f"""
        <div class="two-col">
          <div class="stack">
            {fig_card("ch03_monthly.png", "Hình 6. Sản lượng & tỷ lệ trễ 37 tháng (01/2015–01/2018)", "Đường đỏ phẳng quanh 55,0%–59,9% → không có concept drift mạnh về tỷ lệ nền.")}
            <div class="mini-card">
              <strong>Đọc đúng biểu đồ 2 trục Y:</strong> 4 tháng cuối (10/2017–01/2018) sản lượng tăng vọt lên <strong>1.956–2.037 đơn/tháng</strong> (từ ~1.650), nhưng tỷ lệ trễ vẫn ổn định <strong>56,3%–58,7%</strong>.
            </div>
          </div>
          <div class="stack">
            {fig_card("ch03_order_region.png", "Hình 7. Tỷ lệ trễ theo 23 khu vực Order Region", "Trung bình toàn cục 57,3% (đường đỏ đứt) — biên độ hẹp ±3–4%.")}
            <div class="mini-card">
              <strong>Lưu ý phương sai cỡ mẫu nhỏ:</strong> Central Africa (60,04%, <em>n=533</em>) &amp; Canada (52,58%, <em>n=291</em>) có sai số chuẩn <strong>SE ≈ 2,1–2,9%</strong> → lý giải vì sao cần chuẩn hóa <strong>L2 (Ridge)</strong> và không đưa 3.597 thành phố vào mô hình.
            </div>
          </div>
        </div>
        """,
        "Tách bạch khái niệm: trục phải Hình 6 phóng ở dải 40–75% nên nhìn dao động nhẹ nhưng thực chất là chuỗi dừng (mean stationary). Ở Hình 7, biến địa lý chỉ mang tác động phụ yếu.",
        False, "Order Region lớn nhất: Western Europe (9.563 đơn, 58,4%), Central America (9.001 đơn, 57,3%).",
    ))

    # ── SLIDE 9: TEMPORAL SPLIT, LABEL MATURITY & DISTRIBUTION SHIFT ──
    shift_rows = [
        [
            "Train" if str(r["split"]) == "train" else ("Validation" if str(r["split"]) == "validation" else "Frozen Test"),
            vn_int(r["n"]),
            vn_pct(float(r["late_rate"]), 2),
            "199" if r["split"] == "train" else ("193" if r["split"] == "validation" else "0 (khóa cuối)"),
            str(r["markets"]),
            f"<strong>{int(r['unseen_depts_vs_train'])} mới (48,2%)</strong>" if int(r["unseen_depts_vs_train"]) > 0 else "0",
        ]
        for _, r in shift_df.iterrows()
    ]
    slides.append((
        "data", "PHẦN A · THIẾT KẾ THỰC NGHIỆM", "Temporal Split 70/15/15, Label Maturity & Distribution Shift thực tế",
        f"""
        <div class="two-col" style="grid-template-columns:0.95fr 1.05fr">
          <div>{fig_card("diag_temporal_split_flow.png", "Hình 8. Cơ chế lọc Label Maturity chống rò rỉ biên cắt", "Loại 392 đơn đặt trước Cutoff nhưng giao xong sau Cutoff (199 Train + 193 Val).", max_h="230px")}</div>
          <div>{fig_card("temporal_split.png", "Hình 9. Phân bố Train / Validation / Test theo dòng thời gian", "Test từ 05/09/2017–31/01/2018 (n = 9.435); 2 cột giao nhau cắt đúng timestamp.", max_h="230px")}</div>
        </div>
        <div class="panel" style="margin-top:8px">
          <h3>Kiểm toán dịch chuyển phân phối (Covariate Shift) giữa 3 tập — khóa SHA256</h3>
          {html_table(["Tập dữ liệu", "Số đơn (n)", "Tỷ lệ trễ", "Loại chưa trưởng thành", "Thị trường có mặt", "Ngành hàng chưa thấy ở Train"], shift_rows, hl_row=2, compact=True)}
        </div>
        """,
        "Thay vì random K-Fold (nhìn trước tương lai), nhóm chia theo thời gian 70/15/15 kèm kiểm soát Label Maturity. Bất ngờ thú vị: DataCo tự nhiên có Covariate Shift rất nặng (Test chỉ còn Europe & Pacific Asia, kèm 5 ngành hàng MỚI chiếm 48,2% Test = 4.548 đơn) — phép thử hoàn hảo cho OHE handle_unknown='ignore'.",
        False, "Train: 2015-01-01→2017-03-16 · Val: 2017-03-16→2017-09-04 · Test: 2017-09-05→2018-01-31 · 62.505 đơn dùng.",
    ))

    # ── SLIDE 10: KHUNG ĐÁNH GIÁ CHUẨN KHDL & KIẾN TRÚC 4 MÔ HÌNH ──
    framework_rows = [
        ["<strong>1. Xếp hạng (không ngưỡng)</strong>", "<code>ROC-AUC</code>, <code>AP (PR-AUC)</code>, <code>Bootstrap 95% CI</code>", "Đánh giá năng lực tách lớp toàn cục, miễn nhiễm với việc chọn ngưỡng τ."],
        ["<strong>2. Xác suất &amp; Hiệu chuẩn</strong>", "<code>Log-Loss</code>, <code>Brier Score</code>, <code>ECE (10 bins)</code>", "Proper Scoring Rules: nói 80% trễ thì thực tế phải ~80% mới tin được để ra quyết định."],
        ["<strong>3. Phân loại tại ngưỡng τ</strong>", "<code>MCC</code>, <code>Balanced Acc</code>, <code>Prec/Rec/Spec</code>, <code>F1</code>", "Tránh bẫy Accuracy/F1 bằng <code>τ_MCC</code> chọn độc lập trên Validation (dùng cả 4 ô)."],
        ["<strong>4. Vận hành &amp; Kiểm chứng</strong>", "<code>Top-K / Lift@K</code>, <code>Bayes Limit</code>, <code>Ablation</code>", "Quy ra năng lực rà soát kho thực tế &amp; chứng minh không rò rỉ ẩn, chạm trần toán học."],
    ]
    slides.append((
        "eval", "PHẦN B · KHUNG ĐÁNH GIÁ KHDL", "Tại sao dùng 4 tầng chỉ số? Kiến trúc 4 mô hình so sánh công bằng",
        f"""
        <div class="stack">
          <div>{fig_card("diag_model_architectures.png", "Hình 10. 4 họ mô hình kinh điển dùng chung 17 đặc trưng sạch & split_id = 5fecbc70414ee4d77635", "Tăng dần độ phức tạp: Hằng số (MLE) → Tuyến tính lồi (L2/L-BFGS) → Bagging cây (Gini) → Mạng nơ-ron (ReLU/Adam).", max_h="230px")}</div>
          <div class="panel">
            <h3>Khung đánh giá 4 tầng phù hợp nhất với đồ án thực tế Khoa học Dữ liệu</h3>
            {html_table(["Tầng đánh giá", "Bộ chỉ số sử dụng", "Mục tiêu khoa học &amp; nghiệp vụ"], framework_rows, compact=True)}
          </div>
        </div>
        """,
        "Chuyển sang Phần B: giải thích với giảng viên rằng đồ án thực tế KHDL không thể chỉ báo mỗi Accuracy hay F1 — phải dùng đủ 4 tầng chỉ số từ xếp hạng, chất lượng xác suất, quyết định tại ngưỡng cân bằng cho tới giá trị vận hành Top-K và đối chiếu giới hạn Bayes.",
        False, "Cả 4 mô hình huấn luyện trong Pipeline scikit-learn đóng gói kèm tiền xử lý để tránh Training–Serving Skew.",
    ))

    # ── SLIDE 11: VALIDATION TUNING (TƯƠNG TÁC LỌC) & HỘI TỤ MLP ──
    tuning_rows_html = []
    for _, r in tuning_df.iterrows():
        m = str(r["model"])
        is_best = (
            (m == "dummy")
            or (m == "lr" and "C=5.0" in str(r["params"]))
            or (m == "rf" and "max_depth=None, min_samples_leaf=5" in str(r["params"]))
            or (m == "mlp" and "layers=(32,), alpha=0.001" in str(r["params"]))
        )
        cls = f'data-model="{m}"' + (' class="hl-row"' if is_best else "")
        star = " ★" if is_best else ""
        tuning_rows_html.append(
            f"<tr {cls}><td><strong>{m.upper()}{star}</strong></td>"
            f"<td><code>{html.escape(str(r['params']))}</code></td>"
            f"<td>{vn_num(float(r['ROC_AUC']))}</td>"
            f"<td><strong>{vn_num(float(r['AP']))}</strong></td>"
            f"<td>{vn_num(float(r['log_loss']))}</td>"
            f"<td>{vn_num(float(r['brier_score']))}</td></tr>"
        )
    slides.append((
        "eval", "PHẦN B · HUẤN LUYỆN & CHỌN CHAMPION", "Tinh chỉnh 18 cấu hình trên Validation (n = 9.242) & Hội tụ MLP",
        f"""
        <div class="two-col" style="grid-template-columns:1.18fr 0.82fr">
          <div class="panel">
            <h3>Nhật ký tinh chỉnh siêu tham số (chọn theo Val AP, hòa chọn Log-Loss)</h3>
            <div class="tab-bar" id="tuneTabs">
              <button class="tab-btn active" onclick="filterTuning('all', this)">Tất cả (18)</button>
              <button class="tab-btn" onclick="filterTuning('lr', this)">LR (4)</button>
              <button class="tab-btn" onclick="filterTuning('rf', this)">RF (9)</button>
              <button class="tab-btn" onclick="filterTuning('mlp', this)">MLP (4)</button>
            </div>
            <div class="tbl-wrap scroll-tbl">
              <table class="data-tbl compact" id="tuningTbl">
                <thead><tr><th>Mô hình</th><th>Cấu hình</th><th>ROC-AUC</th><th>AP (ưu tiên)</th><th>Log-Loss</th><th>Brier</th></tr></thead>
                <tbody>{"".join(tuning_rows_html)}</tbody>
              </table>
            </div>
            <div class="mini-note"><strong>Champion trên Validation:</strong> <strong>Random Forest</strong> (<code>n_estimators=250, max_depth=None, min_samples_leaf=5</code>) — <strong>AP = 0,8566</strong>, vượt MLP (0,8545) và LR (0,8393).</div>
          </div>
          <div class="stack">
            {fig_card("mlp_training_loss.png", "Hình 11. Hội tụ MLP qua 34 epochs (Early Stopping)", "Loss giảm mượt 0,624 → 0,497; đỉnh Accuracy nội bộ 0,7141 ở epoch 23.")}
            <div class="mini-card">
              <strong>Ý nghĩa tối ưu hóa:</strong> sau epoch 23, Train Loss vẫn hạ nhưng Val nội bộ đi ngang/giảm về 0,7043 → <code>early_stopping=True</code> tự động dừng để chống overfitting!
            </div>
          </div>
        </div>
        """,
        "Tất cả lựa chọn mô hình đều chỉ dùng Validation (n=9.242), hoàn toàn chưa chạm vào Test. Bạn có thể bấm các nút lọc LR/RF/MLP để giảng viên kiểm tra độ ổn định giữa các siêu tham số (chẳng hạn RF ổn định rất cao quanh AP 0,849–0,857).",
        False, "Dòng tô xanh ★ là cấu hình tối ưu của từng họ mô hình được khóa trước khi chấm Frozen Test.",
    ))

    # ── SLIDE 12: BẪY NGƯỠNG F1 VS τ_MCC (TƯƠNG TÁC ĐỔI NGƯỠNG!) ──
    slides.append((
        "eval", "PHẦN B · PHÁT HIỆN PHƯƠNG PHÁP LUẬN", "‘Bẫy ngưỡng F1’ vs Ngưỡng tối ưu MCC (tương tác đổi ngưỡng Test)",
        f"""
        <div class="stack">
          <div>{fig_card("ch06_threshold_sweep_val.png", "Hình 12. Quét ngưỡng τ ∈ [0,10; 0,90] trên Validation (RF trái · LR phải)", "Vì lớp dương chiếm 56,8%, đoán toàn bộ là 1 vẫn cho F1 = 0,7243 nên τ_F1 bị kéo sụp về 0,10–0,25 (Specificity ≈ 0%)! Tối ưu MCC đưa ngưỡng về 0,50–0,55 cân bằng cả 2 lớp.", max_h="225px")}</div>
          <div class="panel">
            <div class="inline-bar">
              <h3 style="margin:0">Bảng kết quả Frozen Test (n = 9.435) theo ngưỡng vận hành:</h3>
              <div class="tab-bar" id="tauTabs" style="margin:0">
                <button class="tab-btn active" onclick="renderTauMode('mcc', this)">τ_MCC (Khuyến nghị)</button>
                <button class="tab-btn" onclick="renderTauMode('t050', this)">τ = 0,50 (Mặc định)</button>
                <button class="tab-btn" onclick="renderTauMode('f1', this)">τ_F1 (Bẫy F1)</button>
              </div>
            </div>
            <div id="tauDesc" class="mini-sub"></div>
            <div class="tbl-wrap"><table class="data-tbl compact" id="tauTbl">
              <thead><tr><th>Mô hình</th><th>τ</th><th>Accuracy</th><th>Bal. Acc</th><th>Precision</th><th>Recall</th><th>Spec (TNR)</th><th>F1</th><th>MCC</th><th>TP</th><th>FP</th><th>FN</th><th>TN</th></tr></thead>
              <tbody id="tauTbody"></tbody>
            </table></div>
          </div>
        </div>
        """,
        "Slide đắt giá nhất về tư duy KHDL! Bấm trực tiếp sang tab 'τ_F1 (Bẫy F1)' để thầy/cô thấy ngay FP của RF vọt từ 376 lên 3.793 (gấp 10 lần!) dù F1 nhìn lại cao hơn (0,7411 vs 0,7106). Đó là lý do đồ án thực tế bắt buộc dùng MCC.",
        False, "Công thức F1 bỏ qua ô TN; công thức MCC dùng cả 4 ô TP, TN, FP, FN của ma trận nhầm lẫn.",
    ))

    # ── SLIDE 13: ROC, PR, BOOTSTRAP 95% CI & BAYES LIMIT ──
    ci_rows = []
    for m, lbl in [("dummy", "Dummy (Prior)"), ("lr", "Logistic Regression"), ("rf", "Random Forest ★"), ("mlp", "MLP Neural Net")]:
        tm = test_mcc.loc[m]
        bc = boot_ci.loc[m]
        auc_ci = f"[{vn_num(bc['ROC_AUC_ci_low'],3)}; {vn_num(bc['ROC_AUC_ci_high'],3)}]"
        ap_ci = f"[{vn_num(bc['AP_ci_low'],3)}; {vn_num(bc['AP_ci_high'],3)}]"
        gap = float(bayes["ROC_AUC"]) - float(tm["ROC_AUC"])
        ci_rows.append([
            f"<strong>{lbl}</strong>",
            f"<strong>{vn_num(tm['ROC_AUC'])}</strong>" if m == "rf" else vn_num(tm["ROC_AUC"]),
            auc_ci,
            f"<strong>{vn_num(tm['AP'])}</strong>" if m == "rf" else vn_num(tm["AP"]),
            ap_ci,
            f"{gap:+.4f}".replace(".", ","),
        ])
    ci_rows.append([
        "<em>Bayes Limit (trần toán học)</em>",
        f"<em>{vn_num(bayes['ROC_AUC'])}</em>", "<em>tham chiếu</em>",
        f"<em>{vn_num(bayes['AP'])}*</em>", "<em>8 mức đồng hạng</em>", "<em>0,0000</em>",
    ])
    slides.append((
        "eval", "PHẦN B · XẾP HẠNG ĐỘC LẬP", "Đánh giá Frozen Test (n = 9.435): ROC, PR, Bootstrap 95% CI & Bayes Limit",
        f"""
        <div class="stack">
          <div>{fig_card("roc_pr_curves_test.png", "Hình 13. Đường cong ROC (trái) và Precision–Recall (phải) so với Bayes Limit trên Frozen Test", "*Con số AP bậc thang 0,8247 của Bayes bị phạt toán học do đồng hạng rời rạc (ties ở 8 ô xác suất); quan sát đồ thị, đường chấm đen Bayes vẫn bao cao nhất ở mọi mức Recall!", max_h="238px")}</div>
          <div class="panel">
            <h3>Chỉ số xếp hạng không phụ thuộc ngưỡng + Khoảng tin cậy Bootstrap 95% (B = 1.000)</h3>
            {html_table(["Mô hình", "ROC-AUC", "KTC 95% AUC", "AP (PR-AUC)", "KTC 95% AP", "Cách Bayes AUC"], ci_rows, hl_row=2, compact=True)}
            <div class="mini-note"><strong>Chứng minh có ý nghĩa thống kê:</strong> khoảng tin cậy 95% của <strong>RF [0,764; 0,783]</strong> không hề chồng lấp Dummy [0,500; 0,500], cách trần Bayes chỉ <strong>0,0012</strong> và vượt hẳn LR thuần [0,739; 0,759]!</div>
          </div>
        </div>
        """,
        "Giải thích chủ động 2 câu hỏi khó: (1) Sao RF chỉ 0,7735 chứ không phải 0,95? Vì trần Bayes Limit là 0,7747! (2) Sao số AP Bayes là 0,8247 thấp hơn RF 0,8561? Do phạt đồng hạng của AP bậc thang trên 8 mức xác suất rời rạc — trên đồ thị PR đường đen vẫn cao nhất.",
        False, "Diễn giải AUC: xác suất mô hình xếp đúng 1 đơn trễ ngẫu nhiên cao hơn 1 đơn đúng hạn ngẫu nhiên.",
    ))

    # ── SLIDE 14: CALIBRATION, BRIER, LOG-LOSS & MURPHY ──
    cal_rows = []
    for m, lbl in [("dummy", "Dummy (Prior)"), ("lr", "Logistic Regression"), ("rf", "Random Forest ★"), ("mlp", "MLP Neural Net")]:
        c = cal_df.loc[m]
        cal_rows.append([
            f"<strong>{lbl}</strong>",
            f"<strong>{vn_num(c['log_loss'])}</strong>" if m == "rf" else vn_num(c["log_loss"]),
            f"<strong>{vn_num(c['brier_score'])}</strong>" if m == "rf" else vn_num(c["brier_score"]),
            f"<strong>{vn_num(c['ECE_10bin'])}</strong>" if m == "lr" else vn_num(c["ECE_10bin"]),
            vn_num(c["mean_pred"]),
            vn_num(c["actual_rate"]),
        ])
    cal_rows.append([
        "<em>Bayes Limit (trần)</em>",
        f"<em>{vn_num(bayes['log_loss'])}</em>",
        f"<em>{vn_num(bayes['brier_score'])}</em>",
        f"<em>{vn_num(bayes['ECE'])}</em>",
        "—", f"<em>{vn_num(bayes['ECE']*0 + 0.5754)}</em>",
    ])
    slides.append((
        "eval", "PHẦN B · CHẤT LƯỢNG XÁC SUẤT", "Hiệu chuẩn xác suất (Reliability Diagram) & Proper Scoring Rules",
        f"""
        <div class="two-col" style="grid-template-columns:0.98fr 1.02fr">
          <div>{fig_card("calibration_curve_test.png", "Hình 14. Reliability Diagram 10 bins trên Frozen Test", "Đường y = x nét đứt là hiệu chuẩn hoàn hảo: nói 80% trễ thì thực tế đúng 80%.")}</div>
          <div class="stack">
            <div class="panel">
              <h3>Bảng so sánh Proper Scoring Rules &amp; ECE (Frozen Test)</h3>
              {html_table(["Mô hình", "Log-Loss ↓", "Brier ↓", "ECE ↓", "p̂ TB", "Thực tế"], cal_rows, hl_row=2, compact=True)}
            </div>
            <div class="panel accent-left">
              <h3>Nghịch lý thú vị: Vì sao LR có ECE tốt nhất nhưng RF vẫn thắng Brier?</h3>
              <p class="small-p">Theo phân rã <strong>Murphy</strong> của Brier Score:</p>
              <div class="formula-box">Brier = Reliability (độ lệch) − <strong>Resolution (độ phân tách)</strong> + Uncertainty</div>
              <ul class="tight">
                <li><strong>LR:</strong> bám sát <code>y = x</code> nhất (<strong>ECE = 0,0175</strong>), nhưng thiếu tương tác giờ 12:00 nên Resolution thấp hơn.</li>
                <li><strong>RF:</strong> trung bình 250 cây hơi kéo xác suất cực trị vào giữa (<strong>ECE = 0,0446</strong>), nhưng Resolution vượt trội → thắng cả <strong>Log-Loss (0,5183)</strong> lẫn <strong>Brier (0,1783)</strong>!</li>
              </ul>
            </div>
          </div>
        </div>
        """,
        "Trong đồ án thực tế, xác suất đáng tin (calibration) quan trọng ngang độ chính xác. Phân rã Murphy giải thích súc tích vì sao RF có ECE 0,045 vẫn tốt hơn LR về tổng thể Brier Score và Log-Loss.",
        False, "Ghi chú nâng cao: nếu cần ECE thấp hơn cho RF, có thể bọc Platt Scaling / Isotonic Calibration trên Validation.",
    ))

    # ── SLIDE 15: SO SÁNH TỔNG HỢP τ_F1 VS τ_MCC ──
    slides.append((
        "eval", "PHẦN B · ĐỐI CHIẾU NGƯỠNG", "Minh họa trực quan hậu quả chọn sai ngưỡng: τ_F1 vs τ_MCC",
        f"""
        <div class="two-col" style="grid-template-columns:1fr 1fr">
          <div>{fig_card("model_comparison_test.png", "Hình 15. Tổng hợp 6 chỉ số tại τ_F1 (phơi bày bẫy F1)", "Ở τ_F1: F1 nhìn 'đẹp' ~0,73–0,74 nhưng MCC của Dummy/LR = 0 và RF/MLP chỉ ~0,18!", max_h="230px")}</div>
          <div>{fig_card("confusion_matrices_test.png", "Hình 16. 4 ma trận nhầm lẫn trên Frozen Test tại τ_F1", "Dummy/LR đoán sạch 1 (TN=0, FP=4.006); RF τ_F1=0,25 vẫn dính 3.793 báo động giả!", max_h="230px")}</div>
        </div>
        <div class="callout-strip highlight-strip">
          <div class="cmp-pair">
            <div class="cmp-bad"><strong>RF tại τ_F1 = 0,25 (KHÔNG khuyến nghị)</strong><br>TP = 5.429 · <b>FP = 3.793</b> · FN = 0 · TN = 213<br>Precision = 58,87% · Spec = 5,32% · <b>MCC = 0,1769</b></div>
            <div class="cmp-arrow">→</div>
            <div class="cmp-good"><strong>RF tại τ_MCC = 0,55 (KHUYẾN NGHỊ VẬN HÀNH)</strong><br>TP = 3.199 · <b>FP = 376 (−90%!)</b> · FN = 2.230 · TN = 3.630<br>Precision = <b>89,48%</b> · Spec = <b>90,61%</b> · <b>MCC = 0,5047</b> · Bal.Acc = <b>74,77%</b></div>
          </div>
        </div>
        """,
        "Slide này khóa chặt tính minh bạch của toàn bài báo cáo: hai hình xuất từ pipeline gốc ở τ_F1 không hề bị giấu đi, mà được đặt cạnh phép đổi sang τ_MCC=0,55 để chứng minh trực quan giá trị giảm 90% báo động giả (3.793 → 376 đơn).",
        False, "Tại τ_MCC = 0,55: mỗi 10 đơn RF cảnh báo giao trễ thì có gần 9 đơn trễ thật (89,48%).",
    ))

    # ── SLIDE 16: ABLATION STUDY & XAI ──
    ab_rows = []
    pick = [
        ("Dummy (Prior)", 0),
        ("RF (bỏ shipping_mode)", 2),
        ("LR (bỏ shipping_mode)", 1),
        ("LR thuần (17 biến)", 4),
        ("RF thuần (17 biến)", 5),
        ("LR + tương tác (mode × giờ)", 0),
        ("Bayes Limit", 7),
    ]
    for _, r in ab_df.iterrows():
        name = str(r["experiment"])
        ab_rows.append([
            name.replace(" (full 17 features, τ=0.50)", " (17 biến)").replace(" (shipping_mode × afternoon)", " (mode×giờ)"),
            vn_num(float(r["ROC_AUC"])),
            vn_num(float(r["AP"])),
            vn_num(float(r["log_loss"])),
            vn_num(float(r["mcc"])),
        ])
    slides.append((
        "eval", "PHẦN B · ABLATION & XAI", "Chứng minh 0 rò rỉ ẩn, Giải thích đặc trưng & Giới hạn Bayes",
        f"""
        <div class="two-col" style="grid-template-columns:1fr 1fr">
          <div>{fig_card("ch06_ablation_and_bayes.png", "Hình 17. Ablation ROC-AUC & MCC vs Bayes Limit (τ = 0,50)", "Bỏ shipping_mode → AUC rơi thẳng về 0,523 (MCC≈0). Thêm 1 tương tác mode×giờ → LR nhảy 0,749 → 0,776!", max_h="230px")}</div>
          <div>{fig_card("feature_importance_and_lr_coefs.png", "Hình 18. Top 15 RF Gini Importance & Hệ số β của LR", "Cả hai họ mô hình hội tụ vào shipping_mode & order_hour (First Class β = +6,44 → odds ×625).", max_h="230px")}</div>
        </div>
        <div class="two-col" style="grid-template-columns:1.15fr 0.85fr;margin-top:8px">
          <div class="panel">
            <h3>Bảng thực nghiệm kiểm chứng bản chất tín hiệu (τ = 0,50)</h3>
            {html_table(["Cấu hình thí nghiệm", "ROC-AUC", "AP", "Log-Loss", "MCC"], ab_rows, hl_row=0, compact=True)}
          </div>
          <div class="panel accent-left">
            <h3>3 kết luận kiểm toán đắt giá</h3>
            <ul class="tight">
              <li><strong>0 leakage ẩn:</strong> 16 biến còn lại khi bỏ <code>shipping_mode</code> chỉ đạt AUC <strong>0,523</strong>.</li>
              <li><strong>Tương tác phi tuyến:</strong> 1 số hạng <code>mode×giờ</code> nâng LR ngang RF &amp; Bayes (<strong>0,776</strong>).</li>
              <li><strong>Tỉnh táo khi đọc XAI:</strong> <code>total_discount/value</code> ~5% ở RF là <em>thiên vị MDI của biến liên tục</em>, không phải tín hiệu nhân quả!</li>
            </ul>
          </div>
        </div>
        """,
        "Đây là slide ghi điểm học thuật cao nhất với hội đồng! Không chỉ chạy mô hình mà còn thiết kế Ablation để chứng minh hai điều: (1) không còn cột leakage ẩn; (2) LR thuần kém RF đúng vì thiếu 1 tương tác mode × afternoon. Cũng chủ động giải thích thiên vị MDI của Gini Importance.",
        False, "LR Odds ratio: First Class β=+6,44 (OR≈625×); Standard Class β=−2,49 (OR≈0,083×); Same Day β=−2,22.",
    ))

    # ── SLIDE 17: TOP-K, LIFT@K & PHÂN TÍCH LỖI LÁT CẮT ──
    rf_tk = topk_df[(topk_df["model"] == "rf") & (topk_df["k_label"].isin(["5%", "10%", "20%", "30%", "50%"]))]
    tk_rows = []
    for _, r in rf_tk.iterrows():
        tk_rows.append([
            str(r["k_label"]),
            vn_int(r["K"]),
            vn_int(r["TP_at_K"]),
            vn_int(r["FP_at_K"]),
            f"<strong>{vn_pct(float(r['Precision_at_K']), 2)}</strong>",
            vn_pct(float(r["Recall_at_K"]), 2),
            f"<strong>{vn_num(float(r['Lift_at_K']), 2)}×</strong>",
        ])
    slides.append((
        "eval", "PHẦN B · VẬN HÀNH & PHÂN TÍCH LỖI", "Giá trị Top-K / Lift@K & Độ bền vững trước 5 ngành hàng mới",
        f"""
        <div class="two-col" style="grid-template-columns:0.96fr 1.04fr">
          <div class="stack">
            {fig_card("topk_test.png", "Hình 19. Precision@K và Lift@K trên Frozen Test (trần Lift = 1/π = 1,74×)", "Nếu kho chỉ đủ rà soát 20% đơn (1.887 đơn), RF bắt trúng 1.835 đơn trễ (chỉ 52 nhầm vs 1.060 ngẫu nhiên)!", max_h="205px")}
            <div class="panel">
              <h3>Bảng xếp hạng ưu tiên Top-K — Champion Random Forest</h3>
              {html_table(["Top K%", "K đơn", "Trễ thật", "Nhầm", "Precision@K", "Recall@K", "Lift@K"], tk_rows, hl_row=2, compact=True)}
            </div>
          </div>
          <div class="stack">
            {fig_card("ch06_error_analysis_segments.png", "Hình 20. Hiệu chuẩn theo Mode, Brier vs Bernoulli & 5 ngành MỚI ở Test", "Same Day giảm Brier 0,249 → 0,0342 (−86%!) nhờ học cutoff 12:00. 5 ngành mới vẫn giữ Brier 0,1772 ≈ ngành đã thấy (0,1794).", max_h="205px")}
            <div class="panel accent-left">
              <h3>Phân tích lỗi theo lát cắt (Slice Error Analysis — RF)</h3>
              <ul class="tight">
                <li><strong>First Class (n=1.438):</strong> 100% trễ · p̂ TB = 97,4% · <strong>Brier = 0,0011</strong>.</li>
                <li><strong>Same Day (n=508):</strong> 53,15% trễ · Acc = <strong>94,88%</strong> · <strong>Brier = 0,0342</strong> (−86% vs Bernoulli!).</li>
                <li><strong>Second (n=1.843) &amp; Standard (n=5.646):</strong> chạm sàn nhiễu đồng đều Bernoulli (Brier <strong>0,160</strong> &amp; <strong>0,242</strong>).</li>
                <li><strong>OOD 5 ngành mới (n=4.548 = 48,2% Test):</strong> Brier <strong>0,1772</strong> ≈ đã thấy (<strong>0,1794</strong>) → <strong>0 suy giảm!</strong></li>
              </ul>
            </div>
          </div>
        </div>
        """,
        "Trả lời trọn vẹn câu hỏi 'mô hình này giúp ích gì cho doanh nghiệp?': Top 10% đạt đúng 100% trần Lift lý thuyết 1,74×, Top 20% đúng 97,24%. Đồng thời chỉ rõ sai số tập trung ở đúng vùng bất định Bernoulli chứ không lỗi ở phân khúc nhỏ hay 5 ngành mới.",
        False, "Tại Top 50% (4.718 đơn), RF vẫn đạt Precision 77,45% và bao phủ 67,31% tổng số đơn trễ.",
    ))

    # ── SLIDE 18: KẾT LUẬN, KHUYẾN NGHỊ & HẠN CHẾ TRUNG THỰC ──
    slides.append((
        "closing", "KẾT LUẬN & KHUYẾN NGHỊ", "Tổng kết Khoa học Dữ liệu, Triển khai & Giới hạn trung thực",
        f"""
        <div class="two-col" style="grid-template-columns:1.12fr 0.88fr">
          <div class="stack">
            <div class="closing-grid">
              <div class="cl-card">
                <h4>1. Kết luận về dữ liệu DataCo</h4>
                <p>Chuyển từ Olist (ΔAP +0,004) sang DataCo (ΔAP <strong>+0,2807</strong>) giải quyết triệt để mất cân bằng. <strong>1/3 file CSV</strong> là cốt lõi; đã audit <strong>53 cột</strong>, loại <strong>2.855 đơn hủy/gian lận</strong> và <strong>392 đơn chưa trưởng thành</strong>.</p>
              </div>
              <div class="cl-card">
                <h4>2. Kết luận về đánh giá mô hình</h4>
                <p><strong>Random Forest ★</strong> dẫn đầu toàn diện (AUC <strong>0,7735</strong> sát Bayes <strong>0,7747</strong>, AP <strong>0,8561</strong>, Brier <strong>0,1783</strong>, Log-Loss <strong>0,5183</strong>). Chuyển <code>τ_F1 → τ_MCC=0,55</code> nâng Precision lên <strong>89,48%</strong>, giảm FP <strong>−90%</strong>.</p>
              </div>
            </div>
            <div class="panel">
              <h3>Khuyến nghị vận hành &amp; Liêm chính học thuật</h3>
              <ul class="tight">
                <li><strong>Rà soát ngay SLA:</strong> kiểm tra lại cam kết <strong>First Class</strong> (100% trễ do hẹn 1/giao 2) và truyền thông rõ <strong>cutoff 12:00 của Same Day</strong> cho khách hàng.</li>
                <li><strong>Vận hành theo ngân sách:</strong> dùng <strong>Top 20%</strong> (P=97,24%) hoặc ngưỡng <strong>τ_MCC=0,55</strong> thay vì ngưỡng F1.</li>
                <li><strong>Giới hạn trung thực:</strong> DataCo mang đặc điểm dữ liệu <em>mô phỏng</em> (ngày giao Second/Standard rơi đều <code>{{2..6}}</code>), không thể hợp pháp đạt AUC 0,95+; không đưa biến hậu nghiệm hay loại bỏ các gói khó.</li>
                <li><strong>Hướng phát triển:</strong> Platt/Isotonic Calibration cho RF; thu thập dữ liệu vận hành thật (tồn kho, thời tiết, năng lực hãng vận chuyển) để phá trần Bayes 0,7747.</li>
              </ul>
            </div>
          </div>
          <div class="stack">
            {fig_card("diag_dashboard_arch.png", "Hình 21. Hệ thống Dashboard Streamlit tiếng Việt (chỉ đọc artifact khóa SHA256)", "4 tab: EDA · Đánh giá 4 mô hình · Top-K · Mô phỏng 1 đơn · Kiểm thử pytest 20/20 passed.", max_h="225px")}
            <div class="thanks-box">
              <strong>XIN CẢM ƠN THẦY/CÔ &amp; HỘI ĐỒNG ĐÃ LẮNG NGHE!</strong>
              <div>Nhóm 02 (GR02) · Sẵn sàng trả lời câu hỏi phản biện &amp; demo trực tiếp Dashboard.</div>
            </div>
          </div>
        </div>
        """,
        "Khép lại mạnh mẽ bằng 3 ý: (1) Hiểu đúng & làm sạch chặt dữ liệu DataCo; (2) Đánh giá trung thực chuẩn KHDL sát giới hạn Bayes; (3) Khuyến nghị thực tế (SLA First Class, cutoff 12:00, Top 20% / τ_MCC) kèm minh bạch giới hạn dữ liệu mô phỏng.",
        False, "Tài liệu kèm theo: slides_GR02_DataCo.html (kèm code cell) · Báo cáo Word & Phân tích 21 biểu đồ.",
    ))

    # Render HTML
    total = len(slides)
    rendered_slides = "\n".join(
        slide_wrap(i + 1, total, s[0], s[1], s[2], s[3], s[4], s[5], s[6])
        for i, s in enumerate(slides)
    )

    page = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>GR02 — Phân tích Dữ liệu DataCo &amp; Đánh giá Mô hình KHDL</title>
<style>
  :root {{
    --navy: #0f2e5c;
    --navy-dark: #091d3b;
    --blue: #1d4ed8;
    --blue-soft: #eff6ff;
    --teal: #059669;
    --teal-soft: #ecfdf5;
    --amber: #d97706;
    --amber-soft: #fffbeb;
    --red: #dc2626;
    --red-soft: #fef2f2;
    --slate: #475569;
    --muted: #64748b;
    --border: #cbd5e1;
    --bg: #0b1628;
    --surface: #ffffff;
    --text: #0f172a;
    --font: "Segoe UI", system-ui, -apple-system, Roboto, Arial, sans-serif;
    --mono: "Cascadia Code", "Consolas", ui-monospace, monospace;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0; height: 100%; width: 100%;
    font-family: var(--font); background: var(--bg); color: var(--text);
    overflow: hidden;
  }}
  /* Top HUD */
  .progress-bar {{ position: fixed; top: 0; left: 0; height: 4px; background: linear-gradient(90deg, #38bdf8, #10b981); z-index: 60; transition: width .25s ease; }}
  .topbar {{
    position: fixed; top: 4px; left: 0; right: 0; height: 40px; padding: 0 16px;
    display: flex; align-items: center; justify-content: space-between;
    background: rgba(9, 29, 59, 0.92); color: #e2e8f0; font-size: 12.5px;
    border-bottom: 1px solid rgba(255,255,255,0.08); z-index: 50;
  }}
  .tb-left, .tb-right {{ display: flex; align-items: center; gap: 10px; }}
  .sec-pill {{ padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; opacity: .45; transition: .2s; cursor: pointer; border: 1px solid transparent; }}
  .sec-pill.active {{ opacity: 1; background: rgba(56,189,248,.18); border-color: #38bdf8; color: #fff; }}
  .sec-pill.partb.active {{ background: rgba(16,185,129,.22); border-color: #34d399; color: #fff; }}
  .tb-btn {{
    background: rgba(255,255,255,0.09); border: 1px solid rgba(255,255,255,0.16);
    color: #f1f5f9; border-radius: 6px; padding: 4px 10px; font-size: 11.5px;
    cursor: pointer; font-family: inherit; transition: .15s;
  }}
  .tb-btn:hover {{ background: rgba(255,255,255,0.2); }}
  #timerBtn {{ font-variant-numeric: tabular-nums; font-weight: 700; min-width: 72px; text-align: center; }}
  #timerBtn.warn {{ background: #b45309; border-color: #f59e0b; }}
  #timerBtn.over {{ background: #b91c1c; border-color: #ef4444; }}

  /* Stage */
  .stage {{
    position: fixed; top: 44px; bottom: 0; left: 0; right: 0;
    display: flex; align-items: center; justify-content: center; padding: 14px 20px;
  }}
  .slide {{
    display: none; flex-direction: column;
    width: min(1320px, 97vw); height: min(742px, calc(100vh - 72px));
    background: var(--surface); border-radius: 14px; overflow: hidden;
    box-shadow: 0 24px 64px rgba(0,0,0,0.45);
    padding: 20px 28px 12px; position: relative;
    animation: fadeIn .2s ease;
  }}
  .slide.active {{ display: flex; }}
  @keyframes fadeIn {{ from {{ opacity: .5; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  .slide.dark {{
    background: radial-gradient(1100px 600px at 85% 15%, #1e3a8a 0%, #0f2e5c 45%, #07152a 100%);
    color: #fff; padding: 34px 44px 16px;
  }}

  /* Header / Title / Footer */
  .slide-hdr {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; }}
  .badge {{
    display: inline-block; padding: 3px 11px; border-radius: 999px;
    font-size: 11px; font-weight: 800; letter-spacing: .04em;
    background: var(--blue-soft); color: var(--blue); border: 1px solid #bfdbfe;
  }}
  .badge.data {{ background: #e0f2fe; color: #0369a1; border-color: #bae6fd; }}
  .badge.eval {{ background: var(--teal-soft); color: #047857; border-color: #a7f3d0; }}
  .badge.closing {{ background: #fef3c7; color: #92400e; border-color: #fde68a; }}
  .hdr-right {{ font-size: 11px; color: var(--muted); font-family: var(--mono); }}
  .slide-title {{
    margin: 0 0 10px; font-size: clamp(19px, 1.9vw, 25px); font-weight: 800;
    color: var(--navy); letter-spacing: -.015em; line-height: 1.2;
    padding-bottom: 7px; border-bottom: 2px solid #e2e8f0;
  }}
  .slide-body {{ flex: 1; min-height: 0; overflow-y: auto; display: flex; flex-direction: column; justify-content: flex-start; }}
  .slide-ftr {{
    display: flex; justify-content: space-between; align-items: center;
    font-size: 10.5px; color: var(--muted); padding-top: 7px;
    border-top: 1px solid #e2e8f0; margin-top: 8px;
  }}
  .slide.dark .slide-ftr {{ color: rgba(226,232,240,.65); border-top-color: rgba(255,255,255,.12); }}

  /* Cover */
  .cover {{ flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; gap: 14px; }}
  .cover-uni {{ font-size: 12.5px; font-weight: 700; letter-spacing: .06em; color: #93c5fd; }}
  .cover-pill {{ padding: 5px 16px; border-radius: 999px; font-size: 11.5px; font-weight: 700; background: rgba(16,185,129,.18); border: 1px solid #34d399; color: #a7f3d0; }}
  .cover-title {{ margin: 4px 0; font-size: clamp(28px, 3.2vw, 44px); font-weight: 900; line-height: 1.18; letter-spacing: -.02em; color: #fff; }}
  .cover-sub {{ font-size: clamp(14px, 1.35vw, 17.5px); color: #cbd5e1; line-height: 1.5; max-width: 900px; }}
  .cover-kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; width: min(920px, 100%); margin: 10px 0 4px; }}
  .ck {{ background: rgba(255,255,255,.08); border: 1px solid rgba(255,255,255,.18); border-radius: 12px; padding: 14px 12px; backdrop-filter: blur(4px); }}
  .ck-v {{ font-size: clamp(22px, 2.2vw, 31px); font-weight: 900; color: #38bdf8; font-variant-numeric: tabular-nums; }}
  .ck:nth-child(3) .ck-v {{ color: #34d399; }}
  .ck:nth-child(4) .ck-v {{ color: #fbbf24; }}
  .ck-l {{ font-size: 11.5px; color: #e2e8f0; margin-top: 3px; }}
  .cover-meta {{ display: flex; flex-wrap: wrap; gap: 18px; justify-content: center; font-size: 13px; color: #e2e8f0; margin-top: 6px; }}
  .cover-hint {{ font-size: 11.5px; color: rgba(203,213,225,.75); margin-top: 10px; }}
  .cover-hint b {{ color: #fff; }}

  /* Layouts */
  .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; align-items: start; }}
  .stack {{ display: flex; flex-direction: column; gap: 10px; min-width: 0; }}
  .panel {{
    background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; padding: 10px 13px; min-width: 0;
  }}
  .panel.accent-left {{ border-left: 4px solid var(--blue); background: #f8fbff; }}
  .panel h3 {{ margin: 0 0 7px; font-size: 13px; font-weight: 800; color: var(--navy); }}
  .mini-card {{ background: var(--blue-soft); border: 1px solid #bfdbfe; border-radius: 9px; padding: 8px 11px; font-size: 11.8px; line-height: 1.42; color: #1e293b; }}
  .mini-note {{ margin-top: 6px; padding: 6px 9px; background: #fff; border-left: 3px solid var(--amber); border-radius: 4px; font-size: 11px; line-height: 1.38; color: #334155; }}
  .mini-note.ok-note {{ border-left-color: var(--teal); background: #f0fdf4; }}
  .mini-sub {{ font-size: 11.2px; color: var(--slate); margin: 4px 0 6px; }}
  .small-p {{ margin: 0 0 5px; font-size: 11.5px; }}
  .formula-box {{ font-family: var(--mono); font-size: 11.2px; background: #0f2e5c; color: #e0f2fe; padding: 7px 10px; border-radius: 7px; margin: 5px 0 7px; text-align: center; }}
  ul.tight {{ margin: 0; padding-left: 17px; font-size: 12px; line-height: 1.46; color: #1e293b; }}
  ul.tight li {{ margin-bottom: 3px; }}
  code {{ font-family: var(--mono); font-size: .91em; background: #e2e8f0; color: #0f172a; padding: 1px 4px; border-radius: 4px; }}
  .slide.dark code {{ background: rgba(255,255,255,.15); color: #fff; }}

  /* Pillars & Members */
  .pillar-card {{ border-radius: 11px; padding: 12px 15px; border: 1px solid #e2e8f0; background: #f8fafc; }}
  .pillar-card.part-a {{ border-top: 4px solid #0284c7; background: #f0f9ff; }}
  .pillar-card.part-b {{ border-top: 4px solid #059669; background: #ecfdf5; }}
  .pillar-hdr {{ display: flex; flex-direction: column; gap: 2px; margin-bottom: 6px; }}
  .pillar-hdr span {{ font-size: 10.5px; font-weight: 800; letter-spacing: .05em; color: var(--muted); }}
  .pillar-hdr strong {{ font-size: 15.5px; color: var(--navy); }}
  .mem-list {{ display: flex; flex-direction: column; gap: 7px; }}
  .mem-row {{ display: flex; align-items: center; gap: 10px; background: #fff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 7px 10px; }}
  .mem-av {{ width: 28px; height: 28px; border-radius: 50%; background: var(--navy); color: #fff; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 12.5px; flex-shrink: 0; }}
  .mem-info {{ flex: 1; font-size: 12px; line-height: 1.3; }}
  .mem-id {{ color: var(--muted); font-size: 11px; }}
  .mem-role {{ font-size: 11px; color: var(--slate); margin-top: 1px; }}
  .mem-pct {{ font-size: 11.5px; font-weight: 800; color: var(--teal); background: var(--teal-soft); border: 1px solid #a7f3d0; padding: 2px 7px; border-radius: 999px; }}

  /* Figures */
  .fig-card {{
    margin: 0; background: #fff; border: 1px solid #dbeafe; border-radius: 10px;
    padding: 7px 9px 6px; text-align: center;
  }}
  .fig-card img {{
    max-width: 100%; max-height: 285px; height: auto; width: auto;
    display: block; margin: 0 auto; border-radius: 6px; cursor: zoom-in;
    transition: transform .15s;
  }}
  .fig-card img:hover {{ transform: scale(1.01); }}
  .fig-card figcaption {{ font-size: 11.2px; font-weight: 700; color: var(--navy); margin-top: 5px; line-height: 1.25; }}
  .fig-note {{ font-size: 10.6px; color: var(--slate); margin-top: 3px; line-height: 1.32; }}

  /* Tables */
  .tbl-wrap {{ width: 100%; overflow-x: auto; }}
  .scroll-tbl {{ max-height: 295px; overflow-y: auto; border: 1px solid #e2e8f0; border-radius: 7px; }}
  table.data-tbl {{ width: 100%; border-collapse: collapse; font-size: 11.4px; font-variant-numeric: tabular-nums; }}
  table.data-tbl.compact {{ font-size: 10.5px; }}
  table.data-tbl th {{
    background: var(--navy); color: #fff; padding: 5px 6px; font-weight: 700;
    text-align: center; position: sticky; top: 0; z-index: 2; border: 1px solid #1e3a8a;
  }}
  table.data-tbl td {{ padding: 4px 6px; border: 1px solid #e2e8f0; text-align: center; vertical-align: middle; background: #fff; }}
  table.data-tbl td:first-child {{ text-align: left; }}
  table.data-tbl tr:nth-child(even) td {{ background: #f8fafc; }}
  table.data-tbl tr.hl-row td {{ background: #ecfdf5 !important; font-weight: 600; border-color: #86efac; }}
  .pill-ok {{ background: #dcfce7; color: #166534; font-weight: 700; padding: 2px 7px; border-radius: 999px; font-size: 10px; }}
  .pill-info {{ background: #dbeafe; color: #1e40af; font-weight: 700; padding: 2px 7px; border-radius: 999px; font-size: 10px; }}
  .pill-muted {{ background: #f1f5f9; color: #475569; font-weight: 700; padding: 2px 7px; border-radius: 999px; font-size: 10px; }}

  /* Stat strip */
  .stat-strip {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-top: 8px; }}
  .ss-item {{ background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 8px; padding: 6px 8px; text-align: center; }}
  .ss-item.warn {{ background: var(--amber-soft); border-color: #fde68a; }}
  .ss-item.ok {{ background: var(--teal-soft); border-color: #a7f3d0; }}
  .ss-item strong {{ display: block; font-size: 15px; color: var(--navy); }}
  .ss-item span {{ font-size: 10.5px; color: var(--slate); }}

  /* 53-col stacked bar */
  .seg-bar {{ display: flex; width: 100%; height: 34px; border-radius: 8px; overflow: hidden; margin-bottom: 9px; box-shadow: inset 0 1px 2px rgba(0,0,0,.15); }}
  .seg-item {{ display: flex; align-items: center; justify-content: center; color: #fff; font-weight: 800; font-size: 12px; border-right: 1px solid rgba(255,255,255,.35); }}
  .leg-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 7px; }}
  .leg-card {{ display: flex; gap: 7px; align-items: flex-start; font-size: 10.5px; line-height: 1.3; background: #fff; border: 1px solid #e2e8f0; border-radius: 6px; padding: 5px 7px; }}
  .leg-dot {{ width: 10px; height: 10px; border-radius: 3px; flex-shrink: 0; margin-top: 3px; }}
  .leg-desc {{ color: var(--slate); font-size: 9.8px; }}

  /* Interactive tabs & bars */
  .tab-bar {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 6px; }}
  .tab-btn {{
    padding: 4px 10px; border-radius: 999px; font-size: 11px; font-weight: 700;
    border: 1px solid #cbd5e1; background: #fff; color: var(--slate); cursor: pointer; font-family: inherit; transition: .15s;
  }}
  .tab-btn:hover {{ border-color: var(--blue); color: var(--blue); }}
  .tab-btn.active {{ background: var(--navy); border-color: var(--navy); color: #fff; }}
  .inline-bar {{ display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; margin-bottom: 4px; }}
  .cat-bars {{ display: flex; flex-direction: column; gap: 7px; margin: 6px 0; }}
  .cb-row {{ display: grid; grid-template-columns: 118px 1fr 94px; align-items: center; gap: 8px; font-size: 11px; }}
  .cb-name {{ font-weight: 700; color: var(--navy); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .cb-track {{ background: #e2e8f0; border-radius: 999px; height: 18px; position: relative; overflow: hidden; }}
  .cb-fill {{ height: 100%; background: linear-gradient(90deg, #0284c7, #1d4ed8); border-radius: 999px; transition: width .3s ease; }}
  .cb-ref {{ position: absolute; top: 0; bottom: 0; left: 57.31%; width: 2px; background: #dc2626; }}
  .cb-val {{ text-align: right; font-variant-numeric: tabular-nums; color: #1e293b; font-size: 10.6px; }}

  /* Comparison strip */
  .callout-strip {{ margin-top: 10px; padding: 10px 14px; border-radius: 10px; background: #f8fafc; border: 1px solid #cbd5e1; }}
  .cmp-pair {{ display: grid; grid-template-columns: 1fr 40px 1.15fr; align-items: center; gap: 10px; }}
  .cmp-bad {{ background: var(--red-soft); border: 1px solid #fecaca; border-radius: 8px; padding: 9px 12px; font-size: 11.8px; line-height: 1.48; color: #7f1d1d; text-align: center; }}
  .cmp-good {{ background: var(--teal-soft); border: 1.5px solid #34d399; border-radius: 8px; padding: 9px 12px; font-size: 11.8px; line-height: 1.48; color: #064e3b; text-align: center; }}
  .cmp-arrow {{ font-size: 26px; font-weight: 900; color: var(--navy); text-align: center; }}

  /* Closing */
  .closing-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; }}
  .cl-card {{ background: linear-gradient(135deg, #eff6ff, #f8fafc); border: 1px solid #bfdbfe; border-top: 4px solid var(--navy); border-radius: 10px; padding: 11px 13px; }}
  .cl-card:nth-child(2) {{ background: linear-gradient(135deg, #ecfdf5, #f8fafc); border-color: #a7f3d0; border-top-color: var(--teal); }}
  .cl-card h4 {{ margin: 0 0 5px; font-size: 13px; color: var(--navy); }}
  .cl-card p {{ margin: 0; font-size: 11.8px; line-height: 1.45; color: #1e293b; }}
  .thanks-box {{ background: linear-gradient(135deg, #0f2e5c, #1d4ed8); color: #fff; border-radius: 11px; padding: 14px 16px; text-align: center; line-height: 1.5; }}
  .thanks-box strong {{ display: block; font-size: 14px; letter-spacing: .02em; margin-bottom: 3px; }}
  .thanks-box div {{ font-size: 11.8px; color: #dbeafe; }}

  /* Notes / Overview / Lightbox */
  .notes-drawer {{
    position: fixed; bottom: 0; left: 0; right: 0; max-height: 165px; overflow-y: auto;
    background: rgba(15, 23, 42, 0.96); color: #f1f5f9; padding: 12px 24px;
    border-top: 2px solid #38bdf8; font-size: 13px; line-height: 1.5; z-index: 70;
    transform: translateY(100%); transition: transform .2s ease;
  }}
  .notes-drawer.open {{ transform: translateY(0); }}
  .notes-drawer .nd-lbl {{ font-size: 10.5px; font-weight: 800; color: #38bdf8; letter-spacing: .06em; margin-bottom: 4px; }}
  .modal {{
    position: fixed; inset: 0; background: rgba(2,6,23,.9); z-index: 90;
    display: none; align-items: center; justify-content: center; padding: 24px; flex-direction: column; gap: 12px;
  }}
  .modal.open {{ display: flex; }}
  .modal img {{ max-width: 94vw; max-height: 82vh; background: #fff; border-radius: 8px; padding: 6px; }}
  .modal .m-cap {{ color: #e2e8f0; font-size: 13px; text-align: center; max-width: 900px; }}
  .ov-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(220px, 1fr)); gap: 12px; width: min(1240px, 95vw); max-height: 82vh; overflow-y: auto; }}
  .ov-item {{ background: #1e293b; color: #f8fafc; border: 1px solid #334155; border-radius: 9px; padding: 10px 12px; cursor: pointer; text-align: left; font-family: inherit; transition: .15s; }}
  .ov-item:hover, .ov-item.cur {{ border-color: #38bdf8; background: #0f2e5c; }}
  .ov-num {{ font-size: 10.5px; font-weight: 800; color: #38bdf8; }}
  .ov-title {{ font-size: 12.2px; font-weight: 700; margin-top: 3px; line-height: 1.3; }}

  /* Nav arrows */
  .nav-arrow {{
    position: fixed; top: 50%; transform: translateY(-50%); z-index: 40;
    width: 34px; height: 54px; border-radius: 8px; border: 1px solid rgba(255,255,255,.15);
    background: rgba(15,23,42,.55); color: #fff; font-size: 20px; cursor: pointer;
    display: flex; align-items: center; justify-content: center; transition: .15s;
  }}
  .nav-arrow:hover {{ background: rgba(29,78,216,.85); }}
  #prevBtn {{ left: 6px; }} #nextBtn {{ right: 6px; }}

  @media print {{
    html, body {{ overflow: visible; background: #fff; height: auto; }}
    .topbar, .progress-bar, .nav-arrow, .notes-drawer, .modal {{ display: none !important; }}
    .stage {{ position: static; padding: 0; display: block; }}
    .slide {{ display: flex !important; width: 297mm; height: 167mm; page-break-after: always; box-shadow: none; border-radius: 0; margin: 0; }}
    .scroll-tbl {{ max-height: none; overflow: visible; }}
  }}
</style>
</head>
<body>
<div class="progress-bar" id="progBar"></div>
<div class="topbar">
  <div class="tb-left">
    <strong>GR02 · DataCo</strong>
    <span class="sec-pill" id="pillA" onclick="goTo(3)">PHẦN A: Dữ liệu thực tế</span>
    <span class="sec-pill partb" id="pillB" onclick="goTo(10)">PHẦN B: Đánh giá mô hình</span>
  </div>
  <div class="tb-right">
    <button class="tb-btn" id="timerBtn" onclick="toggleTimer()" title="Click bắt đầu/tạm dừng; Double-click đặt lại 10:00">10:00</button>
    <button class="tb-btn" onclick="toggleNotes()">Lời thoại (N)</button>
    <button class="tb-btn" onclick="toggleOverview()">Lưới (G)</button>
    <button class="tb-btn" onclick="toggleFull()">Toàn màn hình (F)</button>
    <button class="tb-btn" onclick="window.print()">In PDF</button>
    <span id="counter">1 / {total}</span>
  </div>
</div>

<button class="nav-arrow" id="prevBtn" onclick="step(-1)" title="Slide trước">‹</button>
<button class="nav-arrow" id="nextBtn" onclick="step(1)" title="Slide tiếp">›</button>

<div class="stage">
{rendered_slides}
</div>

<div class="notes-drawer" id="notesDrawer">
  <div class="nd-lbl">GHI CHÚ THUYẾT TRÌNH (BẤM N ĐỂ ĐÓNG)</div>
  <div id="notesText"></div>
</div>

<div class="modal" id="lightbox" onclick="this.classList.remove('open')">
  <img id="lbImg" src="" alt="">
  <div class="m-cap" id="lbCap"></div>
</div>

<div class="modal" id="overview" onclick="if(event.target===this) toggleOverview()">
  <div class="ov-grid" id="ovGrid"></div>
</div>

<script>
const EDA_CAT = {eda_cat_json};
const TAU_MODES = {threshold_json};

const slides = [...document.querySelectorAll('.slide')];
const total = slides.length;
let cur = 0;

function show(i) {{
  cur = Math.max(0, Math.min(total - 1, i));
  slides.forEach((s, idx) => s.classList.toggle('active', idx === cur));
  document.getElementById('counter').textContent = `${{cur + 1}} / ${{total}}`;
  document.getElementById('progBar').style.width = `${{((cur + 1) / total) * 100}}%`;
  document.getElementById('notesText').textContent = slides[cur].dataset.notes || '';
  const part = slides[cur].dataset.part;
  document.getElementById('pillA').classList.toggle('active', part === 'data');
  document.getElementById('pillB').classList.toggle('active', part === 'eval');
  history.replaceState(null, '', `#${{cur + 1}}`);
}}
function step(d) {{ show(cur + d); }}
function goTo(num) {{ show(num - 1); }}

function toggleNotes() {{ document.getElementById('notesDrawer').classList.toggle('open'); }}
function toggleFull() {{
  if (!document.fullscreenElement) document.documentElement.requestFullscreen?.();
  else document.exitFullscreen?.();
}}
function openLightbox(src, cap) {{
  document.getElementById('lbImg').src = src;
  document.getElementById('lbCap').textContent = cap;
  document.getElementById('lightbox').classList.add('open');
}}
function toggleOverview() {{
  const ov = document.getElementById('overview');
  const open = ov.classList.toggle('open');
  if (open) {{
    const grid = document.getElementById('ovGrid');
    grid.innerHTML = slides.map((s, idx) => {{
      const t = s.querySelector('.slide-title, .cover-title')?.textContent.trim().slice(0, 68) || 'Slide';
      const b = s.querySelector('.badge')?.textContent || 'BÌA';
      return `<button class="ov-item ${{idx===cur?'cur':''}}" onclick="show(${{idx}});toggleOverview();"><div class="ov-num">${{idx+1}}. ${{b}}</div><div class="ov-title">${{t}}</div></button>`;
    }}).join('');
  }}
}}

// Timer 10:00
let secsLeft = 600, tHandle = null;
function fmtTime(s) {{
  const neg = s < 0 ? '-' : '';
  const a = Math.abs(s);
  return `${{neg}}${{String(Math.floor(a/60)).padStart(2,'0')}}:${{String(a%60).padStart(2,'0')}}`;
}}
function renderTimer() {{
  const btn = document.getElementById('timerBtn');
  btn.textContent = fmtTime(secsLeft);
  btn.classList.toggle('warn', secsLeft <= 120 && secsLeft > 0);
  btn.classList.toggle('over', secsLeft <= 0);
}}
function toggleTimer() {{
  if (tHandle) {{ clearInterval(tHandle); tHandle = null; return; }}
  tHandle = setInterval(() => {{ secsLeft--; renderTimer(); }}, 1000);
}}
document.getElementById('timerBtn').addEventListener('dblclick', () => {{
  clearInterval(tHandle); tHandle = null; secsLeft = 600; renderTimer();
}});

// Slide 6 Interactive EDA Categorical Bars
function renderEdaCat(key, btn) {{
  document.querySelectorAll('#edaTabs .tab-btn').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
  const d = EDA_CAT[key];
  document.getElementById('edaCatSubtitle').innerHTML = `<strong>${{d.label}}</strong> — vạch đỏ dọc = trung bình toàn cục <strong>57,31%</strong>`;
  const box = document.getElementById('edaCatBars');
  box.innerHTML = d.items.map(it => `
    <div class="cb-row">
      <div class="cb-name" title="${{it.name}}">${{it.name}}</div>
      <div class="cb-track">
        <div class="cb-fill" style="width:${{it.rate}}%"></div>
        <div class="cb-ref" title="TB toàn cục 57,31%"></div>
      </div>
      <div class="cb-val"><strong>${{it.rate.toFixed(1).replace('.',',')}}%</strong> (${{it.orders.toLocaleString('vi-VN')}})</div>
    </div>
  `).join('');
}}

// Slide 11 Interactive Tuning Filter
function filterTuning(model, btn) {{
  document.querySelectorAll('#tuneTabs .tab-btn').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
  document.querySelectorAll('#tuningTbl tbody tr').forEach(tr => {{
    tr.style.display = (model === 'all' || tr.dataset.model === model) ? '' : 'none';
  }});
}}

// Slide 12 Interactive Threshold Switcher
function renderTauMode(modeKey, btn) {{
  document.querySelectorAll('#tauTabs .tab-btn').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
  const d = TAU_MODES[modeKey];
  document.getElementById('tauDesc').innerHTML = `<em>${{d.desc}}</em>`;
  document.getElementById('tauTbody').innerHTML = d.rows.map(r => `
    <tr class="${{r.model==='rf' ? 'hl-row' : ''}}">
      <td><strong>${{r.label}}</strong></td>
      <td>${{r.tau}}</td><td>${{r.acc}}</td><td>${{r.bacc}}</td>
      <td><strong>${{r.prec}}</strong></td><td>${{r.rec}}</td><td>${{r.spec}}</td>
      <td>${{r.f1}}</td><td><strong>${{r.mcc}}</strong></td>
      <td>${{r.tp}}</td><td>${{r.fp}}</td><td>${{r.fn}}</td><td>${{r.tn}}</td>
    </tr>
  `).join('');
}}

document.addEventListener('keydown', e => {{
  if (['ArrowRight',' ','PageDown'].includes(e.key)) {{ e.preventDefault(); step(1); }}
  else if (['ArrowLeft','PageUp'].includes(e.key)) {{ e.preventDefault(); step(-1); }}
  else if (e.key === 'Home') show(0);
  else if (e.key === 'End') show(total - 1);
  else if (e.key.toLowerCase() === 'n') toggleNotes();
  else if (e.key.toLowerCase() === 'g') toggleOverview();
  else if (e.key.toLowerCase() === 'f') toggleFull();
  else if (e.key === 'Escape') {{
    document.getElementById('lightbox').classList.remove('open');
    document.getElementById('overview').classList.remove('open');
  }}
}});

renderEdaCat('market');
renderTauMode('mcc');
const h = parseInt((location.hash || '').slice(1), 10);
show(Number.isFinite(h) && h >= 1 && h <= total ? h - 1 : 0);
</script>
</body>
</html>
"""
    OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
    OUT_HTML.write_text(page, encoding="utf-8")
    print(f"SAVED: {OUT_HTML} ({OUT_HTML.stat().st_size:,} bytes, {total} slides)")


if __name__ == "__main__":
    main()
