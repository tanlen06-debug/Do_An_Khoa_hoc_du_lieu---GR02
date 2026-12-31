"""Sinh bộ slide HTML thực tế (single-file offline, 14 slide) tập trung tối đa vào:
  (1) Xử lý dữ liệu thực tế DataCo (3 CSV, phễu làm sạch, 53 cột → 17 biến sạch, pipeline 1 lệnh)
  (2) Mô tả dữ liệu & phát hiện nghiệp vụ (đơn hàng TB, 11 ngành hàng, SLA cutoff 12:00, 37 tháng, 23 vùng)
  (3) Đánh giá ngắn gọn dễ hiểu & Demo THỰC TẾ 4 tab Dashboard Streamlit (có tương tác ngay trên slide
      bằng XÁC SUẤT THẬT tính từ models/*.joblib và đơn hàng THẬT từ test_predictions.csv!)

Ít công thức toán lý thuyết, tối đa ngôn ngữ thực tế, trực quan & thao tác demo.

Chạy:
    .venv\\Scripts\\python.exe src\\build_html_slides_practical_dataco.py
"""
from __future__ import annotations

import base64
import html
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
APP_DIR = ROOT / "app"
for _p in (ROOT, APP_DIR):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from dashboard_utils import BASELINE_FEATURES, scoring_features  # noqa: E402

PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "reports" / "tables"
FIGURES = ROOT / "reports" / "figures"
MODELS = ROOT / "models"
OUT_HTML = ROOT / "reports" / "slides_DataCo_ThucTe_Dashboard_GR02.html"


def img_uri(filename: str) -> str:
    path = FIGURES / filename
    if not path.exists():
        raise FileNotFoundError(f"Thiếu biểu đồ: {path}")
    return f"data:image/png;base64,{base64.b64encode(path.read_bytes()).decode('ascii')}"


def vn_int(x: int | float) -> str:
    return f"{int(round(x)):,}".replace(",", ".")


def vn_num(x: float, dec: int = 2) -> str:
    return f"{x:.{dec}f}".replace(".", ",")


def vn_pct(x: float, dec: int = 1) -> str:
    return f"{x * 100:.{dec}f}%".replace(".", ",")


def fig_card(filename: str, caption: str, note: str = "", max_h: str = "") -> str:
    style = f' style="max-height:{max_h}"' if max_h else ""
    note_html = f'<div class="fig-note">{note}</div>' if note else ""
    return (
        f'<figure class="fig-card">'
        f'<img src="{img_uri(filename)}"{style} alt="{html.escape(caption)}" '
        f'onclick="openLightbox(this.src, this.alt)">'
        f'<figcaption>{html.escape(caption)}</figcaption>'
        f'{note_html}</figure>'
    )


def html_table(headers: list[str], rows: list[list[str]], hl_row: int | None = None,
               compact: bool = False) -> str:
    cls = "data-tbl compact" if compact else "data-tbl"
    th = "".join(f"<th>{h}</th>" for h in headers)
    trs = []
    for i, r in enumerate(rows):
        rcls = ' class="hl-row"' if hl_row is not None and i == hl_row else ""
        tds = "".join(f"<td>{c}</td>" for c in r)
        trs.append(f"<tr{rcls}>{tds}</tr>")
    return f'<div class="tbl-wrap"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'


def slide_wrap(idx: int, total: int, part: str, badge: str, title: str, body: str,
               notes: str, dark: bool = False, footer_note: str = "") -> str:
    cls = "slide dark" if dark else "slide"
    hdr = "" if (dark and idx == 1) else (
        f'<div class="slide-hdr"><span class="badge {part}">{badge}</span>'
        f'<span class="hdr-right">GR02 · DataCo Thực tế &amp; Demo Dashboard</span></div>'
    )
    t_html = "" if (dark and idx == 1) else f'<h2 class="slide-title">{title}</h2>'
    ftr = (
        f'<div class="slide-ftr">'
        f'<span>{footer_note or "Đồ án thực tế KHDL & AI — UTH · Nhóm 02 (012012710702)"}</span>'
        f'<span>Slide {idx} / {total}</span></div>'
    )
    return (
        f'<section class="{cls}" data-slide="{idx}" data-part="{part}" data-notes="{html.escape(notes)}">'
        f'{hdr}{t_html}<div class="slide-body">{body}</div>{ftr}</section>'
    )


def build_eda_cat_json() -> str:
    specs = [
        ("market", "Thị trường giao hàng (5 vùng)", "market", "eda_market.csv"),
        ("payment", "Hình thức thanh toán (4 loại)", "payment_type", "eda_payment_type.csv"),
        ("segment", "Nhóm khách hàng (3 nhóm)", "customer_segment", "eda_customer_segment.csv"),
        ("value", "Giá trị đơn hàng USD (5 mức)", "value_group", "eda_order_value_group.csv"),
    ]
    out = {}
    for key, label, col, fname in specs:
        df = pd.read_csv(TABLES / fname)
        out[key] = {
            "label": label,
            "items": [
                {
                    "name": str(r[col]),
                    "orders": int(r["orders"]),
                    "rate": round(float(r["late_rate"]) * 100, 1),
                }
                for _, r in df.iterrows()
            ],
        }
    return json.dumps(out, ensure_ascii=False)


def compute_real_demo_scenarios() -> str:
    """Chạy .predict_proba() THẬT từ 4 mô hình đã lưu trong models/ trên 5 kịch bản đơn hàng."""
    model_paths = {
        "dummy": MODELS / "dummy_truc_chi.joblib",
        "lr": MODELS / "logistic_regression.joblib",
        "rf": MODELS / "ngoc_lan_random_forest.joblib",
        "mlp": MODELS / "tan_len_mlp.joblib",
    }
    models = {k: joblib.load(p) for k, p in model_paths.items()}
    display = {
        "dummy": "Dummy (đoán theo tỷ lệ chung)",
        "lr": "Logistic Regression",
        "rf": "Random Forest ★ (mô hình chính)",
        "mlp": "MLP (mạng nơ-ron)",
    }
    tau_mcc = {"dummy": 0.60, "lr": 0.50, "rf": 0.55, "mlp": 0.60}

    base = dict(
        order_month=10, order_weekday=2, payment_type="DEBIT",
        customer_segment="Consumer", market="Europe", order_region="Western Europe",
        primary_department="Fan Shop", n_items=2, total_quantity=3,
        avg_unit_price=120.0, avg_discount_rate=0.05, n_categories=1,
    )
    configs = [
        ("sameday_am", "Same Day · 09h sáng", "Same Day", 9,
         "Cùng 1 đơn hàng y hệt, nhưng đặt TRƯỚC 12:00 trưa → RF dự đoán an toàn (đúng hạn)!"),
        ("sameday_pm", "Same Day · 14h chiều", "Same Day", 14,
         "Chỉ đổi mỗi giờ đặt sang 14:00 chiều → RF bật ngay cảnh báo trễ (88%+), trong khi LR thuần KHÔNG nhận ra!"),
        ("first_am", "First Class · 10h sáng", "First Class", 10,
         "Gói First Class trong DataCo cam kết 1 ngày nhưng thực tế luôn giao 2 ngày → mọi mô hình đều báo động đỏ!"),
        ("second_pm", "Second Class · 14h chiều", "Second Class", 14,
         "Gói Second Class thực tế trễ khoảng 80% → xác suất dự đoán sát thực tế ~81%."),
        ("std_pm", "Standard Class · 14h chiều", "Standard Class", 14,
         "Gói phổ biến nhất (60% đơn hàng), trễ khoảng 40% → xác suất dự đoán sát thực tế ~42%."),
    ]
    out = []
    for cid, label, mode, hour, note in configs:
        d = {**base, "shipping_mode": mode, "order_hour": hour}
        ts = d["avg_unit_price"] * d["total_quantity"]
        td = ts * d["avg_discount_rate"]
        row = pd.DataFrame([dict(order_id="DEMO-001", total_sales=ts, total_order_value=ts - td, total_discount=td, **d)])
        x = scoring_features(row, BASELINE_FEATURES)
        preds = []
        for k in ["rf", "mlp", "lr", "dummy"]:
            mdl = models[k]
            pos_idx = int(np.flatnonzero(np.asarray(mdl.classes_) == 1)[0])
            p = float(mdl.predict_proba(x)[0, pos_idx])
            preds.append({
                "key": k,
                "name": display[k],
                "prob": round(p * 100, 1),
                "tau": vn_num(tau_mcc[k], 2),
                "alert": p >= tau_mcc[k],
            })
        out.append({
            "id": cid,
            "label": label,
            "summary": f"Gói {mode} · Đặt lúc {hour:02d}:00 · Thứ 4 tháng 10 · Europe / Western Europe · Fan Shop · 2 dòng SP (3 món, 342 USD sau CK)",
            "note": note,
            "preds": preds,
        })
    return json.dumps(out, ensure_ascii=False)


def build_real_topk_sample_json() -> str:
    """Lấy đơn hàng THẬT từ Frozen Test để mô phỏng chính xác bảng Tab 3 trên Dashboard."""
    preds = pd.read_csv(PROCESSED / "test_predictions.csv", dtype={"order_id": "string"})
    orders = pd.read_csv(PROCESSED / "orders_model_ready.csv", dtype={"order_id": "string"})
    merged = preds.merge(
        orders[["order_id", "shipping_mode", "order_hour", "market", "order_region", "total_order_value"]],
        on="order_id", how="left",
    ).sort_values("prob_rf", ascending=False).reset_index(drop=True)

    # Top 6 rủi ro cao nhất + 3 mẫu giữa/thấp để người xem thấy rõ cả 3 mức ưu tiên
    pick = pd.concat([
        merged.head(4),
        merged.loc[merged["shipping_mode"] == "Same Day"].head(2),
        merged.loc[merged["shipping_mode"] == "Second Class"].head(2),
        merged.loc[merged["shipping_mode"] == "Standard Class"].head(1),
        merged.tail(2),
    ]).drop_duplicates(subset=["order_id"]).sort_values("prob_rf", ascending=False)

    rows = []
    for idx, r in pick.iterrows():
        p = float(r["prob_rf"])
        rows.append({
            "order_id": str(r["order_id"]),
            "date": str(r["order_date"])[:16],
            "mode": str(r["shipping_mode"]),
            "hour": f"{int(r['order_hour']):02d}:00",
            "market": str(r["market"]),
            "value": f"${float(r['total_order_value']):,.0f}".replace(",", "."),
            "prob": round(p * 100, 1),
            "actual": "Trễ thật" if int(r["is_late"]) == 1 else "Đúng hạn",
            "alert": p >= 0.55,
        })
    return json.dumps(rows, ensure_ascii=False)


