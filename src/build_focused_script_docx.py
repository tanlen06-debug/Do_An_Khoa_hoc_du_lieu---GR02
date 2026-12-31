"""Sinh file Word thiết kế tối ưu để IN RA CẦM TAY đọc lúc bảo vệ đồ án GR02,
tương ứng chính xác từng slide với bộ slide mới:
    reports/slides_DataCo_PhanTich_Va_DanhGia_GR02.html (18 slide · 10 phút 00 giây)

Chạy:
    .venv\\Scripts\\python.exe src\\build_focused_script_docx.py
"""
from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT_DOCX = ROOT / "reports" / "Kich_Ban_18_Slide_Cam_Tay_GR02_DataCo.docx"

FONT_BODY = "Times New Roman"
NAVY = RGBColor(0x0F, 0x2E, 0x5C)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
TEAL = RGBColor(0x04, 0x78, 0x57)
AMBER = RGBColor(0x92, 0x40, 0x0E)
DARK = RGBColor(0x11, 0x18, 0x27)
MUTED = RGBColor(0x47, 0x55, 0x69)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def set_shading(cell, hex_color: str) -> None:
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_margins(cell, top=55, bottom=55, left=105, right=95) -> None:
    tcMar = OxmlElement("w:tcMar")
    for k, v in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{k}")
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    cell._tc.get_or_add_tcPr().append(tcMar)


def set_borders(table, color="CBD5E1", sz="4") -> None:
    table._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    ))


def set_tbl_col_widths(table, widths_cm: list[float]) -> None:
    table.autofit = False
    tblPr = table._tbl.tblPr
    tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    total_dxa = int(sum(widths_cm) * 566.929)
    tblW = tblPr.find(qn("w:tblW"))
    if tblW is not None:
        tblPr.remove(tblW)
    tblPr.append(parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_dxa}" w:type="dxa"/>'))
    tblGrid = table._tbl.find(qn("w:tblGrid"))
    if tblGrid is not None:
        table._tbl.remove(tblGrid)
    grid = OxmlElement("w:tblGrid")
    for w in widths_cm:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(w * 566.929)))
        grid.append(gc)
    table._tbl.insert(1, grid)
    for row in table.rows:
        for j, w in enumerate(widths_cm):
            tcPr = row.cells[j]._tc.get_or_add_tcPr()
            tcW = tcPr.find(qn("w:tcW"))
            if tcW is not None:
                tcPr.remove(tcW)
            tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(w * 566.929)}" w:type="dxa"/>'))


def set_run(run, size=11.0, bold=False, italic=False, color=DARK, name=FONT_BODY) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:cs"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color


def add_rich_runs(p, text: str, size=11.0, color=DARK) -> None:
    """Hỗ trợ **in đậm** và *in nghiêng* để mắt bám nhanh khi cầm tay đọc."""
    import re
    for tok in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            set_run(p.add_run(tok[2:-2]), size=size, bold=True, color=NAVY)
        elif tok.startswith("*") and tok.endswith("*"):
            set_run(p.add_run(tok[1:-1]), size=size, italic=True, color=BLUE)
        else:
            set_run(p.add_run(tok), size=size, color=color)


def add_field(p, field: str, size=9.0, color=MUTED) -> None:
    r1 = p.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin"); r1._r.append(f1)
    r2 = p.add_run()
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {field} "; r2._r.append(it)
    r3 = p.add_run()
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate"); r3._r.append(f2)
    r4 = p.add_run("1"); set_run(r4, size=size, color=color)
    r5 = p.add_run()
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end"); r5._r.append(f3)


def add_compact_table(doc: Document, headers: list[str], rows: list[list[str]],
                      widths: list[float], font_size=9.2, header_bg="0F2E5C",
                      left_cols: set[int] | None = None, center_cols: set[int] | None = None) -> None:
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders(t, color="CBD5E1", sz="4")
    hdr = t.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    for j, h in enumerate(headers):
        c = hdr.cells[j]
        set_shading(c, header_bg)
        set_margins(c, top=42, bottom=42, left=60, right=60)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
        set_run(p.add_run(h), size=font_size, bold=True, color=WHITE)
    for i, r in enumerate(rows):
        tr = t.rows[i + 1]
        tr._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, v in enumerate(r):
            c = tr.cells[j]
            set_shading(c, bg)
            set_margins(c, top=36, bottom=36, left=60, right=60)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.15
            if center_cols and j in center_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif left_cols and j in left_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            add_rich_runs(p, v, size=font_size, color=DARK)
    set_tbl_col_widths(t, widths)
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(3)