def main() -> None:
    data_manifest = json.loads((PROCESSED / "data_manifest.json").read_text(encoding="utf-8"))
    split_meta = json.loads((PROCESSED / "split_metadata.json").read_text(encoding="utf-8"))
    exp_meta = json.loads((PROCESSED / "experiment_metadata.json").read_text(encoding="utf-8"))

    clean_df = pd.read_csv(TABLES / "cleaning_summary.csv")
    dept_df = pd.read_csv(TABLES / "eda_primary_department.csv")
    sla_df = pd.read_csv(TABLES / "eda_sla_cutoff.csv")
    test_mcc = pd.read_csv(TABLES / "model_metrics_mcc.csv").set_index("model")
    topk_df = pd.read_csv(TABLES / "topk_analysis.csv")
    num_df = pd.read_csv(TABLES / "eda_numeric_overview.csv").set_index("feature")

    eda_cat_json = build_eda_cat_json()
    demo_json = compute_real_demo_scenarios()
    topk_sample_json = build_real_topk_sample_json()

    # Tỉ lệ Top 20% từng model
    tk20 = {
        m: topk_df[(topk_df["model"] == m) & (topk_df["k_label"] == "20%")].iloc[0]
        for m in ["dummy", "lr", "rf", "mlp"]
    }

    slides: list[tuple[str, str, str, str, str, bool, str]] = []

    # ── SLIDE 1: BÌA THỰC TẾ ──
    slides.append((
        "cover", "BÌA", "",
        f"""
        <div class="cover">
          <div class="cover-uni">ĐẠI HỌC GIAO THÔNG VẬN TẢI TP.HCM · VIỆN ĐÀO TẠO CHẤT LƯỢNG CAO · NHÓM 02</div>
          <div class="cover-pill">BÁO CÁO ĐỒ ÁN THỰC TẾ · TRỌNG TÂM DỮ LIỆU &amp; DEMO DASHBOARD</div>
          <h1 class="cover-title">Xử lý dữ liệu DataCo, khám phá thực tế<br>&amp; Demo Dashboard dự đoán giao hàng trễ</h1>
          <div class="cover-sub">
            Chú trọng <strong>quy trình làm sạch dữ liệu thực tế</strong>, <strong>mô tả hành vi đơn hàng</strong><br>
            và <strong>demo vận hành trực tiếp 4 tab Streamlit</strong> — gọn nhẹ, dễ hiểu, áp dụng ngay
          </div>
          <div class="cover-kpis">
            <div class="ck"><div class="ck-v">180.519 → 62.897</div><div class="ck-l">Dòng thô → Đơn hợp lệ (95,7%)</div></div>
            <div class="ck"><div class="ck-v">53 → 17</div><div class="ck-l">Cột gốc → Biến sạch lúc đặt</div></div>
            <div class="ck"><div class="ck-v">0,776 vs 0,774</div><div class="ck-l">LR+tương tác vs RF (ngang nhau)</div></div>
            <div class="ck"><div class="ck-v">4 tab</div><div class="ck-l">Dashboard tiếng Việt chạy thật</div></div>
          </div>
          <div class="cover-meta">
            <span><strong>GVHD:</strong> TS. Trần Thế Vinh</span>
            <span><strong>Mã HP:</strong> 012012710702</span>
            <span><strong>Dữ liệu:</strong> DataCo (2015–2018)</span>
            <span><strong>App:</strong> <code>streamlit run app/app.py</code></span>
          </div>
          <div class="cover-hint">Phím <b>→ / ← / Space</b> chuyển slide · <b>N</b> lời thoại · <b>G</b> lưới xem nhanh · <b>F</b> toàn màn hình · <b>Click ảnh</b> phóng to</div>
        </div>
        """,
        "Chào Thầy/Cô! Bản trình bày này đi thẳng vào thực tế: cách nhóm xử lý 180.519 dòng dữ liệu DataCo, những gì thực sự đang xảy ra trong dữ liệu giao hàng, và demo trực tiếp Dashboard tiếng Việt.",
        True, "",
    ))

    # ── SLIDE 2: LỘ TRÌNH 3 PHẦN & THÀNH VIÊN ──
    members = [
        ("1", "Dư Tấn Lên", "096206004014", "Nhóm trưởng · Pipeline, MLP & Dashboard"),
        ("2", "Lê Thị Ngọc Lan", "079306017714", "Mô hình Random Forest & kiểm chứng"),
        ("3", "Huỳnh Thị Lam Linh", "089306002004", "Xử lý 53 cột, làm sạch & EDA DataCo"),
        ("4", "Võ Trúc Chi", "052306005167", "Chia tập thời gian, Baseline & tích hợp"),
        ("5", "Nguyễn Lương Vĩnh Chi", "054306005382", "Đánh giá thực tế, Top-K & phân tích lỗi"),
    ]
    mem_html = "".join(
        f'<div class="mem-row"><div class="mem-av">{m[0]}</div>'
        f'<div class="mem-info"><strong>{m[1]}</strong> <span class="mem-id">{m[2]}</span>'
        f'<div class="mem-role">{m[3]}</div></div><div class="mem-pct">100%</div></div>'
        for m in members
    )
    slides.append((
        "prep", "LỘ TRÌNH & NHÓM", "Nội dung trình bày tập trung thực tế & Thành viên Nhóm 02",
        f"""
        <div class="two-col" style="grid-template-columns:1.12fr 0.88fr">
          <div class="stack">
            <div class="step-card s1">
              <div class="st-tag">PHẦN 1 · SLIDE 3–6 · ~3 PHÚT</div>
              <strong>Cách xử lý dữ liệu thực tế (từ file thô đến dữ liệu sạch)</strong>
              <p>3 file CSV gốc · Gom dòng SP về đơn hàng · Loại 2.855 đơn hủy/gian lận · Lọc 53 cột → 17 thông tin lúc đặt đơn · Đóng gói pipeline 1 lệnh.</p>
            </div>
            <div class="step-card s2">
              <div class="st-tag">PHẦN 2 · SLIDE 7–9 · ~2,5 PHÚT</div>
              <strong>Mô tả dữ liệu &amp; Phát hiện nghiệp vụ thực tế</strong>
              <p>Chân dung 1 đơn hàng TB · 11 ngành hàng bán chạy · Quy luật gói giao hàng × mốc 12:00 trưa · Xu hướng 37 tháng &amp; 23 khu vực.</p>
            </div>
            <div class="step-card s3">
              <div class="st-tag">PHẦN 3 · SLIDE 10–16 · ~5 PHÚT</div>
              <strong>Đánh giá 4 mô hình (gọn dễ hiểu) &amp; Demo Dashboard 4 tab</strong>
              <p>Đối chứng Luật đơn giản &amp; LR+tương tác · Ngưỡng thực tế &amp; Top-K trung thực · Demo Tab 1–4 · Hạn chế &amp; phạm vi áp dụng.</p>
            </div>
          </div>
          <div class="panel">
            <h3>Nhóm 02 (GR02) — Đóng góp 100% mỗi thành viên</h3>
            <div class="mem-list">{mem_html}</div>
            <div class="mini-note ok-note"><strong>Trọng tâm hôm nay:</strong> hạn chế công thức toán phức tạp, tập trung <strong>dữ liệu thật làm thế nào &amp; dùng vào việc gì!</strong></div>
          </div>
        </div>
        """,
        "Trình bày nhanh bố cục 3 phần rõ ràng, gần gũi nghiệp vụ: xử lý dữ liệu, mô tả dữ liệu và demo trực tiếp Dashboard.",
        False, "Thời lượng gợi ý: ~10 phút (có thể demo trực tiếp thêm app Streamlit ở Slide 11–13).",
    ))

    # ── SLIDE 3: BỨC TRANH 3 FILE CSV GỐC ──
    csv_rows = [
        ["<strong>DataCoSupplyChainDataset.csv</strong>", "91,5 MB", "180.519 dòng × 53 cột", '<span class="pill-ok">DÙNG CHÍNH · Xử lý kỹ</span><br>Đơn hàng, giờ đặt, gói giao, khu vực, trạng thái, nhãn trễ'],
        ["DescriptionDataCoSupplyChain.csv", "3,4 KB", "53 dòng × 2 cột", '<span class="pill-info">THAM KHẢO</span><br>Bảng giải thích ý nghĩa từng cột trong file chính'],
        ["tokenized_access_logs.csv", "91,0 MB", "469.977 dòng × 8 cột", '<span class="pill-muted">KHÔNG DÙNG</span><br>Log lượt xem web ẩn danh, <strong>không có mã đơn</strong> để ghép'],
    ]
    slides.append((
        "prep", "PHẦN 1 · DỮ LIỆU ĐẦU VÀO", "Bộ dữ liệu thực tế có gì? (3 tệp CSV & Lý do đổi từ Olist cũ)",
        f"""
        <div class="two-col" style="grid-template-columns:1.08fr 0.92fr">
          <div class="stack">
            <div class="panel">
              <h3>Mở thư mục dữ liệu tải về (Kaggle / Mendeley): đúng 3 tệp CSV</h3>
              {html_table(["Tên file CSV", "Dung lượng", "Kích thước", "Nhóm xử lý thế nào?"], csv_rows, hl_row=0, compact=True)}
              <div class="mini-note"><strong>Kinh nghiệm thực tế:</strong> File chính phải đọc bằng <code>encoding="latin1"</code> (nếu dùng <code>utf-8</code> mặc định sẽ lỗi ngay vì tên địa danh có dấu tiếng Pháp/Tây Ban Nha).</div>
            </div>
            <div class="panel accent-left">
              <h3>Lý do chuyển từ Olist cũ sang DataCo (diễn đạt công bằng)</h3>
              <ul class="tight">
                <li><strong>Lưu ý quan trọng:</strong> <em>không so trực tiếp AP thô</em> vì AP phụ thuộc tỷ lệ lớp (Olist <strong>4,3%</strong> vs DataCo <strong>57,3%</strong>). Điểm AP cao hơn <strong>không</strong> tự động có nghĩa bài toán tốt hơn.</li>
                <li><strong>Lý do thực tế:</strong> DataCo gọn trong <strong>1 bảng chính 53 cột</strong> và có tín hiệu rõ ràng tại thời điểm đặt đơn (<code>ΔAP: +0,281 vs +0,004</code>), phù hợp để minh họa trọn vẹn quy trình KHDL từ làm sạch → mô hình → Dashboard.</li>
              </ul>
            </div>
          </div>
          <div>
            {fig_card("ch06_olist_vs_dataco.png", "Đối chiếu AP và mức vượt baseline (ΔAP) giữa Olist & DataCo", "Cần đọc khung phải (ΔAP) thay vì so AP thô vì tỷ lệ lớp hai bộ dữ liệu khác xa nhau.")}
          </div>
        </div>
        """,
        "Giải thích thật đời thường: mở file zip tải trên Kaggle có đúng 3 file CSV — file chính 180.519 dòng, file từ điển 53 dòng, và file log web 469.977 dòng không nối được vì thiếu mã đơn hàng.",
        False, "Nguồn: Kaggle shashwatwork/dataco-smart-supply-chain-for-big-data-analysis (DOI: 10.17632/8gx2fvg2k6.5).",
    ))

    # ── SLIDE 4: PHỄU LÀM SẠCH DỮ LIỆU THỰC TẾ ──
    funnel_steps = [
        ("180.519", "dòng sản phẩm thô", "1 đơn mua 3 món sẽ chiếm 3 dòng lặp lại", "#1d4ed8"),
        ("65.752", "đơn hàng duy nhất", "Gom theo mã Order Id (kiểm tra 0 dòng bị mâu thuẫn)", "#0284c7"),
        ("62.897", "đơn hàng hợp lệ", "Bỏ 2.855 đơn hủy/gian lận bị hệ thống gắn nhầm là 'đúng hạn'", "#059669"),
        ("62.505", "đơn sẵn sàng chạy", "Tách 392 đơn ở biên cắt ngày chưa kịp giao xong", "#0f2e5c"),
    ]
    funnel_html = "".join(
        f'<div class="fn-row" style="border-left:5px solid {c}">'
        f'<div class="fn-num" style="color:{c}">{n}</div>'
        f'<div><strong>{t}</strong><div class="fn-desc">{d}</div></div></div>'
        for n, t, d, c in funnel_steps
    )
    slides.append((
        "prep", "PHẦN 1 · LÀM SẠCH DỮ LIỆU", "Phễu làm sạch: Biến 180.519 dòng lộn xộn thành 62.505 đơn sạch",
        f"""
        <div class="two-col" style="grid-template-columns:1.05fr 0.95fr">
          <div class="stack">
            <div class="panel">
              <h3>4 bước lọc dữ liệu thực tế (từ file gốc → sẵn sàng đưa vào app)</h3>
              <div class="funnel-stack">{funnel_html}</div>
            </div>
            <div class="mini-card">
              <strong>Lỗi bẩn &amp; Phạm vi áp dụng:</strong> <strong>1.367 đơn hủy</strong> (<code>CANCELED</code>, 2,08%) và <strong>1.488 đơn nghi gian lận</strong> (<code>SUSPECTED_FRAUD</code>, 2,26%) — tổng <strong>2.855 / 65.752 đơn (4,34%)</strong> — bị gắn nhầm <code>Late_delivery_risk = 0</code>. <strong>Phạm vi:</strong> tại lúc đặt đơn chưa biết trước đơn nào sẽ hủy/gian lận, nên mô hình <strong>chỉ áp dụng cho đơn hợp lệ ngoài hai nhóm này (95,66%)</strong>.
            </div>
          </div>
          <div class="stack">
            {fig_card("ch03_label_balance.png", "Trước và sau khi loại 2.855 đơn hủy / gian lận", "36.048 đơn trễ (57,3%) · 26.849 đơn đúng hạn (42,7%) — gần cân bằng.", max_h="205px")}
            {fig_card("diag_temporal_split_flow.png", "Chia dữ liệu theo thứ tự thời gian (trước học — sau kiểm tra)", "Loại 199 đơn chưa giao xong ở Train & 193 đơn ở Val; giữ nguyên 9.435 đơn cuối để chấm điểm.", max_h="195px")}
          </div>
        </div>
        """,
        "Nói ngắn gọn dễ nhớ: 180.519 dòng → gom 65.752 đơn (0 mâu thuẫn) → loại 2.855 đơn hủy/gian lận còn 62.897 → tách 392 đơn chưa giao xong ở ranh ngày còn 62.505 đơn dùng chạy thật.",
        False, "Vì sao không chia ngẫu nhiên? Ngoài đời thực bạn chỉ có dữ liệu quá khứ để đoán đơn mới sắp đặt!",
    ))

    # ── SLIDE 5: LỌC 53 CỘT → 17 THÔNG TIN CÓ THẬT LÚC ĐẶT ĐƠN ──
    audit_rows = [
        ['<span class="pill-ok">GIỮ LẠI · 17 thông tin</span>', "<code>order_date</code> (tháng/thứ/giờ), số món, số lượng, tiền hàng, chiết khấu, đơn giá, số danh mục, gói giao, thanh toán, nhóm KH, thị trường, khu vực, ngành hàng chính", "Khách vừa bấm <strong>“Đặt hàng”</strong> là hệ thống đã có đủ ngay lúc đó!"],
        ['<span class="pill-bad">CẤM DÙNG · 4 cột lộ đáp án</span>', "<code>Delivery Status</code>, <code>Days for shipping (real)</code>, <code>shipping date</code>, <code>Order Status</code>", "Chỉ biết <strong>sau khi đã giao xong</strong> (riêng <code>Delivery Status</code> trùng 100% đáp án)."],
        ['<span class="pill-warn">BỎ · 2 cột thiếu nặng</span>', "<code>Product Description</code> (thiếu <strong>100%</strong>), <code>Order Zipcode</code> (thiếu <strong>86,2%</strong>)", "Gần như trống rỗng, giữ lại chỉ gây rác và làm chậm hệ thống."],
        ['<span class="pill-muted">BỎ · 30 cột thừa/nhạy cảm</span>', "Email/Password (<code>XXXXXXXXX</code>), tên, đường phố, link ảnh, cột hằng số <code>Product Status=0</code>, lợi nhuận sau đối soát, số ngày hẹn (trùng gói giao), <strong>3.597 thành phố</strong>...", "Thông tin cá nhân, trùng lặp hoặc quá vụn (khó tổng quát hóa đơn mới)."],
    ]
    bar_segs = [
        ("17 dùng tạo đặc trưng", 17, "#059669"),
        ("1 mã gom", 1, "#0284c7"),
        ("4 lộ đáp án", 4, "#dc2626"),
        ("2 thiếu nặng", 2, "#7c3aed"),
        ("29 thừa/PII/trùng", 29, "#64748b"),
    ]
    bar_html = "".join(f'<div class="seg-item" style="flex:{s[1]};background:{s[2]}">{s[1]} · {s[0]}</div>' for s in bar_segs)
    slides.append((
        "prep", "PHẦN 1 · CHỌN CỘT THỰC TẾ", "Lọc 53 cột gốc: Chỉ giữ 17 thông tin CÓ THẬT lúc khách bấm đặt đơn",
        f"""
        <div class="panel" style="margin-bottom:10px">
          <h3>Phân loại nhanh toàn bộ 53 cột trong file CSV gốc</h3>
          <div class="seg-bar">{bar_html}</div>
          <div class="mini-note"><strong>Quy tắc vàng ngoài đời thực:</strong> muốn dự đoán đơn hàng có trễ không ngay khi khách vừa đặt, ta <strong>CHỈ ĐƯỢC PHÉP</strong> dùng những gì đã xuất hiện trên màn hình thanh toán lúc đó!</div>
        </div>
        <div class="panel">
          <h3>Bảng quyết định giữ / bỏ theo ngôn ngữ vận hành</h3>
          {html_table(["Nhóm", "Cột tiêu biểu", "Lý do thực tế"], audit_rows, hl_row=0, compact=False)}
        </div>
        """,
        "Giải thích cực dễ hiểu cho giảng viên: tưởng tượng nhân viên kho nhìn phiếu đặt hàng lúc khách vừa thanh toán — có thấy được số ngày giao thực tế chưa? Chưa! Nên 4 cột đó bị cấm tuyệt đối. Nhờ vậy hệ thống mới dùng được ngoài đời.",
        False, "Trong 17 thông tin sạch giữ lại có đúng 0 ô bị thiếu (0 null).",
    ))

    # ── SLIDE 6: QUY TRÌNH PIPELINE THỰC TẾ & ĐÓNG GÓI CHO APP ──
    pipe_cards = [
        ("1. Đọc & Chuẩn hóa", "Đọc file <code>latin1</code>, đổi cột ngày sang định dạng <code>datetime</code>, cắt khoảng trắng thừa trong tên cột và chuỗi."),
        ("2. Gom cấp đơn & Tạo biến", "Tính tổng tiền, tổng số lượng, chiết khấu TB, đếm số danh mục, chọn ngành hàng chính, tách <code>tháng / thứ / giờ đặt</code>."),
        ("3. Xử lý thiếu & Mã hóa", "Điền giá trị thiếu (nếu dữ liệu mới có), đưa biến tiền về cùng thang đo, chuyển chữ thành mã số (chỉ học từ dữ liệu cũ <strong>Train</strong>)."),
        ("4. Đóng gói 1 file duy nhất", "Lưu chung bước xử lý + mô hình vào <code>models/*.joblib</code> &amp; khóa kiểm tra <strong>SHA256</strong> để Dashboard chạy khớp 100%, không lệch số."),
    ]
    p_html = "".join(f'<div class="mini-box"><strong>{a}</strong><p>{b}</p></div>' for a, b in pipe_cards)
    slides.append((
        "prep", "PHẦN 1 · PIPELINE TỰ ĐỘNG", "Tự động hóa xử lý dữ liệu bằng 1 lệnh chạy & Đóng gói dùng ngay",
        f"""
        <div class="stack">
          <div>{fig_card("diag_pipeline_overview.png", "Luồng xử lý tự động end-to-end (src/pipeline_dataco.py)", "Mọi bước từ file CSV thô → dữ liệu sạch → mô hình → Dashboard đều chạy lại giống hệt nhau.", max_h="265px")}</div>
          <div class="four-grid">{p_html}</div>
          <div class="cmd-strip">
            <span><strong>Lệnh chạy lại toàn bộ pipeline:</strong> <code>python src/pipeline_dataco.py</code></span>
            <span><strong>Lệnh mở Dashboard demo:</strong> <code>streamlit run app/app.py</code></span>
          </div>
        </div>
        """,
        "Nhấn mạnh tính thực tế & dễ bảo trì: không phải sửa tay Excel, toàn bộ quy trình xử lý 180.519 dòng gói trong 1 lệnh Python, và bước tiền xử lý đóng gói liền với mô hình để đưa file CSV mới vào app vẫn chạy trơn tru.",
        False, "Xử lý an toàn cả ngành hàng mới chưa từng gặp (handle_unknown='ignore') → app không bao giờ bị crash.",
    ))

    # ── SLIDE 7: MÔ TẢ DỮ LIỆU — CHÂN DUNG ĐƠN HÀNG & 11 NGÀNH HÀNG ──
    dept_rows = []
    for _, r in dept_df.head(8).iterrows():
        dept_rows.append([
            str(r["primary_department"]),
            vn_int(r["orders"]),
            vn_pct(float(r["orders"]) / 62897.0, 1),
            vn_pct(float(r["late_rate"]), 1),
        ])
    slides.append((
        "eda", "PHẦN 2 · MÔ TẢ DỮ LIỆU", "Chân dung 1 đơn hàng DataCo, Ngành hàng & Các nhóm khách hàng",
        f"""
        <div class="kpi-row4">
          <div class="kpi-mini"><strong>{vn_num(float(num_df.loc['n_items','mean']),2)}</strong><span>dòng SP / đơn (1–5)</span></div>
          <div class="kpi-mini"><strong>{vn_num(float(num_df.loc['total_quantity','mean']),2)}</strong><span>món hàng / đơn (1–24)</span></div>
          <div class="kpi-mini"><strong>{vn_num(float(num_df.loc['total_order_value','mean']),1)} USD</strong><span>giá trị TB sau giảm giá</span></div>
          <div class="kpi-mini"><strong>{vn_pct(float(num_df.loc['avg_discount_rate','mean']),1)}</strong><span>tỷ lệ chiết khấu TB</span></div>
        </div>
        <div class="two-col" style="grid-template-columns:0.95fr 1.05fr;margin-top:10px">
          <div class="panel">
            <h3>Top 8 ngành hàng nhiều đơn nhất (tổng 11 ngành)</h3>
            {html_table(["Ngành hàng chính", "Số đơn", "Tỷ trọng", "Tỷ lệ trễ"], dept_rows, hl_row=0, compact=True)}
            <div class="mini-note">Riêng 3 ngành đầu (<strong>Fan Shop, Apparel, Golf</strong>) đã chiếm hơn <strong>81%</strong> toàn bộ đơn hàng!</div>
          </div>
          <div class="panel">
            <h3>Khám phá nhanh các nhóm phụ (bấm chuyển góc nhìn!)</h3>
            <div class="tab-bar" id="edaTabs">
              <button class="tab-btn active" onclick="renderEdaCat('market', this)">Thị trường (5)</button>
              <button class="tab-btn" onclick="renderEdaCat('payment', this)">Thanh toán (4)</button>
              <button class="tab-btn" onclick="renderEdaCat('segment', this)">Khách hàng (3)</button>
              <button class="tab-btn" onclick="renderEdaCat('value', this)">Giá trị đơn (5)</button>
            </div>
            <div id="edaCatSubtitle" class="mini-sub"></div>
            <div id="edaCatBars" class="cat-bars"></div>
            <div class="mini-note ok-note"><strong>Nhận xét thực tế:</strong> Khách trả thẻ hay tiền mặt, đơn 100 USD hay 1.000 USD thì tỷ lệ trễ đều gần như nhau (<strong>~56,5%–57,7%</strong>)!</div>
          </div>
        </div>
        """,
        "Vẽ ra bức tranh thật sống động cho Hội đồng: mỗi đơn TB mua gần 6 món, trị giá ~503 USD, giảm giá 10%. Fan Shop & Apparel chiếm hơn 2/3 lượng đơn. Bấm chuyển 4 tab bên phải để thấy tiền nhiều hay ít không hề làm thay đổi tỷ lệ giao trễ.",
        False, "3 ngành nhỏ còn lại: Pet Shop (472 đơn), Book Shop (391), Health & Beauty (346).",
    ))

    # ── SLIDE 8: QUY LUẬT THỰC TẾ LỚN NHẤT — GÓI GIAO HÀNG × 12:00 TRƯA ──
    mode_cards = [
        ("First Class", "9.602 đơn (15,3%)", "100,0% trễ", "#dc2626", "Hẹn giao 1 ngày nhưng thực tế luôn mất 2 ngày → hứa quá gấp!"),
        ("Same Day", "3.407 đơn (5,4%)", "0% sáng · 100% chiều", "#d97706", "Đặt trước 12:00 giao kịp trong ngày; qua 12:00 là trễ 100%!"),
        ("Second Class", "12.256 đơn (19,5%)", "~80,0% trễ", "#ea580c", "Hẹn 2 ngày nhưng thực tế giao từ 2 đến 6 ngày."),
        ("Standard Class", "37.632 đơn (59,8%)", "~39,8% trễ", "#059669", "Gói phổ biến nhất, hẹn 4 ngày, thực tế giao từ 2 đến 6 ngày."),
    ]
    mc_html = "".join(
        f'<div class="mode-card" style="border-top:4px solid {c}">'
        f'<div class="mc-top"><strong>{n}</strong><span>{cnt}</span></div>'
        f'<div class="mc-rate" style="color:{c}">{r}</div>'
        f'<div class="mc-txt">{t}</div></div>'
        for n, cnt, r, c, t in mode_cards
    )
    slides.append((
        "eda", "PHẦN 2 · PHÁT HIỆN NGHIỆP VỤ", "Phát hiện đắt giá nhất: Gói giao hàng & mốc giờ chốt 12:00 trưa!",
        f"""
        <div class="two-col" style="grid-template-columns:1fr 1fr">
          <div>{fig_card("ch03_sla_cutoff.png", "Tỷ lệ giao trễ theo gói vận chuyển & buổi sáng / chiều", "Same Day tách hẳn thành 2 thái cực: sáng 0% — chiều 100%!", max_h="255px")}</div>
          <div>{fig_card("ch03_order_hour.png", "Tỷ lệ giao trễ tăng vọt ngay tại 12:00 trưa", "Từ 11h (53,7%) bật thẳng lên 12h (62,3%) — chỉ trong đúng 1 giờ!", max_h="255px")}</div>
        </div>
        <div class="four-grid" style="margin-top:10px">{mc_html}</div>
        """,
        "Slide này không cần 1 chữ toán nào nhưng cực kỳ thuyết phục! Chỉ cần nhìn vào 4 thẻ dưới cùng là bất kỳ chủ doanh nghiệp hay giảng viên nào cũng thấy ngay vấn đề nằm ở cam kết First Class và giờ chốt đơn 12:00 của Same Day.",
        False, "Tổng cộng 62.897 đơn hợp lệ (Standard Class chiếm gần 60% lượng đơn toàn hệ thống).",
    ))

    # ── SLIDE 9: 37 THÁNG & 23 KHU VỰC ──
    slides.append((
        "eda", "PHẦN 2 · THỜI GIAN & ĐỊA LÝ", "37 tháng vận hành (2015–2018) & Bản đồ 23 khu vực giao hàng",
        f"""
        <div class="two-col" style="grid-template-columns:1fr 1fr">
          <div class="stack">
            {fig_card("ch03_monthly.png", "Số đơn & tỷ lệ trễ từng tháng (01/2015–01/2018)", "Cuối 2017 lượng đơn tăng mạnh >2.000/tháng nhưng tỷ lệ trễ vẫn đều ~56–59%.", max_h="210px")}
            {fig_card("temporal_split.png", "Cách nhóm cắt dữ liệu theo thời gian (70/15/15)", "Train (xanh) · Val (vàng) · Test (đỏ): giai đoạn cuối có 5 ngành hàng MỚI!", max_h="190px")}
          </div>
          <div class="stack">
            {fig_card("ch03_order_region.png", "Tỷ lệ giao trễ của 23 khu vực giao hàng", "Chênh lệch rất nhỏ quanh 57,3% (Canada 52,6% → Central Africa 60,0%).", max_h="305px")}
            <div class="mini-card">
              <strong>Ý nghĩa thực tế:</strong> Vấn đề giao trễ <strong>không bị dồn vào riêng 1 khu vực hay 1 mùa cao điểm</strong> — nó là vấn đề hệ thống của cách hứa hẹn thời gian giao hàng trên toàn cầu!
            </div>
          </div>
        </div>
        """,
        "Tóm gọn 2 bức ảnh: theo thời gian thì cuối 2017 bán chạy hơn nhưng tỷ lệ trễ vẫn ổn định quanh 57%; theo khu vực thì 23 vùng đều xấp xỉ nhau. Điều đó chứng tỏ sửa quy trình hẹn SLA hiệu quả hơn là chỉ đổi đối tác ở 1 vùng.",
        False, "Ở giai đoạn Test (09/2017–01/2018), dữ liệu chỉ còn Europe & Pacific Asia và xuất hiện 5 ngành hàng mới.",
    ))

    # ── SLIDE 10: ĐÁNH GIÁ MÔ HÌNH #1 — BẢNG ĐỐI CHỨNG LUẬT ĐƠN GIẢN, LR+TƯƠNG TÁC & 4 MÔ HÌNH ──
    rev_comp = pd.read_csv(TABLES / "lecturer_review_comparison.csv").set_index("model")
    rule_r = rev_comp.loc["rule"]
    lri_r = rev_comp.loc["lr_inter"]

    def _lbl_mcc(m: str, base: str) -> str:
        t_val = vn_num(float(test_mcc.loc[m, "threshold"]), 2)
        return f"<strong>{base}</strong> (<code>τ={t_val}</code>)"

    mcc_tbl_rows = [
        [
            "<strong>Luật đơn giản</strong> (3 đ.kiện)",
            vn_pct(float(rule_r["precision"]), 2),
            vn_pct(float(rule_r["recall"]), 2),
            vn_pct(float(rule_r["specificity"]), 2),
            vn_num(float(rule_r["f1"]), 4),
            vn_pct(float(rule_r["accuracy"]), 2),
            vn_pct(float(rule_r["balanced_accuracy"]), 2),
            f"<strong>{vn_num(float(rule_r['mcc']), 4)}</strong>",
            f"<strong>{vn_int(rule_r['fp'])}</strong>",
        ]
    ]
    for m, base in [("dummy", "Dummy"), ("lr", "LR thuần"), ("rf", "Random Forest ★"), ("mlp", "MLP")]:
        r = test_mcc.loc[m]
        mcc_tbl_rows.append([
            _lbl_mcc(m, base),
            vn_pct(float(r["precision"]), 2),
            vn_pct(float(r["recall"]), 2),
            vn_pct(float(r["specificity"]), 2),
            vn_num(float(r["f1"]), 4),
            vn_pct(float(r["accuracy"]), 2),
            vn_pct(float(r["balanced_accuracy"]), 2),
            f"<strong>{vn_num(float(r['mcc']), 4)}</strong>" if m == "rf" else vn_num(float(r["mcc"]), 4),
            vn_int(r["FP"]),
        ])
    mcc_tbl_rows.append([
        "<strong>LR + tương tác</strong> (<code>C=1,0; τ=0,50</code>)",
        vn_pct(float(lri_r["precision"]), 2),
        vn_pct(float(lri_r["recall"]), 2),
        vn_pct(float(lri_r["specificity"]), 2),
        vn_num(float(lri_r["f1"]), 4),
        vn_pct(float(lri_r["accuracy"]), 2),
        vn_pct(float(lri_r["balanced_accuracy"]), 2),
        vn_num(float(lri_r["mcc"]), 4),
        vn_int(lri_r["fp"]),
    ])

    rank_tbl_rows = [
        ["<strong>Luật đơn giản (0/1)</strong>", vn_num(float(rule_r["roc_auc"]), 4), vn_num(float(rule_r["ap"]), 4), "9,9555", vn_num(float(rule_r["brier"]), 4), "Không có xác suất liên tục (kém Top-K / Log-Loss)"],
        ["<strong>Dummy (Prior)</strong>", vn_num(float(test_mcc.loc["dummy", "ROC_AUC"]), 4), vn_num(float(test_mcc.loc["dummy", "AP"]), 4), vn_num(float(test_mcc.loc["dummy", "log_loss"]), 4), vn_num(float(test_mcc.loc["dummy", "brier_score"]), 4), "Mốc nền tỷ lệ chung (57,3%)"],
        ["<strong>LR thuần</strong>", vn_num(float(test_mcc.loc["lr", "ROC_AUC"]), 4), vn_num(float(test_mcc.loc["lr", "AP"]), 4), vn_num(float(test_mcc.loc["lr", "log_loss"]), 4), vn_num(float(test_mcc.loc["lr", "brier_score"]), 4), "Thiếu tương tác mốc 12:00"],
        ["<strong>LR + tương tác ★</strong>", f"<strong>{vn_num(float(lri_r['roc_auc']), 4)}</strong>", f"<strong>{vn_num(float(lri_r['ap']), 4)}</strong>", f"<strong>{vn_num(float(lri_r['log_loss']), 4)}</strong>", f"<strong>{vn_num(float(lri_r['brier']), 4)}</strong>", "<strong>Đơn giản, dễ giải thích, ngang RF! (val AP 0,8567)</strong>"],
        ["<strong>Random Forest ★</strong>", vn_num(float(test_mcc.loc["rf", "ROC_AUC"]), 4), vn_num(float(test_mcc.loc["rf", "AP"]), 4), vn_num(float(test_mcc.loc["rf", "log_loss"]), 4), vn_num(float(test_mcc.loc["rf", "brier_score"]), 4), "Tự học mốc 12:00 (không cần tạo biến tay)"],
        ["<strong>MLP (Mạng nơ-ron)</strong>", vn_num(float(test_mcc.loc["mlp", "ROC_AUC"]), 4), vn_num(float(test_mcc.loc["mlp", "AP"]), 4), vn_num(float(test_mcc.loc["mlp", "log_loss"]), 4), vn_num(float(test_mcc.loc["mlp", "brier_score"]), 4), "Xếp sau RF &amp; LR+tương tác"],
    ]

    slides.append((
        "demo", "PHẦN 3 · ĐÁNH GIÁ MÔ HÌNH (1/3)", "Đối chứng công bằng: Luật đơn giản, LR + tương tác & 4 mô hình (n = 9.435)",
        f"""
        <div class="stack">
          <div class="panel">
            <h3>1. Bảng chỉ số tại ngưỡng <code>τ_MCC</code> (đối chứng trực tiếp Luật: “First | Second | Same Day ≥ 12h → báo trễ”)</h3>
            {html_table(["Phương án (chốt từ Val)", "Precision", "Recall", "Spec.", "F1", "Accuracy", "Bal. Acc", "MCC", "FP ↓"], mcc_tbl_rows, hl_row=0, compact=True)}
          </div>
          <div class="panel">
            <h3>2. Chỉ số xếp hạng &amp; xác suất (Bootstrap 95%: <code>ΔAUC LR+t.tác − RF = +0,0021 [−0,004; +0,009]</code> → không khác biệt có ý nghĩa!)</h3>
            {html_table(["Phương án", "ROC-AUC ↑", "AP ↑", "Log-Loss ↓", "Brier ↓", "Vai trò &amp; đóng góp thực tế"], rank_tbl_rows, hl_row=3, compact=True)}
            <div class="mini-note ok-note"><strong>Học máy đóng góp thêm gì so với Luật đơn giản?</strong> Ở phân loại nhị phân, <strong>RF ngang ngửa Luật</strong> (<code>ΔMCC = −0,0015 [−0,0039; +0,0007]</code>). Giá trị thật của ML là: <strong>(1)</strong> tự phát hiện mốc 12:00 (luật chỉ viết được <em>sau</em> EDA), <strong>(2)</strong> xuất xác suất chuẩn hơn hẳn (<code>Brier 0,175–0,178 vs 0,276</code>), và <strong>(3)</strong> mở rộng được khi có thêm dữ liệu vận hành thật.</div>
          </div>
        </div>
        """,
        "Trả lời thẳng câu góp ý quan trọng nhất của Thầy! Luật đơn giản đạt MCC=0,5062, ngang ngửa RF (0,5047, chênh lệch Bootstrap không có ý nghĩa). Ngoài ra, LR + thêm đúng 1 tương tác mode×buổi (C=1,0) đạt AUC=0,7756, ngang/nhỉnh nhẹ RF (0,7735) nhưng đơn giản và dễ giải thích hơn nhiều.",
        False, "Luật đơn giản: First Class | Second Class | Same Day từ 12:00 → dự đoán trễ. Chạy trên đúng 9.435 đơn Frozen Test.",
    ))

    # ── SLIDE 11: ĐÁNH GIÁ MÔ HÌNH #2 — ĐƯỜNG CONG ROC/PR, ĐỘ TIN CẬY & MỐC THAM CHIẾU ──
    slides.append((
        "demo", "PHẦN 3 · ĐÁNH GIÁ MÔ HÌNH (2/3)", "Đường cong đánh giá, Độ tin cậy & Chọn ngưỡng thực tế (vs mốc tham chiếu)",
        f"""
        <div class="two-col" style="grid-template-columns:1.12fr 0.88fr">
          <div>{fig_card("roc_pr_curves_test.png", "Đường ROC & Precision–Recall (so với mốc tham chiếu ước lượng từ Train*)", "*Đường chấm đen là mốc tham chiếu ước lượng từ Train (n=43.828) theo (gói VC × buổi đặt) → AUC 0,7747 (không phải giới hạn lý thuyết tuyệt đối; LR+t.tác đạt 0,7756 do dao động mẫu).", max_h="252px")}</div>
          <div>{fig_card("calibration_curve_test.png", "Độ tin cậy xác suất (nói 80% trễ thì thực tế phải ~80%)", "LR bám đường chéo sát nhất (ECE 0,0175); RF có ECE 0,0446 nhưng tách nhóm tốt hơn (Brier 0,1783).", max_h="252px")}</div>
        </div>
        <div class="panel" style="margin-top:9px">
          <h3>So sánh chọn ngưỡng sai vs đúng cho Random Forest trên Frozen Test</h3>
          <div class="cmp-pair">
            <div class="cmp-bad"><strong>Tối ưu F1 (τ = 0,25) — bùng nổ báo nhầm</strong><br>Bắt hết 5.429 đơn trễ nhưng <b>báo nhầm tới 3.793 đơn!</b><br>Precision chỉ <strong>58,9%</strong> · MCC = 0,177</div>
            <div class="cmp-arrow">→</div>
            <div class="cmp-good"><strong>Tối ưu MCC (τ = 0,55) — cân bằng 2 lớp</strong><br><b>Báo nhầm giảm 90% (chỉ còn 376 đơn!)</b><br>Precision <strong>89,5%</strong> · Rec 58,9% · MCC = <strong>0,505</strong></div>
          </div>
        </div>
        """,
        "Đã đổi tên gọi theo góp ý Thầy: không gọi quá mạnh là 'giới hạn Bayes', mà gọi là 'mốc tham chiếu ước lượng từ tập Train (n=43.828) theo shipping_mode × buổi đặt'. Giải thích thêm LR+tương tác nhỉnh hơn nhẹ (0,7756 vs 0,7747) nằm hoàn toàn trong dao động mẫu hữu hạn.",
        False, "Lưu ý: trên nhãn ảnh PNG gốc còn dòng chú giải cũ 'Bayes Limit'; hiểu chuẩn là mốc tham chiếu ước lượng từ Train.",
    ))

    # ── SLIDE 12: ĐÁNH GIÁ MÔ HÌNH #3 — DIỄN GIẢI TRUNG THỰC TOP-K & ABLATION ──
    unc_rows = [
        ["<strong>Nhóm chắc chắn trễ</strong> (First + SameDay ≥12h)", "1.708", "18,10%", "100,00%", "Khiến <em>Top 10% = 100%</em> là dễ đạt!"],
        ["<strong>Nhóm chắc chắn đúng hạn</strong> (SameDay &lt;12h)", "238", "2,52%", "0,00%", "Gói nhỏ, tách bạch rõ ràng"],
        ["<strong>Nhóm bất định</strong> (Second + Standard)", "<strong>7.489</strong>", "<strong>79,37%</strong>", "49,69%", "LR 0,652 · RF 0,650 · Luật 0,650"],
        ["<strong>Riêng Standard Class</strong> (dao động 2–6 ngày)", "5.646", "59,84%", "39,71%", "LR 0,503 · RF 0,499 (≈ ngẫu nhiên!)"],
    ]
    slides.append((
        "demo", "PHẦN 3 · ĐÁNH GIÁ MÔ HÌNH (3/3)", "Nhìn thẳng vào Top-K (không thổi phồng) & Kiểm chứng 0 rò rỉ",
        f"""
        <div class="two-col" style="grid-template-columns:1fr 1fr">
          <div class="stack">
            {fig_card("topk_test.png", "Precision@K và Lift@K — lưu ý Top 10% cả LR/RF/MLP đều đạt 100%!", "Vì 18,1% tập Test vốn thuộc nhóm chắc chắn trễ, nên Top 10% đạt 100% KHÔNG phải thành tích riêng của RF.", max_h="200px")}
            <div class="panel">
              <h3>Bóc tách thực tế từng nhóm độ khó trên Test (n = 9.435)</h3>
              {html_table(["Nhóm đơn hàng", "n", "Tỷ trọng", "Tỷ lệ trễ", "ROC-AUC thực tế"], unc_rows, hl_row=2, compact=True)}
            </div>
          </div>
          <div class="stack">
            {fig_card("ch06_ablation_and_bayes.png", "Ablation: bỏ gói giao hàng rơi thẳng về 0,523 (0 rò rỉ ẩn)", "Chứng minh tín hiệu tập trung gần hết ở shipping_mode × buổi đặt (LR+tương tác = RF = Mốc Train).", max_h="200px")}
            <div class="panel accent-left">
              <h3>3 kết luận thẳng thắn sau kiểm chứng</h3>
              <ul class="tight">
                <li><strong>Không thổi phồng Top 10%:</strong> <code>1.708</code> đơn (<strong>18,1%</strong>) luôn trễ nên mọi mô hình (cả Luật) đều lấy đúng 100% ở Top 10%.</li>
                <li><strong>Bỏ gói giao hàng:</strong> 16 cột còn lại chỉ đạt <strong>AUC 0,523</strong> → 0 rò rỉ ẩn.</li>
                <li><strong>5 ngành mới (48,2% Test):</strong> sai số ổn định (<strong>0,177 ≈ 0,179</strong>), không suy giảm.</li>
              </ul>
            </div>
          </div>
        </div>
        """,
        "Thay vì khoe 'Top 10% = 100%', slide này bóc tách trung thực: 18,1% tập Test vốn đã thuộc 2 nhóm luôn trễ nên Top 10% đúng hết là dễ đạt (LR/MLP/Luật đều đạt). Trong 79,4% nhóm bất định, cả LR/RF/Luật đều chỉ đạt AUC ≈ 0,65 và riêng Standard Class là ~0,50!",
        False, "Nếu chỉ đọc Top 20% trở lên (1.887 > 1.708 đơn luôn trễ) mới bắt đầu có sự phân biệt nhẹ giữa RF (97,2%), LR (95,5%) và MLP (94,9%).",
    ))

    # ── SLIDE 11: DEMO DASHBOARD #1 — KIẾN TRÚC & TAB 1 EDA ──
    slides.append((
        "demo", "PHẦN 3 · DEMO DASHBOARD (TAB 1)", "Tổng quan Dashboard Streamlit (4 tab) & Demo Tab 1: Phân tích EDA",
        f"""
        <div class="stack">
          <div>{fig_card("diag_dashboard_arch.png", "Kiến trúc Dashboard GR02: hoàn toàn chỉ đọc (không huấn luyện lại khi bấm)", "Tự xác thực dữ liệu sạch, mã băm SHA256 và mô hình đã khóa trước khi hiển thị.", max_h="230px")}</div>
          <div class="two-col" style="grid-template-columns:1fr 1fr">
            <div class="panel">
              <h3>Tab 1 — <code>📊 Phân tích EDA</code> (làm gì được?)</h3>
              <ul class="tight">
                <li><strong>3 bộ lọc động:</strong> thanh kéo khoảng tháng (<code>2015-01 → 2018-01</code>), lọc theo Thị trường, lọc theo Gói vận chuyển.</li>
                <li><strong>4 thẻ KPI nhảy tức thì:</strong> Tổng đơn, Đơn trễ, Đơn đúng hạn, Tỷ lệ trễ %.</li>
                <li><strong>Biểu đồ trực quan:</strong> xu hướng theo tháng, bảng &amp; cột <code>Shipping Mode × 12:00</code>, tỷ lệ trễ theo vùng.</li>
                <li><strong>Xuất báo cáo 1 click:</strong> tải ngay file <code>gr02_dataco_eda_monthly.csv</code> về mở bằng Excel.</li>
              </ul>
            </div>
            <div class="panel accent-left">
              <h3>Kịch bản demo live 30 giây tại Tab 1</h3>
              <div class="demo-step"><span>1</span> Kéo lọc riêng năm <strong>2017</strong> → thấy cuối năm vọt &gt;2.000 đơn/tháng.</div>
              <div class="demo-step"><span>2</span> Chọn <strong><code>Same Day</code></strong> → biểu đồ lập tức tách <strong>0% sáng / 100% chiều</strong>!</div>
              <div class="demo-step"><span>3</span> Lọc thêm <strong><code>Pacific Asia</code></strong> → xem KPI tự cập nhật ngay trên màn hình.</div>
              <div class="demo-step"><span>4</span> Bấm <strong>Tải bảng thống kê (CSV)</strong> chứng minh dùng được cho báo cáo.</div>
            </div>
          </div>
        </div>
        """,
        "Chuyển sang demo thực tế app Streamlit! Giới thiệu kiến trúc chỉ đọc an toàn, rồi thao tác nhanh Tab 1 theo đúng 4 bước để Hội đồng thấy dữ liệu sống động thay vì ảnh tĩnh.",
        False, "Chạy lệnh: streamlit run app/app.py (mở trình duyệt tại http://localhost:8501).",
    ))

    # ── SLIDE 12: DEMO DASHBOARD #2 — TAB 2 & TAB 3 (TOP-K TƯƠNG TÁC THẬT!) ──
    slides.append((
        "demo", "PHẦN 3 · DEMO DASHBOARD (TAB 2 & 3)", "Demo Tab 2 (Đánh giá) & Tab 3 (Xếp hạng Top-K xuất danh sách cho kho)",
        f"""
        <div class="two-col" style="grid-template-columns:0.86fr 1.14fr">
          <div class="stack">
            <div class="panel">
              <h3>Tab 2 — <code>📈 Đánh giá 4 mô hình</code></h3>
              <ul class="tight">
                <li>Hiển thị bảng tổng hợp cả 4 mô hình &amp; 4 biểu đồ đối chứng.</li>
                <li>Có mục mở rộng xem kiểm tra chéo (bỏ gói giao hàng).</li>
              </ul>
            </div>
            <div class="panel accent-left">
              <h3>Tab 3 — <code>🎯 Xếp hạng Top-K</code> (dùng cho vận hành!)</h3>
              <ul class="tight">
                <li><strong>2 nguồn đầu vào:</strong> chọn <em>Frozen Test</em> hoặc <strong>Tải file CSV đơn hàng mới</strong> (đủ 17 cột).</li>
                <li><strong>Tự kiểm tra khóa SHA256</strong> đảm bảo đúng mô hình Champion.</li>
                <li><strong>Thanh kéo <code>K</code>:</strong> ví dụ kho chỉ có sức xử lý 200 đơn/ngày → lọc đúng 200 đơn rủi ro nhất!</li>
                <li><strong>Xuất Excel/CSV:</strong> bấm tải <code>gr02_dataco_topk.csv</code> gửi thẳng bộ phận điều phối.</li>
              </ul>
            </div>
          </div>
          <div class="panel mock-app">
            <div class="mock-hdr">
              <span class="mock-dot r"></span><span class="mock-dot y"></span><span class="mock-dot g"></span>
              <strong>Mô phỏng dữ liệu THẬT từ Tab 3 (mẫu 11 đơn từ Frozen Test)</strong>
            </div>
            <div class="mock-ctrl">
              <label for="kFilter">Lọc hiển thị:</label>
              <button class="tab-btn active" onclick="renderTopkMock('all', this)">Tất cả mẫu (11)</button>
              <button class="tab-btn" onclick="renderTopkMock('alert', this)">Chỉ đơn cảnh báo (≥55%)</button>
              <button class="tab-btn" onclick="renderTopkMock('safe', this)">Đơn an toàn (&lt;55%)</button>
            </div>
            <div class="tbl-wrap"><table class="data-tbl compact">
              <thead><tr><th>Mã đơn</th><th>Ngày đặt</th><th>Gói giao</th><th>Giờ</th><th>Thị trường</th><th>Giá trị</th><th>Rủi ro RF</th><th>Thực tế</th></tr></thead>
              <tbody id="topkMockBody"></tbody>
            </table></div>
            <div class="mini-note">Bảng trên dùng <strong>mã đơn hàng và xác suất thật</strong> trích từ <code>test_predictions.csv</code>! Trong app Streamlit, người dùng còn có thể tải file CSV mới để chấm điểm hàng loạt.</div>
          </div>
        </div>
        """,
        "Cho giảng viên nhìn rõ ứng dụng thực tiễn của Tab 3: nhân viên kho sáng ra chỉ cần nạp file CSV đơn hàng mới trong ngày, kéo thanh trượt K theo năng lực đóng gói (vd 200 đơn), rồi bấm tải danh sách cảnh báo về xử lý trước!",
        False, "Nguồn dữ liệu mẫu: data/processed/test_predictions.csv ghép orders_model_ready.csv.",
    ))

    # ── SLIDE 13: DEMO DASHBOARD #3 — TAB 4 MÔ PHỎNG TƯƠNG TÁC THẬT TỪ .JOBLIB ──
    slides.append((
        "demo", "PHẦN 3 · DEMO DASHBOARD (TAB 4 — TƯƠNG TÁC)", "Demo Tab 4: Thử nghiệm 1 đơn hàng mới (xác suất THẬT từ mô hình!)",
        f"""
        <div class="mock-app big-mock">
          <div class="mock-hdr">
            <span class="mock-dot r"></span><span class="mock-dot y"></span><span class="mock-dot g"></span>
            <strong>🧪 Mô phỏng 1 đơn hàng mới (kết quả chạy THẬT từ 4 file models/*.joblib)</strong>
          </div>
          <div class="demo-intro">Bấm chọn <strong>5 kịch bản thực tế</strong> bên dưới — đặc biệt hãy bấm qua lại giữa <strong><code>Same Day · 09h sáng</code></strong> và <strong><code>Same Day · 14h chiều</code></strong>!</div>
          <div class="scenario-bar" id="scenBar"></div>
          <div class="scen-summary" id="scenSummary"></div>
          <div class="pred-grid" id="predGrid"></div>
          <div class="scen-insight" id="scenInsight"></div>
        </div>
        <div class="mini-note" style="margin-top:8px">
          <strong>Ghi chú minh bạch:</strong> trên giao diện Streamlit <code>app/app.py</code> có đủ 14 ô nhập liệu tự do (người bảo vệ có thể gõ bất kỳ đơn nào theo yêu cầu của Thầy/Cô!).
          Hiện <code>experiment_metadata.json</code> lưu ngưỡng mặc định <code>τ_F1</code> (0,10–0,30); bảng tương tác trên hiển thị kết luận theo <strong>ngưỡng khuyến nghị thực tế <code>τ_MCC</code></strong> (RF = <strong>0,55</strong>, LR = 0,50, MLP = 0,60, Dummy = 0,60).
        </div>
        """,
        "Slide 'ăn tiền' nhất buổi bảo vệ! Bấm nút 'Same Day · 09h sáng' → RF báo 12,3% (Dự kiến đúng hạn); bấm tiếp 'Same Day · 14h chiều' → RF vọt lên 88,2% (Cảnh báo giao trễ) trong khi LR chỉ đổi 45,6% → 47,8%! Sau đó mời Thầy/Cô ra đề để nhập trực tiếp trên Streamlit Tab 4!",
        False, "Mọi % trên slide được tính trực tiếp bằng model.predict_proba() từ models/*.joblib khi sinh file HTML.",
    ))

    # ── SLIDE 16: KẾT LUẬN, HẠN CHẾ & PHẠM VI ÁP DỤNG (ĐÃ SỬA THEO GÓP Ý THẦY) ──
    slides.append((
        "close", "KẾT LUẬN & HẠN CHẾ", "Tổng kết thực nghiệm, Hạn chế dữ liệu & Phạm vi áp dụng trung thực",
        f"""
        <div class="three-grid">
          <div class="act-card a1">
            <div class="act-num">01</div>
            <h4>Hạn chế dữ liệu mô phỏng</h4>
            <p>Các quy luật <strong>0% / 100%</strong> quá sạch và phân phối đều <code>{{2..6}}</code> cho thấy DataCo có dấu hiệu mô phỏng → nhóm <strong>không</strong> khuyến nghị doanh nghiệp thật sửa SLA chỉ dựa trên dữ liệu này; cần kiểm chứng lại trên dữ liệu vận hành thật.</p>
          </div>
          <div class="act-card a2">
            <div class="act-num">02</div>
            <h4>Phạm vi áp dụng rõ ràng</h4>
            <p>Tại thời điểm đặt hàng (<code>t₀</code>) <strong>chưa biết</strong> đơn nào sẽ bị hủy (<code>2,08%</code>) hay nghi gian lận (<code>2,26%</code>). Vì vậy kết quả <strong>chỉ áp dụng cho 95,66% đơn hợp lệ</strong> không thuộc hai nhóm này.</p>
          </div>
          <div class="act-card a3">
            <div class="act-num">03</div>
            <h4>Lựa chọn mô hình &amp; hướng mở</h4>
            <p><strong>LR + tương tác</strong> (AUC <code>0,7756</code>, dễ giải thích) ngang ngửa <strong>RF</strong> (<code>0,7735</code>) và ngang <strong>Luật đơn giản</strong> ở phân loại nhị phân. Cần thêm dữ liệu tồn kho, thời tiết &amp; hãng vận chuyển thật để mô hình vượt xa luật tay.</p>
          </div>
        </div>
        <div class="panel" style="margin-top:12px">
          <h3>Sản phẩm hoàn chỉnh Nhóm 02 bàn giao (đã cập nhật đầy đủ 7 góp ý của Giảng viên)</h3>
          <div class="deliver-grid">
            <div>✅ <strong>Dữ liệu sạch &amp; phạm vi rõ:</strong> <code>180.519 → 62.897</code> đơn (loại <code>4,34%</code> hủy/gian lận)</div>
            <div>✅ <strong>Đối chứng công bằng:</strong> thêm Luật đơn giản &amp; <code>LR + tương tác</code> + Bootstrap 95% CI</div>
            <div>✅ <strong>Diễn giải trung thực:</strong> bóc tách <code>18,1%</code> nhóm luôn trễ · đổi tên <em>mốc tham chiếu Train</em></div>
            <div>✅ <strong>Dashboard 4 tab tiếng Việt:</strong> <code>streamlit run app/app.py</code> (pytest 20/20 passed)</div>
          </div>
        </div>
        <div class="thanks-box" style="margin-top:12px">
          <strong>XIN CHÂN THÀNH CẢM ƠN THẦY &amp; QUÝ HỘI ĐỒNG ĐÃ GÓP Ý SÂU SẮC!</strong>
          <div>Nhóm 02 (GR02) đã tiếp thu toàn bộ 7 nhận xét để báo cáo trung thực, khoa học &amp; khách quan hơn.</div>
        </div>
        """,
        "Kết thúc khiêm tốn, khoa học và cực kỳ chắc chắn: cảm ơn 7 góp ý chuẩn xác của Thầy đã giúp nhóm (1) không thổi phồng Top 10%, (2) so sánh công bằng với Luật đơn giản và LR+tương tác, (3) gọi đúng tên mốc tham chiếu ước lượng từ Train, (4) nêu rõ hạn chế dữ liệu mô phỏng và phạm vi 95,66% đơn hợp lệ.",
        False, "Phụ lục số liệu gốc: reports/tables/lecturer_review_comparison.csv · lecturer_review_bootstrap.csv · test_certainty_breakdown.csv.",
    ))

    total = len(slides)
    rendered = "\n".join(
        slide_wrap(i + 1, total, s[0], s[1], s[2], s[3], s[4], s[5], s[6])
        for i, s in enumerate(slides)
    )

    page = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>GR02 — Xử lý Dữ liệu DataCo &amp; Demo Thực tế Dashboard</title>
<style>
  :root {{
    --navy: #0f2e5c;
    --blue: #1d4ed8;
    --sky: #0284c7;
    --teal: #059669;
    --amber: #d97706;
    --red: #dc2626;
    --slate: #475569;
    --muted: #64748b;
    --bg: #0b1628;
    --font: "Segoe UI", system-ui, -apple-system, Roboto, Arial, sans-serif;
    --mono: "Cascadia Code", "Consolas", ui-monospace, monospace;
  }}
  * {{ box-sizing: border-box; }}
  html, body {{ margin: 0; padding: 0; height: 100%; width: 100%; font-family: var(--font); background: var(--bg); color: #0f172a; overflow: hidden; }}
  .progress-bar {{ position: fixed; top: 0; left: 0; height: 4px; background: linear-gradient(90deg, #38bdf8, #10b981, #fbbf24); z-index: 60; transition: width .25s ease; }}
  .topbar {{
    position: fixed; top: 4px; left: 0; right: 0; height: 40px; padding: 0 16px;
    display: flex; align-items: center; justify-content: space-between;
    background: rgba(9,29,59,0.94); color: #e2e8f0; font-size: 12.2px;
    border-bottom: 1px solid rgba(255,255,255,.08); z-index: 50;
  }}
  .tb-left, .tb-right {{ display: flex; align-items: center; gap: 8px; }}
  .sec-pill {{ padding: 3px 9px; border-radius: 999px; font-size: 11px; font-weight: 700; opacity: .5; cursor: pointer; border: 1px solid transparent; transition: .2s; }}
  .sec-pill.active {{ opacity: 1; background: rgba(56,189,248,.22); border-color: #38bdf8; color: #fff; }}
  .sec-pill.p2.active {{ background: rgba(251,191,36,.2); border-color: #fbbf24; color: #fff; }}
  .sec-pill.p3.active {{ background: rgba(16,185,129,.22); border-color: #34d399; color: #fff; }}
  .tb-btn {{
    background: rgba(255,255,255,.1); border: 1px solid rgba(255,255,255,.16);
    color: #f1f5f9; border-radius: 6px; padding: 4px 10px; font-size: 11.4px;
    cursor: pointer; font-family: inherit;
  }}
  .tb-btn:hover {{ background: rgba(255,255,255,.22); }}
  #timerBtn {{ font-variant-numeric: tabular-nums; font-weight: 700; min-width: 68px; text-align: center; }}
  #timerBtn.warn {{ background: #b45309; }} #timerBtn.over {{ background: #b91c1c; }}

  .stage {{ position: fixed; top: 44px; bottom: 0; left: 0; right: 0; display: flex; align-items: center; justify-content: center; padding: 14px 20px; }}
  .slide {{
    display: none; flex-direction: column; width: min(1320px, 97vw); height: min(742px, calc(100vh - 72px));
    background: #fff; border-radius: 14px; overflow: hidden; box-shadow: 0 24px 64px rgba(0,0,0,.45);
    padding: 20px 28px 12px; animation: fadeIn .2s ease;
  }}
  .slide.active {{ display: flex; }}
  @keyframes fadeIn {{ from {{ opacity: .5; transform: translateY(4px); }} to {{ opacity: 1; transform: translateY(0); }} }}
  .slide.dark {{ background: radial-gradient(1100px 600px at 85% 15%, #1e40af 0%, #0f2e5c 46%, #07152a 100%); color: #fff; padding: 34px 44px 16px; }}

  .slide-hdr {{ display: flex; align-items: center; justify-content: space-between; margin-bottom: 6px; }}
  .badge {{ display: inline-block; padding: 3px 11px; border-radius: 999px; font-size: 11px; font-weight: 800; letter-spacing: .04em; background: #e0f2fe; color: #0369a1; border: 1px solid #bae6fd; }}
  .badge.eda {{ background: #fef3c7; color: #92400e; border-color: #fde68a; }}
  .badge.demo {{ background: #dcfce7; color: #166534; border-color: #86efac; }}
  .badge.close {{ background: #ede9fe; color: #5b21b6; border-color: #ddd6fe; }}
  .hdr-right {{ font-size: 11px; color: var(--muted); }}
  .slide-title {{ margin: 0 0 10px; font-size: clamp(20px, 2vw, 26px); font-weight: 800; color: var(--navy); line-height: 1.2; padding-bottom: 7px; border-bottom: 2px solid #e2e8f0; }}
  .slide-body {{ flex: 1; min-height: 0; overflow-y: auto; display: flex; flex-direction: column; }}
  .slide-ftr {{ display: flex; justify-content: space-between; font-size: 10.6px; color: var(--muted); padding-top: 7px; border-top: 1px solid #e2e8f0; margin-top: 8px; }}
  .slide.dark .slide-ftr {{ color: rgba(226,232,240,.65); border-top-color: rgba(255,255,255,.12); }}

  /* Cover */
  .cover {{ flex: 1; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; gap: 14px; }}
  .cover-uni {{ font-size: 12.5px; font-weight: 700; letter-spacing: .06em; color: #93c5fd; }}
  .cover-pill {{ padding: 5px 16px; border-radius: 999px; font-size: 11.6px; font-weight: 700; background: rgba(16,185,129,.2); border: 1px solid #34d399; color: #a7f3d0; }}
  .cover-title {{ margin: 4px 0; font-size: clamp(28px, 3.2vw, 44px); font-weight: 900; line-height: 1.18; color: #fff; }}
  .cover-sub {{ font-size: clamp(14.5px, 1.35vw, 18px); color: #cbd5e1; line-height: 1.5; max-width: 880px; }}
  .cover-kpis {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; width: min(980px, 100%); margin: 10px 0 4px; }}
  .ck {{ background: rgba(255,255,255,.09); border: 1px solid rgba(255,255,255,.18); border-radius: 12px; padding: 14px 10px; }}
  .ck-v {{ font-size: clamp(18px, 1.9vw, 25px); font-weight: 900; color: #38bdf8; }}
  .ck:nth-child(2) .ck-v {{ color: #fbbf24; }} .ck:nth-child(3) .ck-v {{ color: #34d399; }} .ck:nth-child(4) .ck-v {{ color: #c4b5fd; }}
  .ck-l {{ font-size: 11.6px; color: #e2e8f0; margin-top: 4px; }}
  .cover-meta {{ display: flex; flex-wrap: wrap; gap: 18px; justify-content: center; font-size: 13px; color: #e2e8f0; margin-top: 6px; }}
  .cover-hint {{ font-size: 11.6px; color: rgba(203,213,225,.75); margin-top: 8px; }}
  code {{ font-family: var(--mono); font-size: .91em; background: #e2e8f0; color: #0f172a; padding: 1px 5px; border-radius: 4px; }}
  .slide.dark code {{ background: rgba(255,255,255,.16); color: #fff; }}

  /* Cards & Layout */
  .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; align-items: start; }}
  .stack {{ display: flex; flex-direction: column; gap: 10px; min-width: 0; }}
  .panel {{ background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 11px; padding: 11px 14px; min-width: 0; }}
  .panel.accent-left {{ border-left: 4px solid var(--sky); background: #f8fbff; }}
  .panel h3 {{ margin: 0 0 7px; font-size: 13.5px; font-weight: 800; color: var(--navy); }}
  .mini-card {{ background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 9px; padding: 9px 12px; font-size: 12px; line-height: 1.44; color: #1e293b; }}
  .mini-note {{ margin-top: 7px; padding: 7px 10px; background: #fff; border-left: 3px solid var(--amber); border-radius: 4px; font-size: 11.4px; line-height: 1.4; color: #334155; }}
  .mini-note.ok-note {{ border-left-color: var(--teal); background: #f0fdf4; }}
  .mini-sub {{ font-size: 11.4px; color: var(--slate); margin: 3px 0 6px; }}
  ul.tight {{ margin: 0; padding-left: 18px; font-size: 12.4px; line-height: 1.5; color: #1e293b; }}
  ul.tight li {{ margin-bottom: 3px; }}

  /* Step cards S2 */
  .step-card {{ border-radius: 11px; padding: 12px 15px; border: 1px solid #e2e8f0; background: #f8fafc; }}
  .step-card.s1 {{ border-left: 5px solid var(--sky); background: #f0f9ff; }}
  .step-card.s2 {{ border-left: 5px solid var(--amber); background: #fffbeb; }}
  .step-card.s3 {{ border-left: 5px solid var(--teal); background: #ecfdf5; }}
  .st-tag {{ font-size: 10.6px; font-weight: 800; color: var(--muted); letter-spacing: .04em; margin-bottom: 2px; }}
  .step-card strong {{ font-size: 15px; color: var(--navy); display: block; margin-bottom: 3px; }}
  .step-card p {{ margin: 0; font-size: 12.2px; color: #334155; line-height: 1.42; }}

  .mem-list {{ display: flex; flex-direction: column; gap: 7px; }}
  .mem-row {{ display: flex; align-items: center; gap: 10px; background: #fff; border: 1px solid #e2e8f0; border-radius: 8px; padding: 7px 10px; }}
  .mem-av {{ width: 28px; height: 28px; border-radius: 50%; background: var(--navy); color: #fff; display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 12.5px; flex-shrink: 0; }}
  .mem-info {{ flex: 1; font-size: 12.2px; line-height: 1.28; }}
  .mem-id {{ color: var(--muted); font-size: 11px; margin-left: 4px; }}
  .mem-role {{ font-size: 11.2px; color: var(--slate); }}
  .mem-pct {{ font-size: 11.4px; font-weight: 800; color: var(--teal); background: #dcfce7; padding: 2px 8px; border-radius: 999px; }}

  /* Funnel */
  .funnel-stack {{ display: flex; flex-direction: column; gap: 8px; }}
  .fn-row {{ display: grid; grid-template-columns: 108px 1fr; align-items: center; gap: 12px; background: #fff; border: 1px solid #e2e8f0; border-radius: 9px; padding: 10px 12px; }}
  .fn-num {{ font-size: 23px; font-weight: 900; text-align: right; font-variant-numeric: tabular-nums; }}
  .fn-row strong {{ font-size: 14px; color: var(--navy); }}
  .fn-desc {{ font-size: 11.8px; color: var(--slate); }}

  /* 53-col bar */
  .seg-bar {{ display: flex; width: 100%; height: 42px; border-radius: 9px; overflow: hidden; margin-bottom: 8px; }}
  .seg-item {{ display: flex; align-items: center; justify-content: center; color: #fff; font-weight: 800; font-size: 11.2px; border-right: 1px solid rgba(255,255,255,.35); padding: 0 4px; text-align: center; line-height: 1.1; }}

  /* Four / Three / KPI grids */
  .four-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }}
  .three-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }}
  .mini-box {{ background: #f8fafc; border: 1px solid #cbd5e1; border-top: 3px solid var(--sky); border-radius: 9px; padding: 9px 11px; }}
  .mini-box strong {{ font-size: 12.6px; color: var(--navy); display: block; margin-bottom: 4px; }}
  .mini-box p {{ margin: 0; font-size: 11.4px; line-height: 1.4; color: #334155; }}
  .cmd-strip {{ display: flex; justify-content: space-between; gap: 10px; background: #0f2e5c; color: #e2e8f0; border-radius: 9px; padding: 8px 14px; font-size: 12px; }}
  .cmd-strip code {{ background: rgba(255,255,255,.15); color: #fff; }}

  .kpi-row4 {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; }}
  .kpi-mini {{ background: linear-gradient(135deg, #eff6ff, #f8fafc); border: 1px solid #bfdbfe; border-radius: 10px; padding: 10px 12px; text-align: center; }}
  .kpi-mini strong {{ display: block; font-size: 22px; color: var(--navy); }}
  .kpi-mini span {{ font-size: 11.4px; color: var(--slate); }}

  .mode-card {{ background: #fff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 10px 12px; }}
  .mc-top {{ display: flex; justify-content: space-between; align-items: baseline; font-size: 12.5px; color: var(--navy); }}
  .mc-top span {{ font-size: 10.6px; color: var(--muted); }}
  .mc-rate {{ font-size: 17px; font-weight: 900; margin: 3px 0; }}
  .mc-txt {{ font-size: 11.4px; color: #334155; line-height: 1.38; }}

  /* Figures & Tables */
  .fig-card {{ margin: 0; background: #fff; border: 1px solid #dbeafe; border-radius: 10px; padding: 7px 9px; text-align: center; }}
  .fig-card img {{ max-width: 100%; max-height: 295px; height: auto; width: auto; display: block; margin: 0 auto; border-radius: 6px; cursor: zoom-in; }}
  .fig-card figcaption {{ font-size: 11.4px; font-weight: 700; color: var(--navy); margin-top: 5px; }}
  .fig-note {{ font-size: 10.7px; color: var(--slate); margin-top: 2px; line-height: 1.32; }}

  .tbl-wrap {{ width: 100%; overflow-x: auto; }}
  table.data-tbl {{ width: 100%; border-collapse: collapse; font-size: 12px; font-variant-numeric: tabular-nums; }}
  table.data-tbl.compact {{ font-size: 11px; }}
  table.data-tbl th {{ background: var(--navy); color: #fff; padding: 6px 7px; font-weight: 700; text-align: center; border: 1px solid #1e3a8a; }}
  table.data-tbl td {{ padding: 6px 7px; border: 1px solid #e2e8f0; text-align: center; background: #fff; vertical-align: middle; line-height: 1.32; }}
  table.data-tbl td:first-child {{ text-align: left; }}
  table.data-tbl tr:nth-child(even) td {{ background: #f8fafc; }}
  table.data-tbl tr.hl-row td {{ background: #ecfdf5 !important; border-color: #86efac; font-weight: 600; }}
  .pill-ok {{ background: #dcfce7; color: #166534; font-weight: 800; padding: 2px 8px; border-radius: 999px; font-size: 10.4px; display: inline-block; }}
  .pill-info {{ background: #dbeafe; color: #1e40af; font-weight: 800; padding: 2px 8px; border-radius: 999px; font-size: 10.4px; display: inline-block; }}
  .pill-warn {{ background: #fef3c7; color: #92400e; font-weight: 800; padding: 2px 8px; border-radius: 999px; font-size: 10.4px; display: inline-block; }}
  .pill-bad {{ background: #fee2e2; color: #991b1b; font-weight: 800; padding: 2px 8px; border-radius: 999px; font-size: 10.4px; display: inline-block; }}
  .pill-muted {{ background: #f1f5f9; color: #475569; font-weight: 800; padding: 2px 8px; border-radius: 999px; font-size: 10.4px; display: inline-block; }}

  /* Interactive tabs & bars */
  .tab-bar {{ display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 6px; }}
  .tab-btn {{ padding: 4px 11px; border-radius: 999px; font-size: 11.4px; font-weight: 700; border: 1px solid #cbd5e1; background: #fff; color: var(--slate); cursor: pointer; font-family: inherit; transition: .15s; }}
  .tab-btn:hover {{ border-color: var(--blue); color: var(--blue); }}
  .tab-btn.active {{ background: var(--navy); border-color: var(--navy); color: #fff; }}
  .cat-bars {{ display: flex; flex-direction: column; gap: 8px; margin: 7px 0; }}
  .cb-row {{ display: grid; grid-template-columns: 118px 1fr 98px; align-items: center; gap: 8px; font-size: 11.4px; }}
  .cb-name {{ font-weight: 700; color: var(--navy); }}
  .cb-track {{ background: #e2e8f0; border-radius: 999px; height: 20px; position: relative; overflow: hidden; }}
  .cb-fill {{ height: 100%; background: linear-gradient(90deg, #0284c7, #1d4ed8); border-radius: 999px; transition: width .3s ease; }}
  .cb-ref {{ position: absolute; top: 0; bottom: 0; left: 57.31%; width: 2px; background: #dc2626; }}
  .cb-val {{ text-align: right; font-variant-numeric: tabular-nums; font-size: 11px; }}

  /* Threshold comparison strip (Slide 11) */
  .cmp-pair {{ display: grid; grid-template-columns: 1fr 42px 1.08fr; align-items: center; gap: 10px; margin-top: 4px; }}
  .cmp-bad {{ background: #fef2f2; border: 1px solid #fecaca; border-radius: 9px; padding: 9px 12px; font-size: 11.8px; line-height: 1.44; color: #7f1d1d; text-align: center; }}
  .cmp-good {{ background: #ecfdf5; border: 1.5px solid #34d399; border-radius: 9px; padding: 9px 12px; font-size: 11.8px; line-height: 1.44; color: #064e3b; text-align: center; }}
  .cmp-arrow {{ font-size: 26px; font-weight: 900; color: var(--navy); text-align: center; }}

  /* Demo steps & Mock Streamlit App */
  .demo-step {{ display: flex; align-items: center; gap: 9px; margin-bottom: 7px; font-size: 12.2px; line-height: 1.38; }}
  .demo-step span {{ width: 22px; height: 22px; border-radius: 50%; background: var(--teal); color: #fff; font-weight: 800; font-size: 11.5px; display: flex; align-items: center; justify-content: center; flex-shrink: 0; }}
  .mock-app {{ background: #fff; border: 1.5px solid #cbd5e1; border-radius: 12px; padding: 10px 13px; box-shadow: 0 6px 20px rgba(15,46,92,.08); }}
  .mock-app.big-mock {{ padding: 14px 18px; }}
  .mock-hdr {{ display: flex; align-items: center; gap: 6px; padding-bottom: 8px; margin-bottom: 8px; border-bottom: 1px solid #e2e8f0; font-size: 12.6px; color: var(--navy); }}
  .mock-dot {{ width: 10px; height: 10px; border-radius: 50%; display: inline-block; }}
  .mock-dot.r {{ background: #ef4444; }} .mock-dot.y {{ background: #f59e0b; }} .mock-dot.g {{ background: #22c55e; }}
  .mock-ctrl {{ display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-bottom: 7px; font-size: 11.6px; font-weight: 700; color: var(--slate); }}

  /* Slide 13 Live Simulator */
  .demo-intro {{ font-size: 13px; color: #334155; margin-bottom: 9px; }}
  .scenario-bar {{ display: flex; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }}
  .scen-btn {{
    padding: 8px 14px; border-radius: 9px; border: 1.5px solid #cbd5e1; background: #f8fafc;
    color: var(--navy); font-weight: 800; font-size: 12.4px; cursor: pointer; font-family: inherit; transition: .15s;
  }}
  .scen-btn:hover {{ border-color: var(--blue); background: #eff6ff; }}
  .scen-btn.active {{ background: var(--navy); border-color: var(--navy); color: #fff; box-shadow: 0 4px 12px rgba(15,46,92,.25); }}
  .scen-summary {{ background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 8px; padding: 8px 12px; font-size: 12.2px; color: #1e3a8a; margin-bottom: 12px; font-weight: 600; }}
  .pred-grid {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 11px; margin-bottom: 12px; }}
  .pred-card {{ border: 1.5px solid #e2e8f0; border-radius: 11px; padding: 12px 13px; background: #fff; text-align: center; transition: .2s; }}
  .pred-card.rf-main {{ border-color: var(--navy); box-shadow: 0 6px 18px rgba(15,46,92,.12); background: #f8fbff; }}
  .pred-name {{ font-size: 12px; font-weight: 800; color: var(--navy); min-height: 32px; display: flex; align-items: center; justify-content: center; }}
  .pred-prob {{ font-size: 32px; font-weight: 900; margin: 4px 0 6px; font-variant-numeric: tabular-nums; }}
  .pred-prob.bad {{ color: #dc2626; }} .pred-prob.ok {{ color: #059669; }}
  .pred-bar {{ height: 10px; background: #e2e8f0; border-radius: 999px; overflow: hidden; margin-bottom: 8px; }}
  .pred-fill {{ height: 100%; border-radius: 999px; transition: width .35s ease; }}
  .pred-badge {{ display: inline-block; padding: 4px 10px; border-radius: 999px; font-size: 11.4px; font-weight: 800; }}
  .pred-badge.bad {{ background: #fee2e2; color: #991b1b; }} .pred-badge.ok {{ background: #dcfce7; color: #166534; }}
  .pred-tau {{ font-size: 10.6px; color: var(--muted); margin-top: 5px; }}
  .scen-insight {{ background: #f0fdf4; border-left: 4px solid var(--teal); border-radius: 6px; padding: 10px 14px; font-size: 13px; font-weight: 700; color: #064e3b; line-height: 1.4; }}

  /* Slide 14 Action cards */
  .act-card {{ border-radius: 12px; padding: 16px 17px; border: 1px solid #e2e8f0; background: #f8fafc; }}
  .act-card.a1 {{ border-top: 5px solid #dc2626; background: #fef2f2; }}
  .act-card.a2 {{ border-top: 5px solid #059669; background: #ecfdf5; }}
  .act-card.a3 {{ border-top: 5px solid #1d4ed8; background: #eff6ff; }}
  .act-num {{ font-size: 26px; font-weight: 900; opacity: .28; color: var(--navy); line-height: 1; margin-bottom: 6px; }}
  .act-card h4 {{ margin: 0 0 6px; font-size: 16px; color: var(--navy); }}
  .act-card p {{ margin: 0; font-size: 13px; line-height: 1.48; color: #1e293b; }}
  .deliver-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 9px 18px; font-size: 13px; color: #1e293b; }}
  .thanks-box {{ background: linear-gradient(135deg, #0f2e5c, #1d4ed8); color: #fff; border-radius: 12px; padding: 16px 20px; text-align: center; }}
  .thanks-box strong {{ display: block; font-size: 16px; margin-bottom: 4px; }}
  .thanks-box div {{ font-size: 13px; color: #dbeafe; }}

  /* Notes / Modals / Arrows */
  .notes-drawer {{ position: fixed; bottom: 0; left: 0; right: 0; max-height: 155px; overflow-y: auto; background: rgba(15,23,42,.96); color: #f1f5f9; padding: 12px 24px; border-top: 2px solid #38bdf8; font-size: 13px; line-height: 1.5; z-index: 70; transform: translateY(100%); transition: transform .2s; }}
  .notes-drawer.open {{ transform: translateY(0); }}
  .nd-lbl {{ font-size: 10.5px; font-weight: 800; color: #38bdf8; margin-bottom: 4px; }}
  .modal {{ position: fixed; inset: 0; background: rgba(2,6,23,.9); z-index: 90; display: none; align-items: center; justify-content: center; padding: 24px; flex-direction: column; gap: 12px; }}
  .modal.open {{ display: flex; }}
  .modal img {{ max-width: 94vw; max-height: 82vh; background: #fff; border-radius: 8px; padding: 6px; }}
  .m-cap {{ color: #e2e8f0; font-size: 13px; text-align: center; }}
  .ov-grid {{ display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 12px; width: min(1240px, 95vw); max-height: 82vh; overflow-y: auto; }}
  .ov-item {{ background: #1e293b; color: #f8fafc; border: 1px solid #334155; border-radius: 9px; padding: 10px 12px; cursor: pointer; text-align: left; font-family: inherit; }}
  .ov-item:hover, .ov-item.cur {{ border-color: #38bdf8; background: #0f2e5c; }}
  .ov-num {{ font-size: 10.5px; font-weight: 800; color: #38bdf8; }}
  .ov-title {{ font-size: 12.2px; font-weight: 700; margin-top: 3px; line-height: 1.3; }}
  .nav-arrow {{ position: fixed; top: 50%; transform: translateY(-50%); z-index: 40; width: 34px; height: 54px; border-radius: 8px; border: 1px solid rgba(255,255,255,.15); background: rgba(15,23,42,.55); color: #fff; font-size: 20px; cursor: pointer; display: flex; align-items: center; justify-content: center; }}
  #prevBtn {{ left: 6px; }} #nextBtn {{ right: 6px; }}

  @media print {{
    html, body {{ overflow: visible; background: #fff; height: auto; }}
    .topbar, .progress-bar, .nav-arrow, .notes-drawer, .modal {{ display: none !important; }}
    .stage {{ position: static; padding: 0; display: block; }}
    .slide {{ display: flex !important; width: 297mm; height: 167mm; page-break-after: always; box-shadow: none; border-radius: 0; }}
  }}
</style>
</head>
<body>
<div class="progress-bar" id="progBar"></div>
<div class="topbar">
  <div class="tb-left">
    <strong>GR02 · Thực tế &amp; Dashboard</strong>
    <span class="sec-pill" id="pill1" onclick="goTo(3)">1. Xử lý dữ liệu</span>
    <span class="sec-pill p2" id="pill2" onclick="goTo(7)">2. Mô tả dữ liệu</span>
    <span class="sec-pill p3" id="pill3" onclick="goTo(10)">3. Đánh giá &amp; Demo</span>
  </div>
  <div class="tb-right">
    <button class="tb-btn" id="timerBtn" onclick="toggleTimer()" title="Click bắt đầu/tạm dừng; Double-click reset 10:00">10:00</button>
    <button class="tb-btn" onclick="toggleNotes()">Lời thoại (N)</button>
    <button class="tb-btn" onclick="toggleOverview()">Lưới (G)</button>
    <button class="tb-btn" onclick="toggleFull()">Toàn màn hình (F)</button>
    <button class="tb-btn" onclick="window.print()">In PDF</button>
    <span id="counter">1 / {total}</span>
  </div>
</div>

<button class="nav-arrow" id="prevBtn" onclick="step(-1)">‹</button>
<button class="nav-arrow" id="nextBtn" onclick="step(1)">›</button>

<div class="stage">
{rendered}
</div>

<div class="notes-drawer" id="notesDrawer">
  <div class="nd-lbl">GHI CHÚ THUYẾT TRÌNH (BẤM N ĐỂ ĐÓNG)</div>
  <div id="notesText"></div>
</div>
<div class="modal" id="lightbox" onclick="this.classList.remove('open')">
  <img id="lbImg" src="" alt=""><div class="m-cap" id="lbCap"></div>
</div>
<div class="modal" id="overview" onclick="if(event.target===this) toggleOverview()">
  <div class="ov-grid" id="ovGrid"></div>
</div>

<script>
const EDA_CAT = {eda_cat_json};
const DEMO_SCENS = {demo_json};
const TOPK_SAMPLE = {topk_sample_json};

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
  document.getElementById('pill1').classList.toggle('active', part === 'prep');
  document.getElementById('pill2').classList.toggle('active', part === 'eda');
  document.getElementById('pill3').classList.toggle('active', part === 'demo');
  history.replaceState(null, '', `#${{cur + 1}}`);
}}
function step(d) {{ show(cur + d); }}
function goTo(n) {{ show(n - 1); }}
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
  if (ov.classList.toggle('open')) {{
    document.getElementById('ovGrid').innerHTML = slides.map((s, idx) => {{
      const t = s.querySelector('.slide-title, .cover-title')?.textContent.trim().slice(0, 68) || 'Slide';
      const b = s.querySelector('.badge')?.textContent || 'BÌA';
      return `<button class="ov-item ${{idx===cur?'cur':''}}" onclick="show(${{idx}});toggleOverview();"><div class="ov-num">${{idx+1}}. ${{b}}</div><div class="ov-title">${{t}}</div></button>`;
    }}).join('');
  }}
}}

// Timer
let secsLeft = 600, tHandle = null;
function fmtTime(s) {{ const a = Math.abs(s); return `${{s<0?'-':''}}${{String(Math.floor(a/60)).padStart(2,'0')}}:${{String(a%60).padStart(2,'0')}}`; }}
function renderTimer() {{
  const btn = document.getElementById('timerBtn');
  btn.textContent = fmtTime(secsLeft);
  btn.classList.toggle('warn', secsLeft <= 120 && secsLeft > 0);
  btn.classList.toggle('over', secsLeft <= 0);
}}
function toggleTimer() {{ if (tHandle) {{ clearInterval(tHandle); tHandle = null; return; }} tHandle = setInterval(() => {{ secsLeft--; renderTimer(); }}, 1000); }}
document.getElementById('timerBtn').addEventListener('dblclick', () => {{ clearInterval(tHandle); tHandle = null; secsLeft = 600; renderTimer(); }});

// Slide 7 Interactive EDA
function renderEdaCat(key, btn) {{
  document.querySelectorAll('#edaTabs .tab-btn').forEach(b => b.classList.remove('active'));
  if (btn) btn.classList.add('active');
  const d = EDA_CAT[key];
  document.getElementById('edaCatSubtitle').innerHTML = `<strong>${{d.label}}</strong> — vạch đỏ = TB toàn bộ <strong>57,3%</strong>`;
  document.getElementById('edaCatBars').innerHTML = d.items.map(it => `
    <div class="cb-row">
      <div class="cb-name">${{it.name}}</div>
      <div class="cb-track"><div class="cb-fill" style="width:${{it.rate}}%"></div><div class="cb-ref"></div></div>
      <div class="cb-val"><strong>${{it.rate.toFixed(1).replace('.',',')}}%</strong> (${{it.orders.toLocaleString('vi-VN')}})</div>
    </div>`).join('');
}}

// Slide 12 Interactive Top-K Mock (real test_predictions.csv rows)
function renderTopkMock(filter, btn) {{
  if (btn) {{ btn.parentElement.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active')); btn.classList.add('active'); }}
  const rows = TOPK_SAMPLE.filter(r => filter === 'all' || (filter === 'alert' ? r.alert : !r.alert));
  document.getElementById('topkMockBody').innerHTML = rows.map(r => `
    <tr class="${{r.alert?'':' '}}">
      <td><code>#${{r.order_id}}</code></td>
      <td>${{r.date}}</td>
      <td>${{r.mode}}</td>
      <td>${{r.hour}}</td>
      <td>${{r.market}}</td>
      <td>${{r.value}}</td>
      <td><strong style="color:${{r.alert?'#dc2626':'#059669'}}">${{r.prob.toFixed(1).replace('.',',')}}%</strong></td>
      <td><span class="${{r.actual==='Trễ thật'?'pill-bad':'pill-ok'}}">${{r.actual}}</span></td>
    </tr>`).join('');
}}

// Slide 13 Real .joblib 5-scenario Simulator
function renderScenario(id) {{
  const s = DEMO_SCENS.find(x => x.id === id) || DEMO_SCENS[0];
  document.querySelectorAll('.scen-btn').forEach(b => b.classList.toggle('active', b.dataset.id === s.id));
  document.getElementById('scenSummary').textContent = 'Đơn giả định: ' + s.summary;
  document.getElementById('predGrid').innerHTML = s.preds.map(p => {{
    const cls = p.alert ? 'bad' : 'ok';
    const col = p.alert ? '#dc2626' : '#059669';
    return `<div class="pred-card ${{p.key==='rf'?'rf-main':''}}">
      <div class="pred-name">${{p.name}}</div>
      <div class="pred-prob ${{cls}}">${{p.prob.toFixed(1).replace('.',',')}}%</div>
      <div class="pred-bar"><div class="pred-fill" style="width:${{p.prob}}%;background:${{col}}"></div></div>
      <span class="pred-badge ${{cls}}">${{p.alert ? '⚠ Cảnh báo giao trễ' : '✓ Dự kiến đúng hạn'}}</span>
      <div class="pred-tau">Ngưỡng vận hành: ${{p.tau}}</div>
    </div>`;
  }}).join('');
  document.getElementById('scenInsight').innerHTML = '💡 <strong>Nhận xét thực tế:</strong> ' + s.note;
}}

document.getElementById('scenBar').innerHTML = DEMO_SCENS.map(s =>
  `<button class="scen-btn" data-id="${{s.id}}" onclick="renderScenario('${{s.id}}')">${{s.label}}</button>`
).join('');

document.addEventListener('keydown', e => {{
  if (['ArrowRight',' ','PageDown'].includes(e.key)) {{ e.preventDefault(); step(1); }}
  else if (['ArrowLeft','PageUp'].includes(e.key)) {{ e.preventDefault(); step(-1); }}
  else if (e.key === 'Home') show(0);
  else if (e.key === 'End') show(total - 1);
  else if (e.key.toLowerCase() === 'n') toggleNotes();
  else if (e.key.toLowerCase() === 'g') toggleOverview();
  else if (e.key.toLowerCase() === 'f') toggleFull();
  else if (e.key === 'Escape') {{ document.getElementById('lightbox').classList.remove('open'); document.getElementById('overview').classList.remove('open'); }}
}});

renderEdaCat('market');
renderTopkMock('all');
renderScenario('sameday_am');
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