def add_slide_card(doc: Document, s: dict) -> None:
    """Thẻ kịch bản cầm tay: 3 hàng gọn (Header màu theo phần | Thao tác | Lời văn đọc trực tiếp)."""
    accent = "0F2E5C" if s["part"] == "INTRO" else ("0369A1" if s["part"] == "A" else ("047857" if s["part"] == "B" else "92400E"))
    cue_bg = "F0F9FF" if s["part"] in {"INTRO", "A"} else ("ECFDF5" if s["part"] == "B" else "FFFBEB")

    t = doc.add_table(rows=3, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders(t, color=accent, sz="6")

    # Row 0: Header banner
    r0 = t.rows[0]
    r0._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    c00, c01 = r0.cells[0], r0.cells[1]
    set_shading(c00, accent); set_shading(c01, accent)
    set_margins(c00, top=55, bottom=55, left=95, right=85)
    set_margins(c01, top=55, bottom=55, left=60, right=95)
    c00.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c01.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p00 = c00.paragraphs[0]; p00.paragraph_format.space_after = Pt(0); p00.paragraph_format.keep_with_next = True
    set_run(p00.add_run(f"SLIDE {s['num']} · {s['title']}"), size=11.0, bold=True, color=WHITE)
    p01 = c01.paragraphs[0]; p01.alignment = WD_ALIGN_PARAGRAPH.RIGHT; p01.paragraph_format.space_after = Pt(0); p01.paragraph_format.keep_with_next = True
    set_run(p01.add_run(f"{s['time']}  |  {s['speaker']}"), size=9.6, bold=True, color=RGBColor(0xE0, 0xF2, 0xFE))

    # Row 1: Action / Interaction cue (merged)
    r1 = t.rows[1]
    r1._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    c1 = r1.cells[0].merge(r1.cells[1])
    set_shading(c1, cue_bg)
    set_margins(c1, top=42, bottom=42, left=95, right=95)
    p1 = c1.paragraphs[0]; p1.paragraph_format.space_after = Pt(0); p1.paragraph_format.line_spacing = 1.15; p1.paragraph_format.keep_with_next = True
    set_run(p1.add_run("Thao tác trên slide: "), size=9.8, bold=True, color=NAVY)
    add_rich_runs(p1, s["action"], size=9.8, color=MUTED)

    # Row 2: Full verbatim spoken text (merged)
    r2 = t.rows[2]
    r2._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    c2 = r2.cells[0].merge(r2.cells[1])
    set_shading(c2, "FFFFFF")
    set_margins(c2, top=75, bottom=75, left=110, right=105)

    for i, para_txt in enumerate(s["paragraphs"]):
        p = c2.paragraphs[0] if i == 0 else c2.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.24
        p.paragraph_format.space_after = Pt(4.0 if i < len(s["paragraphs"]) - 1 else 0)
        add_rich_runs(p, para_txt, size=10.6, color=DARK)

    set_tbl_col_widths(t, [12.3, 5.1])

    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(7.5)


def get_slides() -> list[dict]:
    return [
        {
            "num": 1, "part": "INTRO", "title": "Trang bìa",
            "time": "0:00–0:25 (25s)", "speaker": "Dư Tấn Lên",
            "action": "Mở toàn màn hình (**phím F**), click đồng hồ **10:00** góc phải, đứng nhìn Hội đồng và chỉ nhẹ vào 4 ô KPI ở giữa slide.",
            "paragraphs": [
                "Em xin kính chào Thầy Trần Thế Vinh và Quý Thầy/Cô trong Hội đồng. Hôm nay, Nhóm 02 xin báo cáo đồ án thực tế Khoa học Dữ liệu và AI với đề tài: **Phân tích bộ dữ liệu thực tế DataCo và đánh giá mô hình dự đoán nguy cơ giao hàng trễ trong thương mại điện tử**.",
                "Trong đợt nâng cấp toàn diện từ bộ Olist cũ sang **DataCo Smart Supply Chain**, nhóm tập trung vào hai trụ cột quan trọng nhất của một đồ án thực tế: thứ nhất là kiểm toán và làm sạch triệt để **62.897 đơn hàng hợp lệ**; thứ hai là đánh giá độc lập **4 mô hình** trên tập Frozen Test với độ chính xác xếp hạng **ROC-AUC đạt 0,7735** — chỉ cách giới hạn lý thuyết Bayes đúng **0,0012** — **Average Precision đạt 0,8561**, và hệ số cân bằng **MCC đạt 0,5047** tại ngưỡng vận hành khuyến nghị **τ_MCC = 0,55**.",
                "Xin mời Thầy/Cô cùng nhóm đi vào cấu trúc trình bày ngay sau đây."
            ],
        },
        {
            "num": 2, "part": "INTRO", "title": "Lộ trình 2 phần & Thành viên Nhóm 02",
            "time": "0:25–0:50 (25s)", "speaker": "Dư Tấn Lên",
            "action": "Chỉ lần lượt khung xanh dương (**Phần A**), khung xanh lá (**Phần B**), rồi quét sang danh sách **5 thành viên** bên phải.",
            "paragraphs": [
                "Bài báo cáo hôm nay kéo dài đúng 10 phút và được chia thành hai phần tách bạch: **Phần A (Slide 3 đến Slide 9)** đi sâu phân tích bộ dữ liệu thực tế DataCo — từ kiểm kê 3 tệp CSV, phễu làm sạch, kiểm toán 53 cột, phát hiện quy luật SLA ẩn cho tới kiểm tra dịch chuyển phân phối theo thời gian. **Phần B (Slide 10 đến Slide 17)** đánh giá mô hình theo đúng chuẩn thực nghiệm Khoa học Dữ liệu — tinh chỉnh trên Validation, bẫy ngưỡng F1 so với MCC, hiệu chuẩn xác suất, Ablation chống rò rỉ và giá trị vận hành Top-K.",
                "Nhóm 02 gồm 5 thành viên: em là **Dư Tấn Lên** (Nhóm trưởng), bạn **Lê Thị Ngọc Lan**, bạn **Huỳnh Thị Lam Linh**, bạn **Võ Trúc Chi**, và bạn **Nguyễn Lương Vĩnh Chi**. Cả 5 thành viên đều hoàn thành **100%** phần việc được giao và toàn bộ mã nguồn đều được kiểm thử tự động **pytest 20/20 passed**.",
                "Sau đây, em xin mời bạn **Lam Linh** mở đầu Phần A với bức tranh tổng thể về bộ dữ liệu DataCo."
            ],
        },
        {
            "num": 3, "part": "A", "title": "Tổng quan 3 tệp CSV DataCo & Lý do thay thế Olist",
            "time": "0:50–1:25 (35s)", "speaker": "Huỳnh Thị Lam Linh",
            "action": "Chỉ vào dòng xanh lá **DataCoSupplyChainDataset.csv** bên trái, sau đó chỉ sang khung phải **Hình 1** (click phóng to nếu cần).",
            "paragraphs": [
                "Cảm ơn anh Lên. Thưa Thầy/Cô, câu hỏi đầu tiên khi tiếp cận bộ dữ liệu DataCo gốc từ Kaggle và Mendeley là: có tổng bao nhiêu dữ liệu và bao nhiêu bảng CSV cần xử lý? Kết quả kiểm tra thư mục gốc cho thấy bộ DataCo gồm **đúng 3 tệp CSV**:",
                "(1) **DataCoSupplyChainDataset.csv** (**91,47 MB**): gồm **180.519 dòng chi tiết sản phẩm × 53 cột**, đọc bằng mã hóa **latin1**. Đây là **bảng cốt lõi duy nhất** bắt buộc tiền xử lý để huấn luyện và đánh giá mô hình. (2) **DescriptionDataCoSupplyChain.csv** (**3,4 KB**, 53 dòng): là từ điển mô tả cột, dùng để kiểm toán nguồn gốc và rò rỉ dữ liệu. (3) **tokenized_access_logs.csv** (**91,02 MB**, **469.977 dòng × 8 cột**): là nhật ký truy cập web ẩn danh theo IP và URL. Nhóm **không ghép** tệp này vì nó không có khóa **Order Id** hay **Customer Id** để nối trực tiếp 1-1 với đơn hàng giao trễ.",
                "Ở **Hình 1 bên phải**, Thầy/Cô thấy rõ lý do định lượng vì sao nhóm thay thế Olist cũ. Trên Olist, tỷ lệ trễ chỉ **4,28%** nên Random Forest chỉ hơn Dummy đúng **ΔAP = +0,0040**, còn MLP thậm chí thua baseline (**−0,0033**). Chuyển sang DataCo với tỷ lệ trễ cân bằng **57,31%**, sau khi trừ thẳng AP của Dummy để khử ảnh hưởng tỷ lệ lớp nền, mức vượt trội **ΔAP** của Random Forest nhảy lên **+0,2807** — tức là tín hiệu học thật mạnh hơn khoảng **70 lần**."
            ],
        },
        {
            "num": 4, "part": "A", "title": "Phễu làm sạch & Phát hiện 2.855 đơn gắn nhầm nhãn",
            "time": "1:25–2:00 (35s)", "speaker": "Huỳnh Thị Lam Linh",
            "action": "Chỉ lần lượt 4 bước bảng phễu ETL, rồi bảng **Delivery Status** và **Hình 2** bên phải.",
            "paragraphs": [
                "Trong DataCoSupplyChainDataset.csv, dữ liệu gốc lưu ở cấp **dòng sản phẩm** — nghĩa là một đơn hàng mua 3 món sẽ chiếm 3 dòng lặp lại. Nếu đưa thẳng vào chia Train/Test, cùng một đơn hàng có thể rơi vào cả hai tập gây rò rỉ nghiêm trọng.",
                "Vì vậy, nhóm kiểm toán tính nhất quán trên **12 trường cấp đơn** trước và thu được kết quả rất sạch: **0 trên 65.752 đơn có xung đột giá trị**. Nhờ đó, nhóm gom an toàn từ **180.519 dòng** về đúng **65.752 đơn hàng duy nhất**.",
                "Tuy nhiên, khi kiểm toán chéo **Order Status** và **Delivery Status** với nhãn **Late_delivery_risk**, nhóm phát hiện 2 điểm cực kỳ quan trọng: thứ nhất, **Delivery Status** khớp **100% tuyệt đối** với nhãn mục tiêu (**98.977** dòng Late delivery đều có y = 1), nên đây là cột **rò rỉ trực tiếp** phải cấm khỏi đầu vào X. Thứ hai, toàn bộ **1.367 đơn CANCELED** và **1.488 đơn SUSPECTED_FRAUD** (tổng **2.855 đơn**) đều ở trạng thái Shipping canceled nhưng hệ thống lại gán nhầm **Late_delivery_risk = 0**! Nhóm loại sạch để còn **62.897 đơn hợp lệ**: **36.048 đơn trễ (57,31%)** và **26.849 đơn đúng hạn (42,69%)**, thể hiện rõ ở **Hình 2**."
            ],
        },
        {
            "num": 5, "part": "A", "title": "Phân loại 53 cột gốc & Whitelist 17 đặc trưng tại t₀",
            "time": "2:00–2:35 (35s)", "speaker": "Huỳnh Thị Lam Linh",
            "action": "Chỉ thanh ngang nhiều màu trên cùng (tổng **53 cột**), lướt khối đỏ/tím/xám, rồi chỉ **Hình 3** góc phải dưới.",
            "paragraphs": [
                "Thanh phân bổ trên màn hình thống kê đủ **53 cột gốc** mà nhóm đã kiểm toán từng cột một theo đúng thời điểm dự báo **t₀ = order date (DateOrders)**:",
                "• **4 cột màu đỏ** là nhóm hậu nghiệm bắt buộc loại khỏi X: Delivery Status, Days for shipping (real), shipping date (chỉ kiểm tra độ trưởng thành nhãn), và Order Status (chỉ lọc nhãn hủy/gian lận). • **1 cột màu vàng** là Days for shipment (scheduled) bị loại do đa cộng tuyến 1-1 với Shipping Mode (0, 1, 2 hoặc 4 ngày). • **2 cột màu tím** thiếu quá nặng: Product Description thiếu **100%** và Order Zipcode thiếu **86,24%**. • **3 cột màu cam** là lợi nhuận đối soát sau đơn (Benefit, Order Profit, Profit Ratio) loại thận trọng. • **25 cột màu xám** là PII (Email, Password, tên, đường), hằng số vô nghĩa (**Product Status = 0**), link ảnh, mã ID và địa lý phân mảnh quá cao như **3.597 thành phố**.",
                "Cuối cùng, nhóm chỉ giữ đúng **17 đặc trưng sạch tại t₀** — gồm **11 biến số** và **6 biến phân loại**. Khi qua bộ biến đổi SimpleImputer + StandardScaler + OneHotEncoder(handle_unknown='ignore') chỉ **.fit() trên Train**, dữ liệu mở rộng thành **56 cột số hóa**. Sơ đồ **Hình 3** cho thấy hai nhánh đặc trưng X(t₀) và nhãn hồi cứu y được tách biệt hoàn toàn."
            ],
        },
        {
            "num": 6, "part": "A", "title": "Thống kê 11 biến số & Chiều phân loại phụ [TƯƠNG TÁC]",
            "time": "2:35–3:05 (30s)", "speaker": "Huỳnh Thị Lam Linh",
            "action": "Chỉ lướt bảng 11 biến số; sau đó **BẤM LẦN LƯỢT 4 NÚT TAB**: Thị trường → Thanh toán → Khách hàng → Giá trị đơn.",
            "paragraphs": [
                "Trước khi tìm quy luật dự báo, nhóm kiểm tra phân phối cả 11 biến số trên **62.897 đơn hợp lệ**. Toàn bộ 17 đặc trưng sạch đều **0 giá trị khuyết**. Một đơn trung bình có **2,75 dòng sản phẩm**, **5,84 món**, doanh thu niêm yết **559,9 USD**, giá trị sau chiết khấu **503,1 USD** với mức giảm trung bình **10,2%**. Do các biến tiền tệ lệch phải mạnh (tối đa **3.450 USD**), bước StandardScaler là bắt buộc cho hồi quy Logistic và MLP.",
                "Bây giờ, em xin bấm chuyển nhanh 4 góc nhìn bên phải để Thầy/Cô so sánh với vạch đỏ trung bình **57,31%**: *(bấm Thị trường)* cả 5 thị trường đều phẳng quanh **56,5%–57,7%**; *(bấm Thanh toán)* cả 4 phương thức đều sát **56,7%–57,5%**; *(bấm Khách hàng)* 3 phân khúc chỉ lệch chưa tới **0,6%**; *(bấm Giá trị đơn)* từ dưới 150 USD tới trên 800 USD đều quanh **56,6%–57,7%**.",
                "Phát hiện rất rõ ràng: **tín hiệu dự báo giao trễ KHÔNG nằm ở số tiền đơn hàng hay kênh thanh toán.** Vậy nó nằm ở đâu? Câu trả lời ngay ở slide tiếp theo."
            ],
        },
        {
            "num": 7, "part": "A", "title": "Quy luật SLA ẩn: Shipping Mode × cutoff 12:00",
            "time": "3:05–3:40 (35s)", "speaker": "Huỳnh Thị Lam Linh",
            "action": "Click phóng to **Hình 4** (cột Same Day 0% vs 100%) rồi chỉ sang **Hình 5** (bước nhảy tại vạch đỏ 12:00) và bảng 8 dòng bên dưới.",
            "paragraphs": [
                "Đây là **phát hiện quan trọng nhất của toàn bộ phần EDA**. Khi kết hợp **Shipping Mode** với khung giờ đặt đơn trước và sau **12:00 trưa**, **Hình 4** và bảng thực nghiệm phơi bày hoàn toàn quy luật vận hành ẩn trong DataCo:",
                "• **First Class** (**9.602 đơn**): cam kết 1 ngày nhưng thực tế luôn giao **2 ngày** → **trễ 100,0%** cả sáng lẫn chiều. • **Same Day** (**3.407 đơn**): cam kết 0 ngày → đặt buổi sáng (**00h–11h59**) thực tế luôn 0 ngày (**0,0% trễ** trên 1.759 đơn); bước qua **12:00 trưa**, thực tế nhảy lên 1 ngày (**100,0% trễ** trên 1.648 đơn!). • **Second Class** (**12.256 đơn**, hẹn 2 ngày) và **Standard Class** (**37.632 đơn**, hẹn 4 ngày): số ngày giao thực rơi ngẫu nhiên đều trong tập **{2, 3, 4, 5, 6}**, cho tỷ lệ trễ xấp xỉ **80,0%** và **39,8%**.",
                "Hệ quả trực tiếp ở **Hình 5**: tỷ lệ giao trễ toàn cục vọt từ **53,74% lúc 11h** lên **62,28% lúc 12h** (**+8,54 điểm %** chỉ sau 1 giờ). Về Toán cho máy học, đây là **tương tác phi tuyến bậc hai** (mode × is_afternoon) mà hồi quy Logistic cộng tính thuần không thể tự nắm bắt — nhưng Random Forest và MLP thì làm được."
            ],
        },
        {
            "num": 8, "part": "A", "title": "Xu hướng 37 tháng & Biến thiên 23 khu vực",
            "time": "3:40–4:05 (25s)", "speaker": "Huỳnh Thị Lam Linh",
            "action": "Chỉ sang **Hình 6** (đường đỏ ngang và 4 cột cuối tăng vọt), rồi **Hình 7** (Canada và Central Africa).",
            "paragraphs": [
                "Trước khi chia tập huấn luyện, nhóm kiểm tra thêm hai yếu tố nền là **thời gian** và **địa lý**. Ở **Hình 6**, suốt 37 tháng từ **01/2015 đến 01/2018**, dù 4 tháng cuối năm 2017 sản lượng đơn tăng mạnh lên **1.956–2.037 đơn/tháng**, đường đỏ tỷ lệ trễ vẫn phẳng quanh **55,0%–59,9%** — chứng minh biến mục tiêu Y có **tính dừng về trung bình**, không bị concept drift nghiêm trọng.",
                "Ở **Hình 7**, tỷ lệ trễ giữa 23 khu vực Order Region chỉ dao động hẹp **±3–4%** quanh trung bình 57,3%. Hai đầu mút **Central Africa (60,04%, n=533)** và **Canada (52,58%, n=291)** đều ít mẫu nên sai số chuẩn lớn (**SE ≈ 2,1–2,9%**). Điều này củng cố quyết định dùng chuẩn hóa **L2** cho LR và không đưa 3.597 thành phố vào mô hình.",
                "Tiếp theo, em xin mời bạn **Trúc Chi** trình bày thiết kế chia tập theo thời gian."
            ],
        },
        {
            "num": 9, "part": "A", "title": "Temporal Split 70/15/15, Label Maturity & Shift",
            "time": "4:05–4:35 (30s)", "speaker": "Võ Trúc Chi",
            "action": "Chỉ vào **Hình 8** (3 nhánh lọc), **Hình 9** (2 vạch dọc cắt), và cột cuối bảng (**5 ngành hàng mới**).",
            "paragraphs": [
                "Em cảm ơn bạn Linh. Vì đây là bài toán dự đoán tương lai, nhóm **không dùng random K-Fold** mà áp dụng **Temporal Split 70/15/15** sắp tăng dần theo order_date, khóa SHA256 với **split_id = 5fecbc70414ee4d77635**.",
                "Ở **Hình 8**, nhóm kiểm soát chặt **Label Maturity**: tại Cutoff 1 (16/03/2017) loại **199 đơn** chưa giao xong khỏi Train; tại Cutoff 2 (05/09/2017) loại tiếp **193 đơn** khỏi Validation — còn lại **62.505 đơn** sử dụng (Train **43.828**, Val **9.242**, Frozen Test **9.435**).",
                "Đặc biệt, bảng bên dưới phơi bày hiện tượng **Distribution Shift** thật trong DataCo: Train có đủ 5 thị trường, Validation chỉ còn Europe & LATAM, còn Frozen Test chỉ còn Europe & Pacific Asia và **xuất hiện 5 ngành hàng MỚI chưa từng thấy ở Train** — chiếm **4.548 đơn (48,2% Test!)**. Nhờ handle_unknown='ignore', pipeline không lỗi và sẵn sàng kiểm chứng độ bền vững thật sự. Xin mời bạn **Ngọc Lan** sang **Phần B**."
            ],
        },
        {
            "num": 10, "part": "B", "title": "Khung 4 tầng chỉ số & Kiến trúc 4 mô hình",
            "time": "4:35–5:05 (30s)", "speaker": "Lê Thị Ngọc Lan",
            "action": "Chỉ ngang qua 4 thẻ mô hình ở **Hình 10**, rồi lướt xuống 4 dòng bảng khung đánh giá.",
            "paragraphs": [
                "Em cảm ơn bạn Chi. Bắt đầu Phần B, thay vì chỉ báo mỗi Accuracy hay F1 rời rạc, nhóm xây dựng **khung đánh giá 4 tầng** phù hợp nhất với đồ án thực tế Khoa học Dữ liệu: **(1) Xếp hạng không phụ thuộc ngưỡng** (ROC-AUC, AP, Bootstrap 95% CI); **(2) Chất lượng xác suất & hiệu chuẩn** (Log-Loss, Brier Score, ECE 10 bins); **(3) Quyết định tại ngưỡng τ** (ưu tiên **MCC** và Balanced Acc bên cạnh Prec/Rec/Spec/F1); và **(4) Vận hành & kiểm chứng** (Top-K/Lift@K, Bayes Limit, Ablation Study).",
                "Ở **Hình 10**, cả 4 họ mô hình đại diện từ đơn giản tới phức tạp — **Dummy (Prior)** của bạn Trúc Chi, **Logistic Regression L2 (L-BFGS)**, **Random Forest 250 cây (Gini)** của em và **MLP Neural Net (ReLU + Adam)** của bạn Tấn Lên — đều dùng chung **17 đặc trưng sạch** và **đúng split_id** để so sánh công bằng tuyệt đối."
            ],
        },
        {
            "num": 11, "part": "B", "title": "Tinh chỉnh 18 cấu hình Validation & Hội tụ MLP [TƯƠNG TÁC]",
            "time": "5:05–5:40 (35s)", "speaker": "Lê Thị Ngọc Lan",
            "action": "**BẤM LẦN LƯỢT CÁC NÚT LỌC:** LR (4) → RF (9) → MLP (4), rồi chỉ sang **Hình 11** bên phải.",
            "paragraphs": [
                "Toàn bộ việc tinh chỉnh siêu tham số và chọn Champion đều diễn ra **chỉ trên tập Validation (n = 9.242)**, chưa chạm vào Test. Bảng bên trái lưu đủ **18 cấu hình**, tiêu chí chọn chính là **Val AP** (hòa chọn Log-Loss thấp hơn).",
                "*(Bấm LR)* Logistic Regression ổn định quanh **AP ≈ 0,838–0,839**, tốt nhất ở **C = 5,0 (AP = 0,8393)**. *(Bấm RF)* Random Forest vượt hẳn lên vùng **0,849–0,857**; cấu hình **n_estimators = 250, max_depth = None, min_samples_leaf = 5** đạt đỉnh **AP = 0,8566 (ROC-AUC = 0,7793)** và được khóa làm **Champion**. *(Bấm MLP)* Mạng gọn 1 lớp ẩn **(32,), α = 0,001** đạt **AP = 0,8545**, tốt hơn mạng sâu (64,32) hay (128,64).",
                "Ở **Hình 11**, Loss đỏ giảm mượt từ **0,624 xuống 0,497**, còn Accuracy nội bộ đạt đỉnh **0,7141 ở epoch 23** rồi hạ về **0,7043 ở epoch 34** — nhờ **early_stopping=True**, mô hình tự dừng kịp lúc chống overfitting. Xin mời bạn **Vĩnh Chi** trình bày kết quả trên Frozen Test."
            ],
        },
        {
            "num": 12, "part": "B", "title": "“Bẫy ngưỡng F1” vs Ngưỡng tối ưu MCC [TƯƠNG TÁC]",
            "time": "5:40–6:25 (45s)", "speaker": "Nguyễn Lương Vĩnh Chi",
            "action": "Chỉ **Hình 12** (đường xanh τ_F1 vs đường đỏ τ_MCC), rồi **BẤM TAB** từ τ_MCC → **τ_F1 (Bẫy F1)** → quay lại **τ_MCC (Khuyến nghị)**!",
            "paragraphs": [
                "Cảm ơn chị Lan. Thưa Thầy/Cô, trước khi đọc bảng Test, nhóm muốn nhấn mạnh một **phát hiện phương pháp luận quan trọng**: **'Bẫy ngưỡng F1'**.",
                "Vì lớp trễ chiếm **56,8%**, nếu mô hình lười đoán **tất cả là 1** (Recall = 100%, Precision = 56,8%), **F1 tự động đạt 0,7243** dù vô dụng vì F1 **bỏ qua hoàn toàn ô TN**. Do đó ở **Hình 12**, lưới tối ưu F1 bị kéo sụp xuống **0,10 (LR)** và **0,25 (RF)**, Specificity tụt còn 0%–6%. Ngược lại, **MCC dùng cả 4 ô** nên đặt đỉnh ổn định tại **0,50 (LR)** và **0,55 (RF)**.",
                "Để thấy trực tiếp trên Test (**n = 9.435**), em xin bấm tab **τ_F1 (Bẫy F1)**: *(bấm)* Dummy và LR dính **4.006 báo động giả, TN = 0, MCC = 0**; RF cũng dính **3.793 báo động giả** dù F1 nhìn cao (**0,7411**). Chuyển về tab **τ_MCC (Khuyến nghị)**: *(bấm)* RF ở **τ_MCC = 0,55** đạt **Precision = 89,48%**, **Specificity = 90,61%**, **Balanced Acc = 74,77%**, **MCC = 0,5047**, và **giảm 90% báo động giả (3.793 → chỉ còn 376 đơn!)**."
            ],
        },
        {
            "num": 13, "part": "B", "title": "ROC, PR, Bootstrap 95% CI & Giới hạn Bayes",
            "time": "6:25–7:05 (40s)", "speaker": "Nguyễn Lương Vĩnh Chi",
            "action": "Click phóng to **Hình 13** nếu cần, chỉ vào đường xanh lá RF sát chấm đen Bayes, và chú thích dấu **(*)** của AP Bayes.",
            "paragraphs": [
                "Slide 13 đánh giá năng lực xếp hạng không phụ thuộc ngưỡng trên **9.435 đơn Frozen Test** kèm **KTC Bootstrap 95% (B = 1.000)** và đối chiếu **trần toán học Bayes Limit** học từ Train.",
                "Trên **đồ thị ROC bên trái**, **Random Forest đạt AUC = 0,7735 [0,764; 0,783]** — tách hẳn khỏi Dummy (**0,500**), vượt LR thuần (**0,7485 [0,739; 0,759]**), và **chỉ cách trần Bayes (0,7747) đúng 0,0012!** Tức là RF đã khai thác gần cạn thông tin hợp pháp trong dữ liệu.",
                "Trên **đồ thị PR bên phải**, cả 3 mô hình giữ **Precision = 100%** phẳng tới Recall ≈ 0,27–0,30 (nhóm First Class & Same Day chiều). Lưu ý tinh tế dấu **(*)**: con số **AP = 0,8247** của Bayes nhìn thấp hơn RF (**0,8561**) chỉ do công thức AP bậc thang bị phạt toán học khi **đồng hạng (ties)** ở 8 mức xác suất rời rạc; còn trên đồ thị, đường chấm đen Bayes vẫn **bao cao nhất ở mọi mức Recall**."
            ],
        },
        {
            "num": 14, "part": "B", "title": "Hiệu chuẩn xác suất & Proper Scoring Rules",
            "time": "7:05–7:40 (35s)", "speaker": "Nguyễn Lương Vĩnh Chi",
            "action": "Chỉ **Hình 14** (đường xanh dương LR bám sát y = x), rồi chỉ công thức **Murphy** ở hộp bên phải.",
            "paragraphs": [
                "Trong bài toán ra quyết định, xác suất đầu ra phải đáng tin — nói 80% trễ thì thực tế phải xấp xỉ 80%. **Hình 14** vẽ Reliability Diagram 10 bins trên Frozen Test.",
                "Nếu chỉ nhìn **ECE**, Logistic Regression bám đường y = x sát nhất (**ECE = 0,0175** — lệch trung bình chỉ 1,75%), tốt hơn RF (**0,0446**) và MLP (**0,0514**). Vậy tại sao nhóm vẫn chọn RF làm Champion?",
                "Câu trả lời nằm ở **phân rã Murphy**: **Brier = Reliability − Resolution + Uncertainty**. RF lấy trung bình 250 cây nên hai đầu hơi co vào giữa làm tăng Reliability nhẹ; nhưng nhờ bắt được cutoff 12:00, **độ phân tách (Resolution) vượt trội**, giúp RF thắng cả **Log-Loss (0,5183 vs 0,5384)** lẫn **Brier Score (0,1783 vs 0,1885)**. Nếu triển khai cần ECE thấp hơn, ta có thể bọc Platt Scaling trên Validation."
            ],
        },
        {
            "num": 15, "part": "B", "title": "Đối chiếu trực quan: τ_F1 vs τ_MCC",
            "time": "7:40–8:05 (25s)", "speaker": "Nguyễn Lương Vĩnh Chi",
            "action": "Chỉ lướt **Hình 15** và **Hình 16** (xuất tại τ_F1), rồi chỉ dứt khoát từ hộp **đỏ bên trái** sang hộp **xanh lá bên phải**.",
            "paragraphs": [
                "Slide này giữ trọn tính minh bạch của pipeline gốc: **Hình 15 và Hình 16** xuất tự động ở ngưỡng **τ_F1** — nên Thầy/Cô thấy ngay vì sao cột MCC của Dummy/LR bằng 0, RF chỉ ~**0,18**, và ma trận nhầm lẫn RF dính **3.793 báo động giả (TN chỉ 213 đơn)**.",
                "Nhóm giữ nguyên để đối chứng trực tiếp với hộp xanh bên phải: chỉ cần chuyển sang ngưỡng vận hành khuyến nghị **τ_MCC = 0,55** chốt từ Validation, **TN tăng gấp 17 lần lên 3.630 đơn**, báo động giả **FP giảm 90% còn 376 đơn**, **Precision đạt 89,48%** — cứ **10 đơn cảnh báo trễ thì có gần 9 đơn trễ thật!**"
            ],
        },
        {
            "num": 16, "part": "B", "title": "Ablation Study & Giải thích đặc trưng XAI",
            "time": "8:05–8:45 (40s)", "speaker": "Lê Thị Ngọc Lan",
            "action": "Chỉ **Hình 17** (cột bỏ mode tụt về **0,50**, cột LR+t.tác bật lên **0,776**), rồi sang **Hình 18**.",
            "paragraphs": [
                "Cảm ơn bạn Vĩnh Chi. Nếu Thầy/Cô hỏi: *làm sao chắc chắn 100% không còn biến rò rỉ ẩn trong 17 đặc trưng?* Câu trả lời bằng thực nghiệm nằm ngay ở **Ablation Study tại Hình 17**:",
                "(1) **Chứng minh 0 rò rỉ ẩn:** khi bỏ duy nhất cột **shipping_mode**, cả RF lẫn LR đều rơi thẳng về **ROC-AUC = 0,523 và MCC ≈ 0** (−0,006 và +0,012). (2) **Chứng minh tương tác phi tuyến:** chỉ cần thêm đúng 1 biến **shipping_mode × is_afternoon**, Logistic Regression nhảy vọt từ **0,749 lên 0,776** (ngang RF **0,774** và Bayes **0,775**).",
                "Ở **Hình 18**, cả hai họ mô hình hội tụ vào shipping_mode và order_hour — trong LR, First Class có **β = +6,44 (odds tăng ~625 lần!)**. Nhóm cũng lưu ý tỉnh táo: các biến số như total_discount chiếm ~5% trên Gini Importance của RF là do **thiên vị MDI của biến liên tục nhiều điểm cắt**, chứ không phải tín hiệu nhân quả — điều đã được Ablation xác nhận."
            ],
        },
        {
            "num": 17, "part": "B", "title": "Top-K / Lift@K & Phân tích lỗi lát cắt",
            "time": "8:45–9:15 (30s)", "speaker": "Nguyễn Lương Vĩnh Chi",
            "action": "Chỉ **Hình 19** & dòng **20%** bảng Top-K bên trái, rồi **Hình 20** bên phải (cột Same Day & 5 ngành mới).",
            "paragraphs": [
                "Trong vận hành kho thực tế, **Hình 19** và bảng **Top-K** trả lời kịch bản giới hạn nhân lực. Vì tỷ lệ nền là 57,54%, **trần toán học của Lift là 1/0,5754 = 1,74×**. Ở **Top 5% (472 đơn)** và **Top 10% (944 đơn)**, RF đạt **Precision = 100%**, chạm đúng **100% trần Lift 1,74×**! Nếu kho chỉ rà soát được **20% đơn rủi ro nhất (1.887 đơn)**, RF bắt trúng **1.835 đơn trễ** (chỉ 52 nhầm, **Precision = 97,24%, Lift = 1,69×**) so với ~1.060 đơn nếu chọn ngẫu nhiên.",
                "Ở **Hình 20**, phân tích lát cắt cho 2 điểm rất đẹp: (1) ở **Same Day**, Brier giảm từ Bernoulli **0,249 xuống 0,0342 (−86%!)** nhờ học cutoff 12:00, trong khi Second (**0,160**) và Standard (**0,242**) chạm sàn nhiễu Bernoulli; (2) trước **5 ngành hàng MỚI hoàn toàn ở Test (n = 4.548, chiếm 48,2%)**, RF vẫn đạt **Brier = 0,1772 ≈ đã thấy (0,1794)** — **0 suy giảm** trước Distribution Shift. Xin mời anh **Tấn Lên** kết luận."
            ],
        },
        {
            "num": 18, "part": "CLOSE", "title": "Kết luận, Khuyến nghị & Giới hạn trung thực",
            "time": "9:15–10:00 (45s)", "speaker": "Dư Tấn Lên",
            "action": "Chỉ 2 thẻ kết luận, hộp khuyến nghị/giới hạn và **Hình 21**. Kết thúc sẵn sàng bấm **PHẦN A / PHẦN B** hoặc mở Dashboard demo khi được hỏi.",
            "paragraphs": [
                "Cảm ơn bạn Vĩnh Chi. Nhóm 02 xin gói lại toàn bộ đồ án trong **3 điểm chính**:",
                "(1) **Dữ liệu:** chuyển sang **DataCo** (tín hiệu **ΔAP +0,2807**, gấp ~70× Olist), kiểm toán đủ **3 file CSV và 53 cột**, loại **2.855 đơn hủy/gian lận** và **392 đơn chưa trưởng thành**, khóa **SHA256**. (2) **Mô hình:** **Random Forest ★** dẫn đầu (**AUC = 0,7735** sát Bayes **0,7747**, **AP = 0,8561**, **Brier = 0,1783**, **Log-Loss = 0,5183**); đổi sang **τ_MCC = 0,55** đạt **Precision 89,48%**, giảm **90% báo động giả**. (3) **Khuyến nghị & liêm chính:** rà soát ngay SLA **First Class** (trễ 100%), truyền thông rõ **cutoff 12:00 Same Day**, ưu tiên **Top 20% đơn**. Đồng thời nhóm trung thực báo cáo DataCo mang đặc điểm dữ liệu **mô phỏng** (Second/Standard rơi đều {2..6}) nên không thể hợp pháp đạt AUC 0,95+; hướng mở rộng là dữ liệu tồn kho, thời tiết và hãng vận chuyển thật.",
                "Ở **Hình 21**, 4 mô hình đã đóng gói chỉ đọc vào **Dashboard Streamlit tiếng Việt (4 tab)** hỗ trợ mô phỏng 1 đơn trực tiếp. Nhóm 02 xin chân thành cảm ơn Thầy và Quý Hội đồng đã lắng nghe, và sẵn sàng trả lời câu hỏi phản biện ạ!"
            ],
        },
    ]


def main() -> None:
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = FONT_BODY
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_BODY)
    normal.font.size = Pt(10.6)

    sec = doc.sections[0]
    sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.35); sec.bottom_margin = Cm(1.35)
    sec.left_margin = Cm(1.8); sec.right_margin = Cm(1.8)
    sec.header_distance = Cm(0.6); sec.footer_distance = Cm(0.6)

    # Header / Footer gọn để in cầm tay
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run(hp.add_run("GR02 · KỊCH BẢN CẦM TAY 18 SLIDE (DATACO · 10 PHÚT 00 GIÂY)"), size=8.3, bold=True, color=NAVY)
    hp._p.get_or_add_pPr().append(parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="0F2E5C"/></w:pBdr>'
    ))
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run(fp.add_run("Trang "), size=8.8, color=MUTED)
    add_field(fp, "PAGE", size=8.8, color=MUTED)
    set_run(fp.add_run(" / "), size=8.8, color=MUTED)
    add_field(fp, "NUMPAGES", size=8.8, color=MUTED)

    # ─────────── TRANG 1: TỜ TRA CỨU NHANH KHI CẦM TAY ───────────
    p_top = doc.add_paragraph()
    p_top.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_top.paragraph_format.space_after = Pt(2)
    set_run(p_top.add_run("TRƯỜNG ĐH GIAO THÔNG VẬN TẢI TP.HCM · MÃ HP 012012710702 · GVHD: TS. TRẦN THẾ VINH"), size=9.2, bold=True, color=BLUE)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_after = Pt(2)
    set_run(p_title.add_run("KỊCH BẢN THUYẾT TRÌNH CẦM TAY — BỘ 18 SLIDE MỚI (DATACO)"), size=16.0, bold=True, color=NAVY)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_after = Pt(8)
    set_run(p_sub.add_run("Đi kèm trực tiếp file: reports/slides_DataCo_PhanTich_Va_DanhGia_GR02.html  ·  Tổng thời lượng: 10 phút 00 giây"), size=9.8, italic=True, color=MUTED)

    p_s1 = doc.add_paragraph(); p_s1.paragraph_format.space_after = Pt(3)
    set_run(p_s1.add_run("1. Phân công & Mốc thời gian chuẩn (có thể đọc 1 người hoặc chia 5 người)"), size=11.0, bold=True, color=NAVY)
    add_compact_table(
        doc,
        ["Mốc giờ", "Slide phụ trách", "Thành viên (100%)", "Nội dung chính", "Thời lượng"],
        [
            ["0:00 – 0:50", "Slide 1 – 2", "**Dư Tấn Lên** (NT)", "Mở đầu, KPI, lộ trình 2 phần & 5 thành viên", "0:50"],
            ["0:50 – 4:05", "Slide 3 – 8", "**Huỳnh Thị Lam Linh**", "3 CSV, phễu 62.897, 53 cột, SLA 12:00, 37 th., 23 vùng", "3:15"],
            ["4:05 – 4:35", "Slide 9", "**Võ Trúc Chi**", "Temporal Split 70/15/15, Label Maturity, 5 ngành mới", "0:30"],
            ["4:35 – 5:40", "Slide 10 – 11", "**Lê Thị Ngọc Lan**", "Khung 4 tầng, 4 mô hình, 18 cấu hình Val & MLP", "1:05"],
            ["5:40 – 8:05", "Slide 12 – 15", "**Nguyễn Lương Vĩnh Chi**", "Bẫy τ_F1 vs τ_MCC, ROC/PR/Bayes, ECE & đối chiếu", "2:25"],
            ["8:05 – 8:45", "Slide 16", "**Lê Thị Ngọc Lan**", "Ablation (0 rò rỉ ẩn, mode×giờ) & XAI (Gini/LR)", "0:40"],
            ["8:45 – 9:15", "Slide 17", "**Nguyễn Lương Vĩnh Chi**", "Top-K Lift 1,74× & phân tích lỗi 5 ngành mới", "0:30"],
            ["9:15 – 10:00", "Slide 18", "**Dư Tấn Lên** (NT)", "Kết luận, khuyến nghị SLA, giới hạn & Dashboard", "0:45"],
        ],
        widths=[2.3, 2.3, 3.8, 7.2, 1.8],
        font_size=8.8,
        center_cols={0, 1, 4},
        left_cols={2, 3},
    )

    p_s2 = doc.add_paragraph(); p_s2.paragraph_format.space_before = Pt(4); p_s2.paragraph_format.space_after = Pt(3)
    set_run(p_s2.add_run("2. Bảng số liệu “bỏ túi” (nhìn lướt 1 giây không bao giờ nhầm)"), size=11.0, bold=True, color=NAVY)
    add_compact_table(
        doc,
        ["Nhóm chỉ số", "Giá trị chuẩn để đọc", "Nhóm chỉ số", "Giá trị chuẩn để đọc"],
        [
            ["File CSV gốc", "**3 file** (chính: 180.519 × 53)", "RF ROC-AUC (Test)", "**0,7735** [0,764; 0,783]"],
            ["Phễu đơn sạch", "65.752 → **62.897** (57,31% trễ)", "Bayes Limit AUC", "**0,7747** (RF cách 0,0012!)"],
            ["Loại hủy/gian lận", "**2.855 đơn** (1.367 + 1.488)", "RF AP vs Dummy", "**0,8561** vs 0,5754 (**Δ+0,2807**)"],
            ["Loại chưa trưởng thành", "**392 đơn** (199 Train + 193 Val)", "LR / RF / MLP ECE", "**0,0175** / 0,0446 / 0,0514"],
            ["Split (70/15/15)", "Train **43.828** · Val **9.242** · Test **9.435**", "RF Log-Loss / Brier", "**0,5183** / **0,1783**"],
            ["5 ngành hàng mới", "**4.548 đơn (48,2% Test)**", "RF τ_MCC = 0,55", "Prec **89,48%** · MCC **0,5047** · FP **376**"],
            ["Same Day cutoff 12h", "Sáng **0,0%** · Chiều **100,0%**", "RF τ_F1 = 0,25", "F1 0,7411 · MCC 0,1769 · FP **3.793**"],
            ["Bỏ shipping_mode", "AUC rơi về **0,523** (MCC ≈ 0)", "Top 10% / Top 20%", "P **100%** (1,74×) / **97,24%** (1.835/1.887)"],
        ],
        widths=[3.4, 5.3, 3.4, 5.3],
        font_size=8.6,
        left_cols={0, 1, 2, 3},
    )

    p_s3 = doc.add_paragraph(); p_s3.paragraph_format.space_before = Pt(4); p_s3.paragraph_format.space_after = Pt(3)
    set_run(p_s3.add_run("3. Phím tắt & Thao tác tương tác bắt buộc nhớ"), size=11.0, bold=True, color=NAVY)
    add_compact_table(
        doc,
        ["Phím / Nút", "Tác dụng khi chiếu", "Mẹo dùng đúng lúc"],
        [
            ["**F** · **→ / ← / Space**", "Toàn màn hình · Chuyển slide", "Bật F ngay trước khi nói Slide 1"],
            ["**Click đồng hồ 10:00**", "Đếm ngược 10 phút (double-click reset)", "Bấm bắt đầu lúc chào Hội đồng; đỏ khi hết giờ"],
            ["**Click vào biểu đồ**", "Phóng to Lightbox nét căng", "Rất hữu ích ở Hình 4, Hình 12, Hình 13, Hình 17"],
            ["**N** · **G**", "Mở ghi chú rút gọn · Lưới 18 slide", "Dùng G để nhảy thẳng về slide Hội đồng hỏi"],
            ["**PHẦN A / PHẦN B**", "Nhảy nhanh tới Slide 3 / Slide 10", "Nút sẵn trên thanh trên cùng"],
            ["**3 slide có nút tương tác**", "S6 (4 tab EDA) · S11 (lọc tuning) · S12 (đổi τ)", "Nhớ bấm **τ_F1 → τ_MCC** ở Slide 12 cho ấn tượng!"],
        ],
        widths=[4.0, 6.2, 7.2],
        font_size=8.7,
        left_cols={0, 1, 2},
    )

    p_tip = doc.add_paragraph()
    p_tip.paragraph_format.space_before = Pt(6)
    p_tip.paragraph_format.space_after = Pt(0)
    t_tip = doc.add_table(rows=1, cols=1)
    t_tip.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t_tip.cell(0, 0); set_shading(c, "FFFBEB"); set_margins(c, 55, 55, 100, 100)
    c._tc.get_or_add_tcPr().append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}><w:left w:val="single" w:sz="22" w:space="0" w:color="D97706"/>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="FDE68A"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="FDE68A"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="FDE68A"/></w:tcBorders>'
    ))
    set_tbl_col_widths(t_tip, [17.4])
    pt = c.paragraphs[0]; pt.paragraph_format.space_after = Pt(0); pt.paragraph_format.line_spacing = 1.2
    set_run(pt.add_run("Mẹo in cầm tay: "), size=9.4, bold=True, color=AMBER)
    add_rich_runs(pt, "In **2 mặt (khổ A4 dọc)** rồi bấm ghim góc trái — tổng chỉ khoảng 6 tờ giấy gọn gàng. Các con số **in đậm màu xanh đậm** được đánh dấu sẵn để khi cúi nhìn 1 nhịp là bắt đúng câu ngay!", size=9.4, color=DARK)

    # ─────────── TRANG 2+: 18 THẺ SLIDE ───────────
    doc.add_page_break()
    for i, s in enumerate(get_slides()):
        add_slide_card(doc, s)

    # ─────────── TRANG CUỐI: THẺ CỨU NGUY HỎI–ĐÁP 1 TRANG ───────────
    doc.add_page_break()
    p_qa = doc.add_paragraph()
    p_qa.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_qa.paragraph_format.space_after = Pt(4)
    set_run(p_qa.add_run("TỜ CỨU NGUY PHẢN BIỆN — 8 CÂU HỎI GIẢNG VIÊN HAY HỎI NHẤT"), size=13.5, bold=True, color=NAVY)
    p_qa2 = doc.add_paragraph()
    p_qa2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_qa2.paragraph_format.space_after = Pt(8)
    set_run(p_qa2.add_run("Trả lời đúng trọng tâm 1–2 câu · Chỉ ngay về slide tương ứng bằng nút PHẦN A / PHẦN B hoặc phím G"), size=9.4, italic=True, color=MUTED)

    qa_rows = [
        ["**1. Bộ dữ liệu có bao nhiêu file CSV, sao không dùng file log?**\n*(Nhảy Slide 3)*",
         "Có **3 file CSV** (180.519 dòng đơn hàng + 53 dòng từ điển + 469.977 dòng log web). File tokenized_access_logs.csv **không có khóa Order Id hay Customer Id** nên không thể nối 1-1 với nhãn giao trễ."],
        ["**2. Sao AUC của RF chỉ 0,7735 chứ không lên 0,90–0,95?**\n*(Nhảy Slide 7 & 13)*",
         "Vì trong DataCo, ngày giao thực của Second/Standard rơi ngẫu nhiên đều **{2,3,4,5,6}**. Trần toán học **Bayes Limit là 0,7747**, nên RF **0,7735** đã đạt **99,8%** trần hợp pháp — muốn 0,95+ chỉ có cách đưa biến rò rỉ hoặc lọc bỏ gói khó (sai đạo đức học thuật)."],
        ["**3. Sao AP của Bayes (0,8247) lại thấp hơn RF (0,8561)?**\n*(Nhảy Slide 13)*",
         "Do công thức AP bậc thang **phạt điểm đồng hạng (ties)** khi Bayes chỉ có 8 mức xác suất rời rạc. Nhìn trực quan trên đồ thị PR ở Slide 13, đường chấm đen Bayes vẫn **nằm cao nhất ở mọi mức Recall**."],
        ["**4. Sao LR có ECE tốt hơn RF (0,0175 vs 0,0446) vẫn chọn RF?**\n*(Nhảy Slide 14)*",
         "Theo phân rã **Murphy**, Brier = Reliability − Resolution + Uncertainty. RF có độ phân tách **Resolution** vượt trội nhờ học cutoff 12:00 nên thắng cả **Log-Loss (0,5183)**, **Brier (0,1783)**, **AP (0,8561)** và **AUC (0,7735)**."],
        ["**5. Sao Hình 15 & 16 ghi MCC ≈ 0,18 mà bảng lại ghi 0,5047?**\n*(Nhảy Slide 12 & 15)*",
         "Hình 15–16 xuất tại ngưỡng **τ_F1 = 0,25** để minh họa bẫy ngưỡng F1 (**FP = 3.793**). Còn **0,5047** là tại ngưỡng vận hành khuyến nghị **τ_MCC = 0,55** (**FP giảm 90% còn 376**, Precision **89,48%**)."],
        ["**6. Làm sao chứng minh 100% không còn leakage ẩn?**\n*(Nhảy Slide 16)*",
         "Nhờ phép thử **Ablation bỏ shipping_mode**: 16 biến còn lại tụt thẳng về **ROC-AUC = 0,523 và MCC ≈ 0**. Ngoài ra không mô hình nào vượt vô lý trần Bayes 0,7747."],
        ["**7. Sao RF Gini lại cho total_discount ~5%?**\n*(Nhảy Slide 16)*",
         "Đó là **thiên vị MDI cố hữu** của cây quyết định sâu với biến số liên tục nhiều điểm cắt. Khi bỏ shipping_mode ở Ablation, các biến tiền bạc đó không mang tín hiệu (AUC 0,523)."],
        ["**8. Lift 1,74× ở Top 10% có thấp không? Mô hình có ích gì?**\n*(Nhảy Slide 17)*",
         "Vì tỷ lệ nền là **57,54%**, trần toán học của Lift chỉ là **1/0,5754 = 1,738×** — nên **1,74× là đạt 100% trần tuyệt đối**! Ở **Top 20%** (1.887 đơn), RF bắt trúng **1.835 đơn trễ (97,24%)**, chỉ 52 nhầm."],
    ]
    add_compact_table(
        doc,
        ["Câu hỏi phản biện (slide mở nhanh)", "Đáp án ngắn gọn chuẩn xác (1–2 câu)"],
        qa_rows,
        widths=[6.0, 11.4],
        font_size=9.2,
        left_cols={0, 1},
        header_bg="047857",
    )

    p_end = doc.add_paragraph()
    p_end.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_end.paragraph_format.space_before = Pt(12)
    set_run(p_end.add_run("CHÚC NHÓM 02 BẢO VỆ THẬT BÌNH TĨNH, RÕ RÀNG VÀ ĐẠT ĐIỂM CAO!"), size=11.0, bold=True, color=NAVY)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"SAVED: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
