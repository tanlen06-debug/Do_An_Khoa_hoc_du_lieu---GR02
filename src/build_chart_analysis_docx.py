"""Sinh tài liệu Word tiếng Việt: Phân tích chi tiết toàn bộ 21 biểu đồ trong
slide báo cáo GR02 (cách hoạt động + liên hệ lý thuyết các môn học phần) và
tổng quan đầy đủ bộ dữ liệu DataCo (số lượng bản ghi, 3 bảng CSV & thứ tự ưu
tiên tiền xử lý).

Chạy:
    .venv\\Scripts\\python.exe src\\build_chart_analysis_docx.py
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
TABLES = ROOT / "reports" / "tables"
FIGS = ROOT / "reports" / "figures"
OUT_DOCX = ROOT / "reports" / "Phan_Tich_Bieu_Do_Va_Tong_Quan_CSV_GR02_DataCo.docx"

FONT_BODY = "Times New Roman"
NAVY = RGBColor(0x0F, 0x2E, 0x5C)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
TEAL = RGBColor(0x05, 0x96, 0x69)
AMBER = RGBColor(0xB4, 0x53, 0x09)
RED = RGBColor(0xB9, 0x1C, 0x1C)
DARK = RGBColor(0x11, 0x18, 0x27)
MUTED = RGBColor(0x47, 0x55, 0x69)


# ─────────── XML helpers ───────────
def set_shading(cell, hex_color: str) -> None:
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_margins(cell, top=50, bottom=50, left=80, right=80) -> None:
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


def set_run(run, size=11.0, bold=False, italic=False, color=DARK, name=FONT_BODY) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:cs"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color


def add_field(p, field: str, size=9.5, color=MUTED) -> None:
    r1 = p.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin"); r1._r.append(f1)
    r2 = p.add_run()
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = f" {field} "; r2._r.append(it)
    r3 = p.add_run()
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate"); r3._r.append(f2)
    r4 = p.add_run("1"); set_run(r4, size=size, color=color)
    r5 = p.add_run()
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end"); r5._r.append(f3)


def setup_page(sec) -> None:
    sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.9); sec.bottom_margin = Cm(1.9)
    sec.left_margin = Cm(2.1); sec.right_margin = Cm(1.9)
    sec.header_distance = Cm(0.8); sec.footer_distance = Cm(0.8)


def setup_hf(sec) -> None:
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False
    hp = sec.header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run(hp.add_run("GR02 · PHÂN TÍCH 21 BIỂU ĐỒ SLIDE & TỔNG QUAN CSV DATACO"), size=8.5, bold=True, color=NAVY)
    hp._p.get_or_add_pPr().append(parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="3" w:color="0F2E5C"/></w:pBdr>'
    ))
    fp = sec.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run(fp.add_run("Trang "), size=9.0, color=MUTED)
    add_field(fp, "PAGE", size=9.0, color=MUTED)
    set_run(fp.add_run(" / "), size=9.0, color=MUTED)
    add_field(fp, "NUMPAGES", size=9.0, color=MUTED)


def set_tbl_col_widths(table, widths_cm: list[float]) -> None:
    table.autofit = False
    tblPr = table._tbl.tblPr
    tblLayout = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
    tblPr.append(tblLayout)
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
            c = row.cells[j]
            tcPr = c._tc.get_or_add_tcPr()
            tcW = tcPr.find(qn("w:tcW"))
            if tcW is not None:
                tcPr.remove(tcW)
            tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(w * 566.929)}" w:type="dxa"/>'))


def add_part(doc: Document, text: str, page_break=True) -> None:
    if page_break:
        doc.add_page_break()
    p = doc.add_heading(text, level=1)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    for r in p.runs:
        set_run(r, size=14.5, bold=True, color=NAVY)
    p._p.get_or_add_pPr().append(parse_xml(
        f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="12" w:space="4" w:color="1D4ED8"/></w:pBdr>'
    ))


def add_h2(doc: Document, text: str, color=BLUE) -> None:
    p = doc.add_heading(text, level=2)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    for r in p.runs:
        set_run(r, size=12.2, bold=True, color=color)


def add_p(doc: Document, text: str, bold_prefix: str | None = None, size=10.8, after=3.5,
          italic=False, color=DARK, align=WD_ALIGN_PARAGRAPH.JUSTIFY, keep_with_next=False) -> None:
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.24
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.keep_with_next = keep_with_next
    if bold_prefix:
        set_run(p.add_run(bold_prefix), size=size, bold=True, color=DARK)
    set_run(p.add_run(text), size=size, italic=italic, color=color)


def add_b(doc: Document, text: str, bold_prefix: str | None = None, size=10.4) -> None:
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.20
    p.paragraph_format.space_after = Pt(2.0)
    if bold_prefix:
        set_run(p.add_run(bold_prefix), size=size, bold=True, color=DARK)
    set_run(p.add_run(text), size=size, color=DARK)


def add_callout(doc: Document, title: str, text: str, bg="EFF6FF", border="1D4ED8", size=10.0) -> None:
    t = doc.add_table(rows=1, cols=1)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t.cell(0, 0)
    set_shading(c, bg)
    set_margins(c, top=60, bottom=60, left=115, right=95)
    c._tc.get_or_add_tcPr().append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:left w:val="single" w:sz="22" w:space="0" w:color="{border}"/>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="CBD5E1"/>'
        f'</w:tcBorders>'
    ))
    set_tbl_col_widths(t, [17.0])
    t.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    p = c.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.20
    p.paragraph_format.space_after = Pt(0)
    set_run(p.add_run(title + " "), size=size, bold=True, color=NAVY)
    set_run(p.add_run(text), size=size, color=DARK)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(2.5)


def add_table(doc: Document, headers: list[str], rows: list[list[str]], widths: list[float],
              font_size=8.6, header_bg="0F2E5C", left_cols: set[int] | None = None,
              center_cols: set[int] | None = None) -> None:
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
        set_margins(c, top=42, bottom=42, left=55, right=55)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(0)
        set_run(p.add_run(h), size=font_size, bold=True, color=RGBColor(0xFF, 0xFF, 0xFF))
    for i, r in enumerate(rows):
        tr = t.rows[i + 1]
        tr._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, v in enumerate(r):
            c = tr.cells[j]
            set_shading(c, bg)
            set_margins(c, top=32, bottom=32, left=50, right=50)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.13
            if center_cols and j in center_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif left_cols and j in left_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER if len(str(v)) <= 16 else WD_ALIGN_PARAGRAPH.LEFT
            set_run(p.add_run(str(v)), size=font_size, color=DARK)
    set_tbl_col_widths(t, widths)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_after = Pt(3)


def add_figure_img(doc: Document, filename: str, caption: str, max_w_cm=15.6, max_h_cm=8.3) -> None:
    path = FIGS / filename
    if not path.exists():
        add_p(doc, f"[Thiếu tệp ảnh: {filename}]", italic=True, color=RED)
        return
    with Image.open(path) as im:
        w_px, h_px = im.size
    ratio = h_px / w_px
    w_cm = max_w_cm
    h_cm = w_cm * ratio
    if h_cm > max_h_cm:
        h_cm = max_h_cm
        w_cm = h_cm / ratio
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(3)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(path), width=Cm(w_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(4)
    set_run(p_cap.add_run(caption), size=8.8, italic=True, color=MUTED)


def add_chart_card(doc: Document, item: dict, page_break: bool = False) -> None:
    if page_break:
        doc.add_page_break()
    h = doc.add_heading(f"Hình {item['num']}. {item['title']}", level=2)
    h.paragraph_format.space_before = Pt(6)
    h.paragraph_format.space_after = Pt(3)
    h.paragraph_format.keep_with_next = True
    for r in h.runs:
        set_run(r, size=12.0, bold=True, color=NAVY)

    # Metadata bar
    t_meta = doc.add_table(rows=1, cols=3)
    t_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders(t_meta, color="BFDBFE", sz="4")
    meta_vals = [
        ("Vị trí trong Slide: ", item["slide"]),
        ("Tệp biểu đồ: ", item["file"]),
        ("Học phần trọng tâm: ", item["subjects_short"]),
    ]
    for j, (k, v) in enumerate(meta_vals):
        c = t_meta.cell(0, j)
        set_shading(c, "EFF6FF")
        set_margins(c, top=32, bottom=32, left=65, right=65)
        p = c.paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        set_run(p.add_run(k), size=8.6, bold=True, color=NAVY)
        set_run(p.add_run(v), size=8.6, color=DARK)
    set_tbl_col_widths(t_meta, [4.0, 5.8, 7.2])
    t_meta.rows[0]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    # Keep meta tied to figure
    for row in t_meta.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                p.paragraph_format.keep_with_next = True

    add_figure_img(
        doc,
        item["file"],
        f"Hình {item['num']} (Slide {item['slide_num']}): {item['title']} — Nguồn: reports/figures/{item['file']}",
        max_w_cm=15.6,
        max_h_cm=7.8,
    )

    add_p(doc, item["how"], bold_prefix="1. Cách thức biểu đồ hoạt động: ", size=10.1, after=3.0)
    add_p(doc, item["findings"], bold_prefix="2. Phát hiện & số liệu thực nghiệm chính: ", size=10.1, after=3.0)

    p_th_hdr = doc.add_paragraph()
    p_th_hdr.paragraph_format.space_before = Pt(1.5)
    p_th_hdr.paragraph_format.space_after = Pt(1.5)
    p_th_hdr.paragraph_format.keep_with_next = True
    set_run(p_th_hdr.add_run("3. Liên hệ lý thuyết với các môn học phần:"), size=10.1, bold=True, color=BLUE)

    for subj, detail in item["theory"]:
        add_b(doc, detail, bold_prefix=f"{subj}: ", size=9.9)

    add_callout(
        doc,
        "4. Câu hỏi giảng viên hay hỏi & chốt 1 câu:",
        item["qa"],
        bg="F0FDF4",
        border="059669",
        size=9.7,
    )


def map_column_group(col: str, reg_map: dict[str, dict]) -> tuple[str, str]:
    """Ánh xạ chính xác 53 cột gốc sang vai trò và lý do tiền xử lý."""
    direct = {
        "order date (DateOrders)": ("Thời gian (t₀)", "Parse datetime; trích 3 biến thời gian; sắp xếp Temporal Split"),
        "shipping date (DateOrders)": ("Hậu nghiệm (cấm X)", "Chỉ kiểm tra Label Maturity; tuyệt đối loại khỏi X"),
        "Late_delivery_risk": ("Nhãn mục tiêu (y)", "Biến mục tiêu nhị phân 0/1; 100% khớp Delivery Status"),
        "Delivery Status": ("Rò rỉ (Leakage)", "Khớp 100% với y — loại khỏi X ngay sau bước audit"),
        "Days for shipping (real)": ("Rò rỉ (Leakage)", "Chỉ biết sau khi giao hàng xong — loại khỏi X"),
        "Order Status": ("Lọc nhãn hợp lệ", "Dùng loại 2.855 đơn CANCELED/SUSPECTED_FRAUD; loại khỏi X"),
        "Shipping Mode": ("Đặc trưng phân loại", "Đưa vào X (shipping_mode) — biến dự báo mạnh nhất"),
        "Days for shipment (scheduled)": ("Đa cộng tuyến", "Ánh xạ 1-1 với Shipping Mode (0/1/2/4 ngày) — loại khỏi X"),
        "Type": ("Đặc trưng phân loại", "Đưa vào X (payment_type): DEBIT/TRANSFER/PAYMENT/CASH"),
        "Customer Segment": ("Đặc trưng phân loại", "Đưa vào X (customer_segment): Consumer/Corporate/Home Office"),
        "Market": ("Đặc trưng phân loại", "Đưa vào X (market): 5 thị trường toàn cầu"),
        "Order Region": ("Đặc trưng phân loại", "Đưa vào X (order_region): 23 khu vực giao hàng"),
        "Department Name": ("Đặc trưng phân loại", "Gom mode theo đơn → primary_department (11 ngành hàng)"),
        "Category Name": ("Tổng hợp số", "Đếm số danh mục duy nhất trong đơn → n_categories"),
        "Order Item Id": ("Khóa / Tổng hợp", "Khóa dòng sản phẩm; đếm số dòng → n_items"),
        "Order Item Quantity": ("Tổng hợp số", "Cộng theo đơn → total_quantity"),
        "Sales": ("Tổng hợp số", "Cộng theo đơn → total_sales (USD)"),
        "Order Item Total": ("Tổng hợp số", "Cộng theo đơn → total_order_value (USD sau giảm giá)"),
        "Order Item Discount": ("Tổng hợp số", "Cộng theo đơn → total_discount (USD)"),
        "Order Item Discount Rate": ("Tổng hợp số", "Trung bình theo đơn → avg_discount_rate"),
        "Order Item Product Price": ("Tổng hợp số", "Trung bình theo đơn → avg_unit_price"),
        "Order Id": ("Khóa cấp đơn", "Dùng gom 180.519 dòng → 65.752 đơn duy nhất; không đưa vào X"),
        "Product Description": ("Thiếu 100%", "180.519/180.519 null — loại bỏ hoàn toàn"),
        "Order Zipcode": ("Thiếu 86,24%", "155.679/180.519 null — loại bỏ"),
        "Product Status": ("Hằng số (0)", "Chỉ 1 giá trị duy nhất — 0 thông tin (zero variance)"),
        "Customer Email": ("PII / Ẩn danh", "Giá trị duy nhất 'XXXXXXXXX' — loại bỏ"),
        "Customer Password": ("PII / Ẩn danh", "Giá trị duy nhất 'XXXXXXXXX' — loại bỏ"),
        "Customer Fname": ("PII", "Tên khách hàng — loại bỏ (bảo mật & không tổng quát)"),
        "Customer Lname": ("PII / 8 null", "Họ khách hàng (thiếu 8 dòng) — loại bỏ"),
        "Customer Street": ("PII", "Địa chỉ đường phố — cardinality cao, loại bỏ"),
        "Customer Id": ("Khóa / ID", "Mã khách hàng — tránh ghi nhớ ID cá nhân"),
        "Order Customer Id": ("Khóa / ID", "Trùng vai trò Customer Id — loại bỏ"),
        "Customer Zipcode": ("Địa lý / 3 null", "Mã bưu chính cửa hàng (thiếu 3 dòng) — loại bỏ"),
        "Customer City": ("Địa lý dư thừa", "Cấp cửa hàng; đã có Market/Order Region"),
        "Customer State": ("Địa lý dư thừa", "Cấp cửa hàng; đã có Market/Order Region"),
        "Customer Country": ("Địa lý dư thừa", "Chỉ US & Puerto Rico — loại bỏ"),
        "Latitude": ("Địa lý dư thừa", "Tọa độ cửa hàng — không phải đích giao"),
        "Longitude": ("Địa lý dư thừa", "Tọa độ cửa hàng — không phải đích giao"),
        "Order City": ("Cardinality rất cao", "3.597 thành phố — dễ gây overfit/sparse OHE"),
        "Order State": ("Cardinality rất cao", "1.089 bang/tỉnh — đã đại diện bởi Order Region"),
        "Order Country": ("Cardinality cao", "164 quốc gia — đã đại diện bởi Market & Order Region"),
        "Benefit per order": ("Đối soát kế toán", "Lợi nhuận sau đơn — loại thận trọng tránh hậu nghiệm"),
        "Order Profit Per Order": ("Đối soát kế toán", "Trùng Benefit per order — loại thận trọng"),
        "Order Item Profit Ratio": ("Đối soát kế toán", "Tỷ suất lợi nhuận sau đơn — loại thận trọng"),
        "Sales per customer": ("Dư thừa", "Trùng hệt Order Item Total (2.927 unique)"),
        "Category Id": ("ID dư thừa", "Mã số của Category Name"),
        "Product Category Id": ("ID dư thừa", "Trùng Category Id"),
        "Department Id": ("ID dư thừa", "Mã số của Department Name"),
        "Product Card Id": ("ID dư thừa", "Mã sản phẩm (118 unique)"),
        "Order Item Cardprod Id": ("ID dư thừa", "Trùng Product Card Id"),
        "Product Name": ("Chi tiết dòng SP", "118 tên SP — đã khái quát bởi n_categories & primary_department"),
        "Product Price": ("Dư thừa", "Trùng Order Item Product Price (75 unique)"),
        "Product Image": ("URL rác", "Đường dẫn ảnh http://... — không dùng cho bài toán bảng"),
    }
    if col in direct:
        return direct[col]
    return ("Khác", reg_map.get(col, {}).get("reason", "Kiểm tra thủ công"))


def build_chart_catalog() -> list[dict]:
    """21 biểu đồ theo ĐÚNG thứ tự xuất hiện trong reports/slides_GR02_DataCo.html."""
    return [
        {
            "num": 1, "slide_num": 4, "slide": "Slide 4 (Đặt vấn đề)",
            "file": "ch06_olist_vs_dataco.png",
            "title": "So sánh AP và mức vượt trội ΔAP giữa Olist cũ và DataCo mới",
            "subjects_short": "Đánh giá mô hình · Xác suất–Thống kê",
            "how": (
                "Biểu đồ cột đôi gồm 2 khung song song (2 subplots). Khung trái có trục hoành liệt kê 3 thước đo "
                "(Dummy AP, RF AP, MLP AP) và trục tung là giá trị Average Precision (0,0–1,0), so sánh cột xám "
                "(Olist cũ, tỷ lệ trễ 4,28%, n_test=14.469) với cột xanh ngọc (DataCo mới, tỷ lệ trễ 57,54%, n_test=9.435). "
                "Khung phải trừ trực tiếp AP của Dummy ra khỏi từng mô hình để vẽ ΔAP = AP(model) − AP(Dummy), có đường "
                "chuẩn ngang y = 0 để phân biệt học được tín hiệu thật (trên 0) hay thua ngẫu nhiên (dưới 0)."
            ),
            "findings": (
                "Trên Olist cũ, Dummy đạt AP=0,043, RF chỉ 0,047 (ΔAP = +0,0040) và MLP tụt xuống 0,040 (ΔAP = −0,0033 — "
                "thua cả đoán hằng số). Trên DataCo mới, dù nền cao hơn (Dummy=0,575), RF nhảy lên 0,856 (ΔAP = +0,2807), "
                "MLP đạt 0,845 (ΔAP = +0,2700) và LR đạt 0,839 (ΔAP = +0,2641). Mức cải thiện so với baseline tăng gấp ~70 lần."
            ),
            "theory": [
                ("Đánh giá mô hình (Model Evaluation)", "Nguyên tắc luôn so sánh với Dummy baseline theo đúng phân phối lớp trước khi kết luận mô hình tốt. AP của mô hình ngẫu nhiên/hằng số xấp xỉ tỷ lệ lớp dương π = P(y=1)."),
                ("Xác suất – Thống kê", "Chỉ số ΔAP đo độ tăng thông tin (information gain) của xác suất dự báo p(y=1|x) so với tiên nghiệm P(y=1); ΔAP ≤ 0 cho thấy đặc trưng tại t₀ thiếu tương quan với nhãn."),
                ("Khai thác dữ liệu (CRISP-DM)", "Kiểm chứng tính khả thi dữ liệu (Data Feasibility) — không ép mô hình phức tạp lên dữ liệu không chứa tín hiệu (Garbage In, Garbage Out)."),
            ],
            "qa": (
                "GV hỏi: 'Sao AP của DataCo cao hơn Olist, có phải do tỷ lệ trễ 57,5% cao hơn 4,3% nên dễ hơn không?' → "
                "Trả lời: 'Chính vì vậy nhóm mới vẽ khung phải ΔAP = AP − Dummy để khử ảnh hưởng của tỷ lệ lớp nền; kết quả ΔAP của RF tăng từ +0,0040 lên +0,2807 chứng minh tín hiệu học thật mạnh hơn ~70 lần.'"
            ),
        },
        {
            "num": 2, "slide_num": 5, "slide": "Slide 5 (Pipeline)",
            "file": "diag_pipeline_overview.png",
            "title": "Sơ đồ quy trình tổng thể (Pipeline GR02 trên DataCo Smart Supply Chain)",
            "subjects_short": "Kỹ thuật dữ liệu · MLOps · Chống rò rỉ",
            "how": (
                "Sơ đồ khối có hướng (Directed Acyclic Flowchart) đọc từ trên xuống dưới. Từ tệp gốc duy nhất "
                "DataCoSupplyChainDataset.csv (180.519 × 53), luồng đi qua bước kiểm toán nhất quán & gom Order Id "
                "(65.752 đơn) rồi tách làm 2 nhánh độc lập song song: nhánh trái tạo đặc trưng X chỉ tại t₀ = order_date "
                "(17 biến sạch), nhánh phải tạo nhãn hồi cứu y (loại 2.855 đơn hủy/gian lận còn 62.897 đơn). Hai nhánh "
                "nhập lại tại bước Temporal Split 70/15/15 khóa SHA256 (split_id=5fecbc70414ee4d77635), đi vào Train-only "
                "fit 4 mô hình → Validation chọn ngưỡng/Champion → Frozen Test độc lập và Dashboard Streamlit."
            ),
            "findings": (
                "Kiến trúc này đảm bảo mọi bước tiền xử lý (SimpleImputer, StandardScaler, OneHotEncoder) chỉ .fit() trên "
                "43.828 đơn Train, mọi chọn siêu tham số/ngưỡng chỉ dùng 9.242 đơn Validation, và 9.435 đơn Test được khóa "
                "nguyên vẹn chỉ chấm điểm đúng 1 lần cuối cùng."
            ),
            "theory": [
                ("Kỹ thuật dữ liệu (Data Engineering)", "Tư duy phân tách đơn vị quan sát (grain: order-item → order) và kiến trúc ETL tái lập (reproducible pipeline) có kiểm tra toàn vẹn bằng mã băm SHA256."),
                ("Học máy thực nghiệm (ML Best Practices)", "Nguyên lý chống rò rỉ dữ liệu thời gian (Temporal Data Leakage) và rò rỉ tiền xử lý (Preprocessing Leakage) bằng sklearn Pipeline."),
                ("Toán xác suất (Causal/Temporal Ordering)", "Tách rõ biến quan sát được tại thời điểm dự báo X(t₀) và biến kết quả tương lai y(t₁) với t₁ > t₀ để mô phỏng đúng phân phối suy luận thực tế."),
            ],
            "qa": (
                "GV hỏi: 'Tại sao phải tách hai nhánh X(t₀) và y rồi mới gộp lại?' → "
                "Trả lời: 'Để tạo ranh giới kiểm toán rõ ràng: mọi biến phát sinh sau lúc đặt đơn như Delivery Status hay days_real chỉ được chạm vào nhánh nhãn y hoặc kiểm tra maturity, tuyệt đối không lọt vào ma trận X.'"
            ),
        },
        {
            "num": 3, "slide_num": 6, "slide": "Slide 6 (Nhãn & Audit)",
            "file": "ch03_label_balance.png",
            "title": "Phân bố nhãn giao trễ trước và sau khi lọc hủy & gian lận",
            "subjects_short": "Xác suất–Thống kê · Tiền xử lý dữ liệu",
            "how": (
                "Biểu đồ cột đặt cạnh nhau (side-by-side bar chart) so sánh số lượng và tỷ lệ hai lớp nhãn: cột xanh lá "
                "là Đúng hạn (0) và cột đỏ là Trễ (1). Khung trái thống kê toàn bộ 65.752 đơn thô sau khi gom Order Id; "
                "khung phải thống kê 62.897 đơn hợp lệ sau khi loại 2.855 đơn mang trạng thái CANCELED (1.367) và "
                "SUSPECTED_FRAUD (1.488). Chú thích đỉnh cột ghi cả tần số tuyệt đối lẫn phần trăm."
            ),
            "findings": (
                "Trước lọc: 29.704 đơn nhãn 0 (45,2%) và 36.048 đơn nhãn 1 (54,8%). Sau khi loại 2.855 đơn bị gán nhầm "
                "nhãn 0 (vì hệ thống DataCo gắn Late_delivery_risk=0 cho mọi đơn Shipping canceled), số đơn nhãn 1 giữ "
                "nguyên 36.048 (tăng lên 57,3%) và nhãn 0 giảm còn 26.849 (42,7%). Đây là bài toán gần cân bằng, khác hẳn "
                "mất cân bằng cực đoan của Olist (4,3%)."
            ),
            "theory": [
                ("Xác suất – Thống kê", "Ước lượng phân phối tiên nghiệm Bernoulli(π) của biến ngẫu nhiên Y ∈ {0,1}; kiểm tra hiện tượng lệch nhãn (label noise / selection bias) khi nhóm đơn không giao vẫn bị mã hóa là 'không trễ'."),
                ("Khai thác dữ liệu & Tiền xử lý", "Làm sạch nhãn mục tiêu (Label Hygiene) — giữ 2.855 đơn hủy làm sai lệch nghĩa nghiệp vụ của xác suất P(trễ | đơn hợp lệ) và làm nhiễu hàm mất mát."),
                ("Lý thuyết thông tin", "Entropy Bernoulli H(Y) đạt xấp xỉ 0,985 bit khi π=0,573 (gần cực đại 1 bit), nên mỗi đơn mang lượng thông tin phân loại lớn hơn rất nhiều so với Olist (π=0,043 → H≈0,255 bit)."),
            ],
            "qa": (
                "GV hỏi: 'Loại 2.855 đơn có làm mất mẫu quan trọng không?' → "
                "Trả lời: 'Không, vì cả 1.367 đơn CANCELED và 1.488 đơn SUSPECTED_FRAUD đều có Delivery Status là Shipping canceled nhưng bị gán nhầm Late_delivery_risk=0; loại chúng là bắt buộc để nhãn phản ánh đúng giao trễ thực tế.'"
            ),
        },
        {
            "num": 4, "slide_num": 7, "slide": "Slide 7 (Phát hiện SLA)",
            "file": "ch03_sla_cutoff.png",
            "title": "Tỷ lệ giao trễ theo Shipping Mode và mốc giờ đặt đơn (12:00)",
            "subjects_short": "Xác suất có điều kiện · EDA · Toán ML",
            "how": (
                "Biểu đồ cột nhóm (grouped bar chart). Trục X là 4 gói vận chuyển (First Class, Second Class, Same Day, "
                "Standard Class). Mỗi gói có 2 cột đặt sát nhau: cột xanh dương biểu diễn đơn đặt buổi Sáng (00:00–11:59), "
                "cột đỏ biểu diễn đơn đặt Chiều/Tối (12:00–23:59). Trục Y là tỷ lệ giao trễ có điều kiện "
                "P(Y=1 | Shipping Mode, Khung giờ) chuẩn hóa trong [0; 1,0]."
            ),
            "findings": (
                "Phát lộ quy luật SLA ẩn trong DataCo: (1) First Class (9.602 đơn, hẹn 1 ngày, thực tế luôn 2 ngày) → "
                "100,0% trễ cả sáng lẫn chiều; (2) Second Class (12.256 đơn, hẹn 2, thực tế đều 2–6 ngày) → 80,0% sáng và "
                "80,0% chiều; (3) Standard Class (37.632 đơn, hẹn 4, thực tế đều 2–6 ngày) → 39,6% sáng và 40,1% chiều; "
                "(4) Same Day (3.407 đơn, hẹn 0) → 0,0% trễ buổi sáng (1.759 đơn giao 0 ngày) nhưng vọt lên 100,0% trễ "
                "buổi chiều (1.648 đơn giao 1 ngày)!"
            ),
            "theory": [
                ("Xác suất – Thống kê", "Phân tích bảng chéo & xác suất có điều kiện P(Y=1 | X₁, X₂). Quy luật Same Day chứng minh biến X₁ (mode) và X₂ (afternoon) KHÔNG độc lập có điều kiện đối với nhãn Y (tồn tại tương tác bậc 2 mạnh)."),
                ("Toán cho máy học (Linear vs Non-linear)", "Chứng minh trực quan tính không tách tuyến tính (non-additive / non-linear interaction): mô hình cộng tính z = w₁x₁ + w₂x₂ + b buộc phải gán cùng 1 mức phạt giờ chiều cho cả 4 gói, không thể chỉ bật phạt cho riêng Same Day."),
                ("Khai thác dữ liệu (EDA)", "Đây là ví dụ điển hình của EDA mang lại 'domain discovery' — giải thích được trước vì sao RF/MLP vượt LR thuần và đặt nền móng cho phép tính giới hạn Bayes sau đó."),
            ],
            "qa": (
                "GV hỏi: 'Sao First Class lại trễ 100% và Same Day tách đôi đúng 0%–100%?' → "
                "Trả lời: 'Đó là quy luật sinh dữ liệu gốc của DataCo (scheduled 1 ngày nhưng real luôn 2 ngày ở First Class; cutoff 12:00 ở Same Day), và nhóm đã phát hiện minh bạch thay vì giả vờ không biết hoặc thêm cột rò rỉ.'"
            ),
        },
        {
            "num": 5, "slide_num": 7, "slide": "Slide 7 (Phát hiện SLA)",
            "file": "ch03_order_hour.png",
            "title": "Biến thiên tỷ lệ giao trễ theo giờ đặt đơn (bước nhảy tại 12:00)",
            "subjects_short": "Giải tích (Hàm bậc thang) · EDA",
            "how": (
                "Biểu đồ đường (line chart có marker tròn) với trục X là 24 giờ trong ngày (order_hour = 0, 1, …, 23) và "
                "trục Y là tỷ lệ giao trễ trung bình toàn cục (%) trên 62.897 đơn hợp lệ. Đường dọc nét đứt màu đỏ đánh "
                "dấu mốc 12:00 trưa — nơi phát sinh ngưỡng cắt vận hành (cutoff) của gói Same Day."
            ),
            "findings": (
                "Trong khung 00h–11h, tỷ lệ trễ dao động ổn định quanh ~53%–55% (thấp nhất 06h: 52,73%). Đúng tại 12:00, "
                "tỷ lệ vọt lên 62,28% (+8,54 điểm % so với 11h là 53,74%!), rồi duy trì vùng ~58%–61% suốt 12h–23h. "
                "Mức tăng ~5,5 điểm % toàn cục đến gần như hoàn toàn từ nhóm Same Day (~5,4% số đơn) chuyển từ 0% → 100%."
            ),
            "theory": [
                ("Giải tích / Hàm số", "Mô tả hành vi gián đoạn dạng hàm bước (step function / Heaviside function) H(t − 12), hoàn toàn khác xu hướng tuyến tính đơn điệu β·order_hour mà Logistic Regression thuần giả định."),
                ("Thống kê (Marginal vs Conditional)", "Cho thấy hiệu ứng biên (marginal effect) chỉ +5–6% dù hiệu ứng có điều kiện (conditional effect) trong Same Day là +100% — liên hệ trực tiếp nghịch lý tổng hợp dữ liệu (averaging dilution)."),
                ("Kỹ thuật đặc trưng (Feature Engineering)", "Gợi ý trực tiếp việc tạo biến nhị phân is_afternoon = 1[hour ≥ 12] và số hạng tương tác mode × is_afternoon (được kiểm chứng ở Ablation Hình 16)."),
            ],
            "qa": (
                "GV hỏi: 'Nếu đưa order_hour vào hồi quy tuyến tính thì có bắt được bước nhảy này không?' → "
                "Trả lời: 'Không trọn vẹn, vì β·order_hour chỉ tạo đường thẳng dốc đều; phải có cây quyết định (RF), tầng ẩn ReLU (MLP), hoặc biến tương tác mode×is_afternoon thì mới cắt đúng tại mốc 12:00.'"
            ),
        },
        {
            "num": 6, "slide_num": 8, "slide": "Slide 8 (Xu hướng thời gian)",
            "file": "ch03_monthly.png",
            "title": "Số đơn hàng và tỷ lệ giao trễ theo tháng (DataCo 01/2015–01/2018)",
            "subjects_short": "Chuỗi thời gian · Tính dừng (Stationarity)",
            "how": (
                "Biểu đồ kết hợp hai trục tung (dual-axis combo chart). Trục X là 37 tháng liên tiếp từ 2015-01 đến "
                "2018-01. Cột xanh nhạt bám trục Y trái thể hiện sản lượng đơn hàng/tháng; đường đỏ có điểm tròn bám trục "
                "Y phải (phóng vào dải 40%–75%) thể hiện tỷ lệ giao trễ/tháng (%)."
            ),
            "findings": (
                "Từ 01/2015 đến 09/2017, sản lượng rất đều quanh ~1.500–1.730 đơn/tháng; riêng 4 tháng cuối (10/2017–01/2018) "
                "tăng vọt lên ~1.956–2.037 đơn/tháng (tập trung ở tập Test). Tuy sản lượng tăng, tỷ lệ giao trễ cực kỳ ổn "
                "định quanh 55,0%–59,9% (không có xu thế tăng/giảm dài hạn hay mùa vụ rõ rệt)."
            ),
            "theory": [
                ("Xác suất – Chuỗi thời gian", "Kiểm tra trực quan tính dừng về trung bình (mean stationarity) của nhãn Y theo thời gian — khác biệt hoàn toàn với khái niệm dịch chuyển hiệp biến (covariate shift) ở biến X."),
                ("Học máy thực nghiệm (Concept Drift)", "Vì P(Y=1 | t) ổn định quanh 57,3%, ta bác bỏ nguy cơ concept drift mạnh ở tỷ lệ nền; mô hình học trên 2015–2017 vẫn có giá trị dự báo sang cuối 2017–đầu 2018."),
                ("Thống kê mô tả", "Lưu ý khi đọc biểu đồ 2 trục Y: cần ghi nhớ thang đo trục phải cắt từ 40%–75% để thấy dao động nhỏ ±2%, không ngộ nhận thành biến động mạnh."),
            ],
            "qa": (
                "GV hỏi: 'Sản lượng cuối 2017 tăng vọt lên >2.000 đơn/tháng có làm lệch tỷ lệ trễ của tập Test không?' → "
                "Trả lời: 'Không, đường đỏ vẫn phẳng quanh 56,3%–58,7% nên tỷ lệ trễ tập Test (57,54%) khớp rất sát Train (57,29%) và Validation (56,77%).'"
            ),
        },
        {
            "num": 7, "slide_num": 8, "slide": "Slide 8 (Khu vực)",
            "file": "ch03_order_region.png",
            "title": "Tỷ lệ giao trễ giữa 23 khu vực giao hàng (Order Region)",
            "subjects_short": "EDA · Thống kê suy diễn · Phương sai nhóm",
            "how": (
                "Biểu đồ cột ngang sắp xếp giảm dần (sorted horizontal bar chart) cho cả 23 khu vực đích. Trục Y liệt kê "
                "tên khu vực (từ Central Africa cao nhất đến Canada thấp nhất); trục X phóng vào khoảng 45%–65% để nhìn rõ "
                "chênh lệch. Đường dọc nét đứt màu đỏ đánh dấu trung bình toàn cục 57,31%."
            ),
            "findings": (
                "Tỷ lệ trễ chỉ dao động hẹp quanh trung bình 57,3%: cao nhất Central Africa (60,04%, n=533), thấp nhất "
                "Canada (52,58%, n=291); các khu vực lớn như Western Europe (58,40%, n=9.563) hay Central America (57,28%, "
                "n=9.001) nằm sát đường trung bình. Điều này báo hiệu sớm yếu tố địa lý chỉ có sức mạnh dự báo rất nhỏ."
            ),
            "theory": [
                ("Xác suất – Thống kê (Cỡ mẫu & Phương sai)", "Các vùng đứng đầu/cuối (Central Africa n=533, Canada n=291) có cỡ mẫu nhỏ nên sai số chuẩn SE = √[p(1−p)/n] ≈ 2,1–2,9%, dễ dao động ngẫu nhiên hơn vùng lớn (Western Europe n=9.563, SE≈0,5%)."),
                ("Toán cho máy học (Regularization)", "Lý giải vì sao cần chuẩn hóa L2 (Ridge) cho Logistic Regression khi One-Hot Encode 23 vùng: tránh gán trọng số quá lớn cho các vùng ít mẫu (shrinkage về 0)."),
                ("Khai thác dữ liệu (EDA)", "Tránh bẫy 'phóng đại trục X' — nhìn thoáng tưởng Canada khác hẳn Central Africa, nhưng biên độ chỉ ±3–4% so với 0%→100% của biến Shipping Mode."),
            ],
            "qa": (
                "GV hỏi: 'Tại sao không đưa thêm Order City (3.597 thành phố) hay Order Country (164 nước) vào mô hình?' → "
                "Trả lời: 'Ngay ở cấp 23 vùng tín hiệu đã rất yếu (dao động ±3% quanh trung bình, vùng cực biên lại ít mẫu); đưa 3.597 thành phố chỉ làm nổ số chiều OHE và gây overfitting nghiêm trọng.'"
            ),
        },
        {
            "num": 8, "slide_num": 9, "slide": "Slide 9 (Temporal Split)",
            "file": "diag_temporal_split_flow.png",
            "title": "Sơ đồ chia tập theo thời gian (Temporal Split) & kiểm soát Label Maturity",
            "subjects_short": "Kỹ thuật dữ liệu · Thống kê · Chống Leakage",
            "how": (
                "Sơ đồ luồng ngang (left-to-right flow diagram). Bắt đầu từ 62.897 đơn hợp lệ → sắp xếp tăng dần theo "
                "order_date và chia 70%/15%/15% tại 2 mốc cắt (Cutoff 1: 16/03/2017; Cutoff 2: 05/09/2017) → tách làm 3 "
                "nhánh lọc độ trưởng thành nhãn (Label Maturity): Train loại 199 đơn chưa giao xong trước Cutoff 1 còn "
                "43.828 đơn; Val loại 193 đơn chưa giao trước Cutoff 2 còn 9.242 đơn; Frozen Test giữ nguyên 9.435 đơn."
            ),
            "findings": (
                "Tổng cộng 62.505 đơn được sử dụng (loại 392 đơn chưa trưởng thành để tránh rò rỉ tương lai tại ranh giới "
                "cắt). Toàn bộ bản chia được khóa bằng split_id = 5fecbc70414ee4d77635 và mã băm SHA256 để 4 mô hình so sánh "
                "công bằng tuyệt đối trên cùng từng dòng dữ liệu."
            ),
            "theory": [
                ("Kỹ thuật dữ liệu (Point-in-Time Correctness)", "Kiểm soát Label Maturity (Right-Censoring): ngoài đời thực, tại ngày Cutoff 1 ta không thể biết nhãn của các đơn đặt ngày 14–16/03 nhưng chưa giao xong sau 16/03."),
                ("Học máy (Out-of-Time Validation)", "Thay thế K-Fold ngẫu nhiên vì random split cho phép mô hình 'nhìn trước tương lai', đánh giá quá lạc quan khi áp dụng vào triển khai thực tế."),
                ("Tái lập khoa học (Reproducibility)", "Khóa split_manifest.csv bằng SHA256 tuân theo chuẩn kiểm chứng thực nghiệm, ngăn thay đổi tập Test ngầm giữa các lần chạy."),
            ],
            "qa": (
                "GV hỏi: 'Label Maturity là gì và tại sao Test không lọc?' → "
                "Trả lời: 'Tại mốc cắt Train→Val, những đơn đã đặt trước Cutoff 1 nhưng giao xong sau Cutoff 1 là chưa biết nhãn tại thời điểm huấn luyện nên phải loại khỏi Train (199 đơn); tương tự Val (193 đơn); còn Test là tập cuối đã hoàn tất toàn bộ để chấm điểm khách quan.'"
            ),
        },
        {
            "num": 9, "slide_num": 9, "slide": "Slide 9 (Temporal Split)",
            "file": "temporal_split.png",
            "title": "Phân bố Train / Validation / Frozen Test theo thời gian",
            "subjects_short": "Chuỗi thời gian · Covariate / Distribution Shift",
            "how": (
                "Biểu đồ cột xếp chồng theo tháng (stacked monthly histogram). Trục X là dòng thời gian 01/2015–01/2018; "
                "trục Y là số đơn hàng hợp lệ/tháng sau khi áp dụng Label Maturity. Ba màu tách biệt: xanh dương = Train "
                "(43.828 đơn | 57,3% trễ), vàng cam = Validation (9.242 đơn | 56,8% trễ), đỏ = Frozen Test (9.435 đơn | "
                "57,5% trễ). Hai đường dọc nét đứt đen là 2 mốc Cutoff thời gian."
            ),
            "findings": (
                "Tháng 03/2017 và 09/2017 có hai màu giao nhau vì cắt theo chính xác timestamp order_date (không cắt thô "
                "theo tháng). Đáng chú ý nhất là hiện tượng Distribution Shift thật trong DataCo: Train có đủ 5 thị trường, "
                "Validation chỉ còn 2 thị trường (Europe, LATAM), còn Frozen Test chỉ còn Europe & Pacific Asia kèm 5 ngành "
                "hàng MỚI chưa từng xuất hiện ở Train (4.548 đơn = 48,2% Test!)."
            ),
            "theory": [
                ("Thống kê & Lý thuyết Học (Distribution Shift)", "Minh họa Covariate Shift P_train(X) ≠ P_test(X) nhưng Conditional ổn định P_train(Y|X) ≈ P_test(Y|X) — điều kiện vàng để đánh giá khả năng tổng quát hóa thật."),
                ("Kỹ thuật dữ liệu (OHE unseen categories)", "Kiểm chứng bắt buộc tham số handle_unknown='ignore' của OneHotEncoder; nếu không xử lý, pipeline sẽ bị crash khi gặp 5 ngành hàng mới ở Test."),
                ("Thiết kế thực nghiệm", "Tỷ lệ 70/15/15 vừa đủ dữ liệu cho mô hình học (~44k đơn) vừa đảm bảo cỡ mẫu Test lớn (n=9.435 → sai số chuẩn xác suất < 0,51%)."),
            ],
            "qa": (
                "GV hỏi: 'Tháng 03/2017 bị tụt thấp hơn bình thường là do thiếu dữ liệu?' → "
                "Trả lời: 'Không, cột thấp đi đúng 199 đơn bị loại do chưa trưởng thành nhãn (Label Maturity) tại Cutoff 1; đây chính là bằng chứng trực quan pipeline chống rò rỉ biên thời gian đang hoạt động.'"
            ),
        },
        {
            "num": 10, "slide_num": 10, "slide": "Slide 10 (Toán & Kiến trúc)",
            "file": "diag_model_architectures.png",
            "title": "So sánh cấu trúc 4 mô hình dùng chung split_id & 17 đặc trưng sạch",
            "subjects_short": "Toán cho máy học · Machine Learning · Deep Learning",
            "how": (
                "Sơ đồ 4 thẻ đặt ngang song song theo độ phức tạp mô hình tăng dần từ trái sang phải: (1) Dummy (Prior) — "
                "mô hình hằng số đối chứng; (2) Logistic Regression (L2) — mô hình tuyến tính tổng quát; (3) Random Forest* "
                "(Champion) — tập hợp 250 cây quyết định Bootstrap; (4) MLP Neural Net — mạng nơ-ron đa tầng (Deep Learning "
                "dạng bảng). Mỗi thẻ ghi rõ kiến trúc, siêu tham số tối ưu từ Validation và ưu điểm cốt lõi."
            ),
            "findings": (
                "Cả 4 mô hình đại diện 4 họ thuật toán kinh điển, cùng nhận 17 đặc trưng sạch → mở rộng thành 56 cột số hóa "
                "(11 numeric + 45 one-hot sau khi fit Train-only) và chấm trên cùng 9.435 đơn Frozen Test. RF được gắn sao (*) "
                "làm Champion nhờ đạt AP Validation cao nhất (0,8566)."
            ),
            "theory": [
                ("Xác suất (Dummy Baseline)", "Ước lượng hợp lý cực đại (MLE) không điều kiện: p̂(x) = π_Train = 0,5729. Tạo mốc dưới để đo AUC=0,5000 và MCC=0."),
                ("Tối ưu hóa lồi (Logistic Regression)", "Tối thiểu hóa hàm mất mát Binary Cross-Entropy có phạt L2: min_w [−∑(y log σ(z)+(1−y)log(1−σ(z))) + (1/2C)||w||²₂], giải bằng thuật toán giả-Newton L-BFGS; do hàm lồi chặt nên đảm bảo nghiệm toàn cục duy nhất."),
                ("Ensemble & Lý thuyết thông tin (RF)", "Bagging 250 cây giảm phương sai (Var ≈ σ²/B + ρσ²), chọn ngưỡng chia giảm mạnh độ hỗn tạp Gini G = 1 − ∑p_k². Tự bắt tương tác bậc cao như mode × hour mà không cần khai báo thủ công."),
                ("Giải tích ma trận & Deep Learning (MLP)", "Lan truyền tiến z = ReLU(W₁x+b₁), ŷ = σ(W₂z+b₂), tối ưu hóa phi lồi bằng Adam + backpropagation + regularization L2 (α=0,001) + early stopping."),
            ],
            "qa": (
                "GV hỏi: 'Vì sao chọn đúng 4 mô hình này thay vì thử thêm XGBoost/LightGBM?' → "
                "Trả lời: '4 mô hình đã bao quát đủ 4 bậc học thuật từ baseline hằng số → tuyến tính lồi (LR) → cây ensemble (RF) → mạng nơ-ron (MLP) và RF đã chạm sát giới hạn Bayes (0,7735 vs 0,7747), nên thêm boosting khó vượt xa thêm được mà chỉ tăng chi phí.'"
            ),
        },
        {
            "num": 11, "slide_num": 11, "slide": "Slide 11 (Hội tụ MLP)",
            "file": "mlp_training_loss.png",
            "title": "Đường cong hội tụ quá trình huấn luyện MLP (34 epochs, Early Stopping)",
            "subjects_short": "Giải tích/Tối ưu hóa · Deep Learning",
            "how": (
                "Biểu đồ đường hai trục Y (dual-axis learning curve). Trục X là số epoch huấn luyện (1 → 34). Đường đỏ "
                "liền nét bám trục Y trái thể hiện hàm mất mát Log-Loss (Cross-Entropy + phạt L2) trên tập Train nội bộ. "
                "Đường xanh dương nét đứt bám trục Y phải thể hiện Internal Validation Accuracy (tách ngẫu nhiên 10% nội bộ "
                "từ Train của scikit-learn MLPClassifier)."
            ),
            "findings": (
                "Loss giảm rất nhanh ở 5 epoch đầu (0,624 → 0,529), sau đó giảm mượt và tiệm cận 0,497 ở epoch 34. Trong "
                "khi đó, Accuracy nội bộ bật mạnh từ 0,675 → ~0,710, đạt đỉnh 0,7141 ở epoch 23 rồi bắt đầu dao động/giảm "
                "về 0,7043 ở epoch 34 → cơ chế Early Stopping (n_iter_no_change=10) tự động dừng huấn luyện và khôi phục "
                "trọng số tốt nhất!"
            ),
            "theory": [
                ("Giải tích / Tối ưu hóa (Gradient Descent & Adam)", "Đường loss giảm trơn tru chứng minh learning rate phù hợp (không bị phân kỳ dao động do η quá lớn, cũng không kẹt phẳng do η quá nhỏ)."),
                ("Deep Learning (Bias–Variance & Overfitting)", "Sau epoch 23, Train Loss vẫn giảm tiếp nhưng Internal Val Accuracy đi ngang/hạ — dấu hiệu kinh điển của bắt đầu overfitting; Early Stopping đóng vai trò regularization ngầm hiệu quả."),
                ("Hàm mục tiêu (Objective Function)", "Lưu ý Train Loss dùng Cross-Entropy trơn khả vi, còn đường theo dõi nội bộ của sklearn là Accuracy rời rạc nên có răng cưa nhẹ (step noise)."),
            ],
            "qa": (
                "GV hỏi: 'Sao không train MLP 200 epochs để loss thấp hơn nữa?' → "
                "Trả lời: 'Epoch 23 đã đạt đỉnh validation nội bộ 0,7141, càng kéo dài Train Loss giảm thêm chỉ là học nhiễu ngẫu nhiên của gói Standard/Second Class; early stopping giúp giữ khả năng tổng quát hóa tốt nhất.'"
            ),
        },
        {
            "num": 12, "slide_num": 12, "slide": "Slide 12 (Bẫy ngưỡng F1)",
            "file": "ch06_threshold_sweep_val.png",
            "title": "Quét ngưỡng τ trên Validation: 'Bẫy ngưỡng F1' vs Ngưỡng tối ưu MCC",
            "subjects_short": "Lý thuyết quyết định Bayes · Đại số ma trận nhầm lẫn",
            "how": (
                "Biểu đồ 2 khung song song: trái là Random Forest, phải là Logistic Regression. Trục X là ngưỡng phân loại "
                "τ quét từ 0,10 đến 0,90 trên tập Validation (n=9.242). Trục Y (0–1,0) vẽ 4 chỉ số phụ thuộc ngưỡng: "
                "F1-score (xanh dương liền), MCC (đỏ liền), Balanced Accuracy (xanh ngọc liền), Specificity/TNR (vàng cam "
                "nét đứt). Hai đường dọc chấm là τ_F1 (xanh) và τ_MCC (đỏ)."
            ),
            "findings": (
                "Do lớp dương chiếm 56,8%, nếu mô hình đoán TẤT CẢ là 1 (τ rất thấp), Recall=100% và Precision=56,8% → "
                "F1 tự động đạt 0,7243 dù không hề có ích! Vì thế lưới tối ưu F1 bị kéo sụp xuống τ_F1=0,10 (LR) và 0,25 "
                "(RF), làm Specificity ≈ 0%–6% và MCC ≈ 0–0,19. Ngược lại, MCC đạt đỉnh phẳng ổn định quanh τ_MCC=0,55 (RF: "
                "MCC=0,5091, Spec≈90%) và τ_MCC=0,50 (LR: MCC=0,4764)."
            ),
            "theory": [
                ("Đánh giá mô hình (F1 vs MCC)", "Công thức F1 = 2TP / (2TP+FP+FN) BỎ QUA hoàn toàn ô TN (True Negative), nên dễ bị đánh lừa khi lớp dương lớn. Ngược lại, MCC = (TP·TN−FP·FN)/√[(TP+FP)(TP+FN)(TN+FP)(TN+FN)] là hệ số tương quan Phi đối xứng dùng cả 4 ô."),
                ("Lý thuyết quyết định (Cost-sensitive Thresholding)", "Ngưỡng xác suất τ điều chỉnh trực tiếp sự đánh đổi giữa báo động nhầm (FP) và bỏ sót (FN). Với bài toán gần cân bằng và chi phí hai lỗi xấp xỉ nhau, ngưỡng Bayes tối ưu nằm quanh 0,50–0,55."),
                ("Thực nghiệm chuẩn mực", "Toàn bộ việc quét ngưỡng diễn ra trên Validation — tuyệt đối không được nhìn Test để chọn ngưỡng đẹp."),
            ],
            "qa": (
                "GV hỏi: 'Tại sao không giữ ngưỡng mặc định τ=0,50 hoặc tối ưu F1 như nhiều đồ án khác?' → "
                "Trả lời: 'Với dữ liệu 57% lớp dương, tối ưu F1 đẩy ngưỡng về 0,10–0,25 khiến mô hình báo động nhầm tới 3.793–4.006 đơn; tối ưu MCC trên Validation mới đưa ngưỡng về 0,50–0,55 cân bằng cả 2 lớp và giảm ~90% báo động giả.'"
            ),
        },
        {
            "num": 13, "slide_num": 13, "slide": "Slide 13 (ROC & PR)",
            "file": "roc_pr_curves_test.png",
            "title": "Đường cong ROC và Precision–Recall đối chiếu Bayes Limit (Frozen Test)",
            "subjects_short": "Xác suất–Thống kê · Lý thuyết xếp hạng · Bayes",
            "how": (
                "Biểu đồ gồm 2 khung trên cùng tập Frozen Test (n=9.435), so sánh 4 mô hình với đường chấm đen Bayes Limit "
                "(dựa trên bảng xác suất P(Y=1 | shipping_mode, afternoon) học từ Train). Khung trái là đường ROC: trục X = "
                "FPR = FP/(FP+TN), trục Y = TPR/Recall = TP/(TP+FN); đường chéo xám là ngẫu nhiên (AUC=0,500). Khung phải "
                "là đường Precision–Recall (PR): trục X = Recall, trục Y = Precision (phóng dải 0,50–1,00)."
            ),
            "findings": (
                "ROC-AUC: RF đạt 0,774 [KTC 95%: 0,764–0,783], sát nút Bayes Limit 0,775 (chỉ cách 0,0012!), vượt MLP "
                "(0,763), LR (0,749) và Dummy (0,500). Đường PR của cả 3 mô hình nằm ngang ở Precision=1,00 cho đến Recall "
                "≈ 0,27–0,30 (chính là nhóm First Class + Same Day chiều!). Lưu ý tinh tế: điểm AP bậc thang của Bayes "
                "(0,825) bị phạt toán học do đồng hạng rời rạc (ties) ở đúng 8 mức xác suất, trong khi đường PR đen vẫn "
                "bao trên cùng!"
            ),
            "theory": [
                ("Xác suất (Diễn giải AUC)", "ROC-AUC = P(S(X⁺) > S(X⁻)): xác suất mô hình xếp 1 đơn trễ ngẫu nhiên có điểm rủi ro cao hơn 1 đơn đúng hạn ngẫu nhiên (tương đương thống kê Mann–Whitney U)."),
                ("Lý thuyết quyết định Bayes", "Theo bổ đề Neyman–Pearson, tỉ số hợp lý P(Y=1|x)/P(Y=0|x) tối ưu hóa đồng thời mọi cặp (FPR, TPR), tạo thành bao lồi trên cùng (Bayes Optimal ROC Frontier) mà không mô hình hợp lệ nào vượt bền vững."),
                ("Phân tích số (Step-AP Tie Effect)", "average_precision_score tính AP = ∑(R_n − R_{n−1})P_n trên điểm rời rạc nên khi nhiều mẫu đồng điểm ở biên, AP rời rạc phạt thấp hơn diện tích hình thang (PR-AUC thực tế của Bayes cao nhất)."),
            ],
            "qa": (
                "GV hỏi: 'Sao RF có AP=0,856 lại nhìn cao hơn con số AP=0,825 của Bayes Limit?' → "
                "Trả lời: 'Nhìn trên đồ thị, đường chấm đen Bayes vẫn nằm cao hơn ở mọi mức Recall; con số 0,825 thấp hơn chỉ là hệ quả toán học của công thức AP bậc thang phạt điểm đồng hạng (ties) khi Bayes chỉ có 8 mức xác suất rời rạc.'"
            ),
        },
        {
            "num": 14, "slide_num": 14, "slide": "Slide 14 (Calibration)",
            "file": "calibration_curve_test.png",
            "title": "Đường cong hiệu chuẩn xác suất (Reliability Diagram — Frozen Test)",
            "subjects_short": "Xác suất–Thống kê · Proper Scoring Rules",
            "how": (
                "Biểu đồ hiệu chuẩn 10 khoảng đều (10 uniform bins trên [0; 1]). Với mỗi bin B_m, trục X vẽ xác suất dự "
                "đoán trung bình conf(B_m) và trục Y vẽ tỷ lệ giao trễ thực tế acc(B_m). Đường đen nét đứt y = x là hiệu "
                "chuẩn hoàn hảo (nói 80% thì thực tế đúng 80%). Độ lệch trung bình có trọng số theo cỡ bin chính là chỉ số "
                "ECE = ∑(|B_m|/N)·|acc(B_m) − conf(B_m)|."
            ),
            "findings": (
                "Logistic Regression bám đường y = x sát nhất (ECE = 0,0175 — lệch trung bình chỉ 1,75%!), dù Brier hơi cao "
                "hơn (0,1885). Random Forest có Brier tốt nhất (0,1783) và Log-Loss tốt nhất (0,5183), nhưng đường xanh lá "
                "hơi cong chữ S (dự đoán 0,16 thực tế 0,00; dự đoán 0,97 thực tế 1,00 → ECE=0,0446). MLP hơi kém nhất ở "
                "nhóm giữa (Brier=0,1873, ECE=0,0514)."
            ),
            "theory": [
                ("Lý thuyết xác suất (Proper Scoring Rules)", "Log-Loss và Brier Score BS = (1/N)∑(p_i − y_i)² là các quy tắc chấm điểm chuẩn nghiêm ngặt — đạt cực tiểu duy nhất khi p_i = P(Y=1|x_i) thật."),
                ("Phân rã Murphy của Brier Score", "Brier = Reliability (độ lệch hiệu chuẩn) − Resolution (độ sắc nét phân tách nhóm) + Uncertainty (độ bất định vốn có π(1−π)). Điều này giải thích tại sao RF có ECE kém hơn LR nhưng Brier vẫn tốt hơn (Resolution của RF cao hơn nhiều!)."),
                ("Machine Learning (RF averaging bias)", "Random Forest lấy trung bình 250 cây nên thường kéo xác suất cực trị (0 và 1) hơi hướng về giữa — có thể khắc phục nếu cần bằng Platt Scaling / Isotonic Calibration trên Validation."),
            ],
            "qa": (
                "GV hỏi: 'LR có ECE tốt hơn RF (0,018 vs 0,045) sao nhóm vẫn chọn RF làm Champion?' → "
                "Trả lời: 'Vì Brier Score đo tổng hợp cả độ hiệu chuẩn lẫn độ phân tách (Resolution), RF vượt hẳn ở Brier (0,1783 vs 0,1885), Log-Loss (0,5183 vs 0,5384), AP (0,856 vs 0,839) và ROC-AUC (0,774 vs 0,749).'"
            ),
        },
        {
            "num": 15, "slide_num": 14, "slide": "Slide 14 (So sánh mô hình)",
            "file": "model_comparison_test.png",
            "title": "So sánh tổng hợp 6 chỉ số của 4 mô hình trên Frozen Test (tại ngưỡng τ_F1)",
            "subjects_short": "Đánh giá mô hình · Trade-off Precision/Recall/MCC",
            "how": (
                "Biểu đồ cột nhóm (grouped bar chart) so sánh 4 mô hình theo 4 màu chuẩn (Dummy xám, LR xanh dương, RF "
                "xanh ngọc, MLP đỏ) trên 6 thước đo: ROC-AUC, AP, Accuracy, Balanced Acc, F1-score và MCC (trục Y: 0–1,0). "
                "LƯU Ý QUAN TRỌNG KHI THUYẾT TRÌNH: hình này xuất tự động từ pipeline gốc dùng ngưỡng chốt từ Validation "
                "theo F1 (τ_F1: Dummy/LR=0,10, RF=0,25, MLP=0,30) — khác với bảng khuyến nghị vận hành τ_MCC!"
            ),
            "findings": (
                "Hai thước đo không phụ thuộc ngưỡng (ROC-AUC, AP) khẳng định rõ RF dẫn đầu (0,774 / 0,856). Ngược lại, "
                "4 cột phải ở τ_F1 phơi bày trực quan 'Bẫy ngưỡng F1': dù cả 4 mô hình đều có F1 ≈ 0,73–0,74 rất 'đẹp', "
                "thì Dummy/LR có MCC = 0,00 và Balanced Acc = 0,50; RF/MLP chỉ đạt MCC ≈ 0,17–0,18. Khi chuyển sang ngưỡng "
                "vận hành khuyến nghị τ_MCC = 0,55, RF tăng vọt lên Accuracy=0,7238, Balanced Acc=0,7477, Precision=0,8948 "
                "và MCC=0,5047!"
            ),
            "theory": [
                ("Đánh giá mô hình (Threshold-free vs Threshold-dependent)", "Không bao giờ dùng F1 đơn lẻ hay Accuracy đơn lẻ để kết luận mô hình tốt — phải tách biệt năng lực xếp hạng (AUC, AP) và năng lực quyết định nhị phân tại 1 ngưỡng cụ thể (Precision, Recall, MCC)."),
                ("Toán ma trận nhầm lẫn", "Balanced Accuracy = (TPR + TNR)/2 = 0,50 khi đoán toàn bộ 1 (vì TPR=1, TNR=0). MCC giảm thẳng về 0 trong trường hợp suy biến đó."),
                ("Tính trung thực báo cáo", "Hiểu đúng hình đang vẽ ngưỡng nào (τ_F1) giúp nhóm giải thích rành mạch nếu giảng viên chỉ vào cột MCC ≈ 0,18 trên slide và hỏi 'sao số này khác bảng MCC = 0,505?'."),
            ],
            "qa": (
                "GV hỏi: 'Sao trên biểu đồ cột này MCC của RF chỉ khoảng 0,18 mà bảng bên cạnh lại ghi 0,505?' → "
                "Trả lời: 'Vì biểu đồ cột này được xuất tại ngưỡng τ_F1=0,25 để minh họa bẫy ngưỡng F1 (gây 3.793 báo động giả); còn bảng bên cạnh là tại ngưỡng vận hành khuyến nghị τ_MCC=0,55 giúp MCC tăng lên 0,5047 và giảm báo động giả còn 376 đơn.'"
            ),
        },
        {
            "num": 16, "slide_num": 15, "slide": "Slide 15 (Ablation & Bayes)",
            "file": "ch06_ablation_and_bayes.png",
            "title": "Kiểm chứng bản chất tín hiệu: Ablation Study & Giới hạn Bayes (Frozen Test)",
            "subjects_short": "Thiết kế thực nghiệm · Lý thuyết Bayes · Chống Leakage",
            "how": (
                "Biểu đồ cột ngang hàng 2 khung trên cùng 8 cấu hình xếp từ yếu đến mạnh: Dummy (Prior), RF (bỏ mode), "
                "LR (bỏ mode), LR thuần (17 biến), MLP (17 biến), RF* (17 biến), LR+tương tác (mode×giờ), và Bayes Limit. "
                "Khung trái đo ROC-AUC (dải 0,43–0,85, có đường đứt 0,50); khung phải đo MCC tại ngưỡng cố định τ=0,50 "
                "(dải −0,05 đến 0,60)."
            ),
            "findings": (
                "Hai bằng chứng thép: (1) BỎ duy nhất cột shipping_mode → cả RF lẫn LR rơi thẳng về ROC-AUC=0,523 và "
                "MCC ≈ 0 (−0,006 và +0,012) → khẳng định KHÔNG còn rò rỉ ẩn trong 16 đặc trưng còn lại! (2) THÊM đúng 1 "
                "biến tương tác (shipping_mode × afternoon) → LR nhảy vọt từ 0,749 lên 0,776 (MCC từ 0,443 lên 0,479), "
                "ngang ngửa RF (0,774) và Bayes Limit (0,775, MCC=0,506)."
            ),
            "theory": [
                ("Thiết kế thực nghiệm (Ablation / Leave-One-Feature-Out)", "Kiểm tra nhân quả/đóng góp bằng phép loại trừ có kiểm soát — tiêu chuẩn vàng để chứng minh tính toàn vẹn (leakage audit) và vai trò tương tác."),
                ("Đại số tuyến tính (Feature Crossing)", "Thêm số hạng tương tác ϕ(x) = [x, x₁·x₂] ánh xạ dữ liệu sang không gian đặc trưng tuyến tính hóa (linearly separable in lifted space), giải thích trọn vẹn khoảng cách giữa LR thuần và RF."),
                ("Lý thuyết quyết định Bayes", "Chứng minh RF không 'kém' khi chỉ đạt 0,774 — đó chính là trần toán học (irreducible error) do cơ chế ngẫu nhiên đồng đều U{2,3,4,5,6} trong Second/Standard Class."),
            ],
            "qa": (
                "GV hỏi: 'Làm sao chứng minh 100% không có cột nào bị rò rỉ ngầm trong 17 đặc trưng?' → "
                "Trả lời: 'Chính phép thử bỏ shipping_mode ở biểu đồ này: 16 cột còn lại chỉ cho ROC-AUC=0,523 và MCC≈0; đồng thời toàn bộ mô hình mạnh nhất cũng chạm sát trần Bayes 0,775 chứ không vọt vô lý lên 0,95–1,00.'"
            ),
        },
        {
            "num": 17, "slide_num": 15, "slide": "Slide 15 (Giải thích đặc trưng)",
            "file": "feature_importance_and_lr_coefs.png",
            "title": "Top 15 đặc trưng quan trọng (RF Gini) & Top 15 hệ số (Logistic Regression)",
            "subjects_short": "Toán ML · Khả năng giải thích (XAI) · Hồi quy Logistic",
            "how": (
                "Biểu đồ 2 khung cột ngang. Khung trái biểu diễn Top 15 đặc trưng theo MDI (Mean Decrease in Impurity / "
                "Gini Importance chuẩn hóa tổng = 1) của Random Forest. Khung phải biểu diễn Top 15 trọng số β lớn nhất "
                "theo trị tuyệt đối của Logistic Regression (dữ liệu số đã StandardScaler): thanh đỏ (β > 0) làm TĂNG "
                "log-odds trễ, thanh xanh dương (β < 0) làm GIẢM log-odds trễ."
            ),
            "findings": (
                "Ở RF, 3/4 vị trí đầu thuộc về shipping_mode (Standard Class=0,197; First Class=0,151; Second Class=0,070) "
                "và vị trí #3 là order_hour (0,079) — khớp 100% với phát hiện EDA cutoff 12:00! Ở LR, First Class có "
                "β = +6,44 (tăng odds trễ gấp e^6,44 ≈ 625 lần!), Standard Class β = −2,49, Same Day β = −2,22, Second "
                "Class β = −0,68. Các biến phụ như payment_type, market, order_region chỉ đóng góp rất nhỏ."
            ),
            "theory": [
                ("Lý thuyết thông tin / Cây quyết định (MDI)", "Gini Importance đo tổng mức giảm tạp chất ΔG = G(t) − [n_L/n · G(t_L) + n_R/n · G(t_R)] có trọng số. Cần lưu ý MDI thiên vị nhẹ với biến liên tục nhiều giá trị (ví dụ total_discount, total_order_value ~0,05 dù không có tín hiệu nhân quả — nên nhóm đã kiểm chứng thêm bằng Ablation!)."),
                ("Mô hình tuyến tính tổng quát (Odds Ratio)", "Trong hồi quy Logistic, logit P(Y=1|x) = β₀ + ∑β_j x_j → tăng x_j thêm 1 đơn vị nhân odds = p/(1−p) lên e^{β_j} lần khi giữ cố định các biến khác."),
                ("Tính nhất quán EDA ↔ Mô hình (XAI)", "Cả 2 họ mô hình khác nhau hoàn toàn về toán học đều hội tụ vào cùng nhóm biến cốt lõi, tăng độ tin cậy khi giải trình nghiệp vụ."),
            ],
            "qa": (
                "GV hỏi: 'Sao trên biểu đồ RF, biến total_discount hay total_order_value vẫn chiếm ~5% dù EDA bảo chỉ shipping_mode & giờ quan trọng?' → "
                "Trả lời: 'Đó là thiên vị cố hữu của Gini Importance (MDI) đối với biến số liên tục nhiều điểm cắt trong cây sâu (max_depth=None); thực nghiệm Ablation ở Hình 16 đã chứng minh khi bỏ shipping_mode thì các biến tiền bạc đó chỉ đạt AUC=0,523.'"
            ),
        },
        {
            "num": 18, "slide_num": 16, "slide": "Slide 16 (Top-K & Lift)",
            "file": "topk_test.png",
            "title": "Đường cong Precision@K và Lift@K (Frozen Test)",
            "subjects_short": "Hệ xếp hạng (Ranking) · Vận hành chuỗi cung ứng",
            "how": (
                "Biểu đồ 2 khung. Toàn bộ 9.435 đơn Test được sắp giảm dần theo xác suất dự đoán p̂_i. Trục X chọn ra "
                "Top K% đơn rủi ro cao nhất (5%, 10%, 20%, 30%, 50%). Khung trái vẽ Precision@K (%) = TP_K / K. Khung phải "
                "vẽ Lift@K = Precision@K / π_Test (với π_Test = 0,5754); đường nét đứt ngang y = 1,0 tương ứng chọn ngẫu nhiên."
            ),
            "findings": (
                "RF dẫn đầu mọi mức K: Top 5% (472 đơn) và Top 10% (944 đơn) đều đạt Precision = 100% (bắt sạch nhóm First "
                "Class, Lift = 1,74× trần lý thuyết = 1/0,5754!). Ở Top 20% (1.887 đơn), RF bắt trúng 1.835 đơn trễ "
                "(Precision = 97,24%, chỉ 52 nhầm, Lift = 1,69×) so với 1.060 đơn nếu chọn ngẫu nhiên. Top 30% (2.830 đơn) "
                "vẫn đạt 92,01% (Lift = 1,60×)."
            ),
            "theory": [
                ("Khai thác dữ liệu (Lift & Gain Analysis)", "Lift@K đo hệ số khuếch đại hiệu suất ngân sách rà soát so với chọn ngẫu nhiên. Trần cực đại của Lift bị giới hạn toán học bởi 1/π (ở DataCo là 1/0,5754 ≈ 1,738×)."),
                ("Kinh tế học vận hành (Budget-Constrained Decision)", "Thực tế doanh nghiệp không nhất thiết dùng ngưỡng τ cố định mà bị giới hạn năng lực kho (vd chỉ rà soát được 20% đơn/ngày) → bài toán chuyển thành tối ưu hóa Top-K Ranking."),
                ("Học máy (Monotonic Ranking)", "Việc Top 5%–10% đạt 100% Precision chứng minh mô hình xếp hạng đúng tuyệt đối nhóm rủi ro cao nhất ở đuôi trên phân phối xác suất."),
            ],
            "qa": (
                "GV hỏi: 'Con số 1,74× ở Top 10% có phải thấp so với các bài marketing 5×–10× không?' → "
                "Trả lời: 'Không hề thấp! Vì tỷ lệ nền đã là 57,54% nên giới hạn trần toán học của Lift chỉ là 1/0,5754 = 1,738× — nghĩa là RF đã đạt ĐÚNG 100% trần tối đa có thể đạt được của mọi thuật toán.'"
            ),
        },
        {
            "num": 19, "slide_num": 17, "slide": "Slide 17 (Phân tích lỗi)",
            "file": "ch06_error_analysis_segments.png",
            "title": "Hiệu chuẩn theo Shipping Mode, Brier vs Bernoulli & Độ bền vững 5 ngành hàng mới",
            "subjects_short": "Xác suất (Bernoulli Variance) · Distribution Shift · XAI",
            "how": (
                "Biểu đồ 3 khung ngang phân tích sâu hành vi Champion Random Forest trên Frozen Test (n=9.435). "
                "Khung 1: so sánh tỷ lệ trễ thực tế (xanh đậm) vs xác suất dự đoán trung bình của RF (xanh ngọc) theo 4 "
                "gói vận chuyển. Khung 2: so sánh Brier thực tế của RF (đỏ) với phương sai Bernoulli lý thuyết p(1−p) nếu "
                "không xét giờ đặt đơn (xám). Khung 3: so sánh tỷ lệ trễ, xác suất TB và Brier giữa nhóm ngành Đã thấy ở "
                "Train (n=4.887) vs 5 ngành MỚI hoàn toàn ở Test (n=4.548)."
            ),
            "findings": (
                "Khung 1: RF hiệu chuẩn sát ở mọi gói (First: 100% vs 97,4%; Same Day: 53,1% vs 53,0%; Second: 80,2% vs "
                "78,1%; Standard: 39,7% vs 42,4%). Khung 2: ở Same Day, Brier giảm từ trần Bernoulli ~0,249 xuống chỉ "
                "0,0342 (−86%!) nhờ RF tự học cutoff 12:00! Ngược lại Second (0,160 vs 0,159) và Standard (0,242 vs 0,240) "
                "chạm đúng sàn nhiễu Bernoulli. Khung 3: 5 ngành hàng MỚI hoàn toàn ở Test vẫn đạt Brier=0,1772 ≈ ngành đã "
                "thấy (0,1794) — không hề suy giảm!"
            ),
            "theory": [
                ("Xác suất – Thống kê (Irreducible Error)", "Với biến ngẫu nhiên Y ~ Bernoulli(p), sai số bình phương trung bình nhỏ nhất (MMSE) có thể đạt được của mọi bộ dự báo tối ưu chính là phương sai Var(Y) = p(1−p). Với Standard Class (p≈0,40), p(1−p)=0,240 là sàn không thể phá."),
                ("Học máy (Subgroup Calibration & Fairness)", "Không chỉ nhìn chỉ số toàn cục — phân tích theo lát cắt (slice-based error analysis) chứng minh sai số tập trung ở đúng vùng bất định cao nhất chứ không bỏ rơi phân khúc nhỏ như Same Day."),
                ("Tổng quát hóa ngoài phân phối (OOD Robustness)", "Minh chứng trực tiếp đường ống OneHotEncoder(handle_unknown='ignore') giúp mô hình bền vững khi danh mục sản phẩm thực tế thay đổi theo thời gian."),
            ],
            "qa": (
                "GV hỏi: 'Sao sai số của Standard Class vẫn lớn tới 0,242?' → "
                "Trả lời: 'Vì trong DataCo, số ngày giao thực của Standard Class rơi đều ngẫu nhiên {2,3,4,5,6} (hẹn 4 ngày) nên trễ/đúng hạn là tung đồng xu thiên lệch p=0,40; phương sai Bernoulli p(1−p)=0,240 là trần toán học không mô hình hợp lệ nào hạ thấp hơn được.'"
            ),
        },
        {
            "num": 20, "slide_num": 17, "slide": "Slide 17 (Ma trận nhầm lẫn)",
            "file": "confusion_matrices_test.png",
            "title": "4 ma trận nhầm lẫn trên Frozen Test (tại ngưỡng τ_F1 chốt từ Validation)",
            "subjects_short": "Đại số ma trận · Đánh giá phân loại nhị phân",
            "how": (
                "Hiển thị 4 bảng heatmap 2×2 đặt cạnh nhau cho Dummy (τ=0,10), LR (τ=0,10), RF (τ=0,25), và MLP (τ=0,30). "
                "Trục tung là nhãn thật (Thật 0: 4.006 đơn đúng hạn; Thật 1: 5.429 đơn trễ); trục hoành là nhãn dự đoán "
                "(Dự đoán 0 / Dự đoán 1). Độ đậm màu xanh biểu thị độ lớn tần số của từng ô [[TN, FP], [FN, TP]]."
            ),
            "findings": (
                "Phơi bày trọn vẹn thảm họa nếu dùng ngưỡng τ_F1: Dummy và LR có cột 'Dự đoán 0' bằng ĐÚNG 0 (FN=0, TN=0, "
                "FP=4.006!). RF tại τ_F1=0,25 chỉ bắt được TN=213 đơn đúng hạn (còn 3.793 báo động giả FP!), MLP được "
                "TN=690 (FP=3.316). Đối chiếu với ngưỡng khuyến nghị τ_MCC=0,55 của RF: TN tăng gấp 17 lần lên 3.630, FP "
                "giảm 90% xuống còn 376, TP=3.199, FN=2.230."
            ),
            "theory": [
                ("Thống kê phân loại (Confusion Matrix)", "Ma trận 2×2 là gốc rễ duy nhất sinh ra toàn bộ chỉ số phụ thuộc ngưỡng (Precision, Recall, Specificity, Accuracy, Balanced Acc, F1, MCC)."),
                ("Kiểm định giả thuyết (Type I vs Type II Error)", "FP = Sai lầm loại I (báo động giả → lãng phí chi phí chăm sóc/đôn đốc kho); FN = Sai lầm loại II (bỏ sót đơn trễ → mất uy tín khách hàng). Biểu đồ giúp trực quan hóa sự đánh đổi này."),
                ("Tính toàn vẹn trình bày", "Giữ biểu đồ này ở khung phụ lục trên Slide 17 để làm bằng chứng đối chứng trực tiếp cho 'Bẫy ngưỡng F1' (liên kết chặt với Hình 12 và Hình 15)."),
            ],
            "qa": (
                "GV hỏi: 'Nhìn 4 ma trận này toàn thấy đoán 1 thì mô hình có học được gì không?' → "
                "Trả lời: 'Đây chính là phụ lục minh họa tại ngưỡng τ_F1=0,10–0,25 bị lệch do lớp dương 57,5%; khi chuyển sang ngưỡng khuyến nghị τ_MCC=0,55 (đã trình bày ở Slide 14), RF tách rất rõ cả hai lớp với TN=3.630, TP=3.199, Precision=89,48% và Specificity=90,61%.'"
            ),
        },
        {
            "num": 21, "slide_num": 18, "slide": "Slide 18 (Dashboard & Demo)",
            "file": "diag_dashboard_arch.png",
            "title": "Kiến trúc 2 nhánh & 4 tab Dashboard Streamlit tiếng Việt",
            "subjects_short": "Kỹ thuật phần mềm ML · MLOps · Tái lập hệ thống",
            "how": (
                "Sơ đồ kiến trúc hệ thống gồm 2 luồng ngang tách biệt: Nhánh A (Phân tích lịch sử EDA) đọc DataCo Raw CSV → "
                "ETL Chương 3 → orders_model_ready.csv (62.897 đơn) → Tab 1 (EDA lọc tháng/vùng/mode, cutoff 12:00 & xuất "
                "CSV). Nhánh B (Huấn luyện ngoại tuyến & dự báo chỉ đọc) đi từ Temporal Split → 4 mô hình → Artifact đã "
                "khóa (champion.joblib + 3 model + experiment_metadata.json) → Tab 2–4 (Đánh giá Test, Xếp hạng Top-K, "
                "Mô phỏng rủi ro 1 đơn hàng trực tiếp)."
            ),
            "findings": (
                "Dashboard hoàn toàn KHÔNG train lại mô hình khi người dùng thao tác (read-only inference), tự động xác "
                "minh SHA256, split_id, whitelist 17 đặc trưng và ngưỡng Validation trước khi chấm điểm. Được kiểm thử tự "
                "động bằng bộ test pytest (20/20 passed) và Streamlit AppTest (4 tab, 0 lỗi)."
            ),
            "theory": [
                ("Kỹ thuật hệ thống AI (Serving Architecture)", "Phân tách rõ Offline Training (huấn luyện định kỳ) và Online Inference (dự báo độ trễ thấp từ serialized artifact .joblib) — chuẩn công nghiệp MLOps."),
                ("Phòng chống lệch huấn luyện–phục vụ (Training–Serving Skew)", "Vì model được đóng gói cùng ColumnTransformer (Imputer + Scaler + OHE) trong 1 sklearn Pipeline duy nhất, dữ liệu 1 đơn nhập từ giao diện Streamlit được biến đổi hệt như lúc huấn luyện."),
                ("Kiểm thử phần mềm (Automated Testing)", "Áp dụng unit/integration test cho cả logic dữ liệu, ranh giới chống leakage và giao diện demo thay vì chỉ chạy notebook một lần rồi bỏ."),
            ],
            "qa": (
                "GV hỏi: 'Khi nhập 1 đơn hàng mới trên Dashboard có đảm bảo dùng đúng scaler/encoder lúc train không?' → "
                "Trả lời: 'Có tuyệt đối, vì cả bước tiền xử lý lẫn mô hình được đóng gói chung trong 1 artifact Pipeline .joblib duy nhất và khóa đối soát SHA256, Dashboard chỉ gọi .predict_proba() không bao giờ fit lại.'"
            ),
        },
    ]


def main() -> None:
    # Load real CSVs
    raw_prof = pd.read_csv(TABLES / "raw_column_profile.csv")
    reg_df = pd.read_csv(TABLES / "feature_registry.csv")
    reg_map = {str(r["field"]): r.to_dict() for _, r in reg_df.iterrows()}
    clean_df = pd.read_csv(TABLES / "cleaning_summary.csv")
    cons_df = pd.read_csv(TABLES / "order_consistency_audit.csv")
    ord_status_df = pd.read_csv(TABLES / "order_status_label_audit.csv")
    del_status_df = pd.read_csv(TABLES / "delivery_status_label_audit.csv")
    split_meta = json.loads((PROCESSED / "split_metadata.json").read_text(encoding="utf-8"))
    charts = build_chart_catalog()

    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = FONT_BODY
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_BODY)
    normal.font.size = Pt(10.8)

    # ─────────── TRANG BÌA ───────────
    sec0 = doc.sections[0]
    setup_page(sec0)
    sec0.different_first_page_header_footer = True

    def cover_line(txt: str, size=13, bold=False, italic=False, color=DARK, space_after=4) -> None:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(space_after)
        set_run(p.add_run(txt), size=size, bold=bold, italic=italic, color=color)

    cover_line("BỘ XÂY DỰNG", 12.5, True, False, NAVY, 2)
    cover_line("TRƯỜNG ĐẠI HỌC GIAO THÔNG VẬN TẢI TP. HỒ CHÍ MINH", 13.0, True, False, NAVY, 2)
    cover_line("VIỆN ĐÀO TẠO CHẤT LƯỢNG CAO", 12.0, True, False, BLUE, 6)

    p_hr = doc.add_paragraph()
    p_hr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_hr.paragraph_format.space_after = Pt(22)
    set_run(p_hr.add_run("━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"), 10, True, False, NAVY)

    cover_line("TÀI LIỆU CHUYÊN ĐỀ HỖ TRỢ BẢO VỆ ĐỒ ÁN", 12.5, True, False, TEAL, 8)
    cover_line("PHÂN TÍCH CHUYÊN SÂU 21 BIỂU ĐỒ TRONG SLIDE BÁO CÁO", 18.5, True, False, NAVY, 6)
    cover_line("& TỔNG QUAN BỘ DỮ LIỆU DATACO", 17.5, True, False, BLUE, 8)
    cover_line("Cách thức hoạt động của từng biểu đồ · Liên hệ lý thuyết các môn học phần", 12.0, False, True, MUTED, 2)
    cover_line("Kiểm kê số lượng dữ liệu, 3 bảng CSV & Thứ tự ưu tiên tiền xử lý", 12.0, False, True, MUTED, 20)

    # Box info
    t_info = doc.add_table(rows=4, cols=2)
    t_info.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders(t_info, color="93C5FD", sz="6")
    info_rows = [
        ("Đề tài đồ án:", "Phân tích dữ liệu đơn hàng và dự đoán nguy cơ giao hàng trễ trong TMĐT"),
        ("Mã học phần:", "012012710702 — Đồ án thực tế Khoa học Dữ liệu và AI"),
        ("Giảng viên hướng dẫn:", "TS. Trần Thế Vinh"),
        ("Bộ dữ liệu & Khóa kiểm chứng:", f"DataCo Smart Supply Chain · split_id: {split_meta['split_id']} · n_test = {split_meta['n_test']:,}".replace(",", ".")),
    ]
    for i, (k, v) in enumerate(info_rows):
        c0, c1 = t_info.cell(i, 0), t_info.cell(i, 1)
        set_shading(c0, "EFF6FF"); set_shading(c1, "FFFFFF")
        set_margins(c0, 55, 55, 90, 90); set_margins(c1, 55, 55, 90, 90)
        p0 = c0.paragraphs[0]; p0.paragraph_format.space_after = Pt(0)
        set_run(p0.add_run(k), 10.5, True, False, NAVY)
        p1 = c1.paragraphs[0]; p1.paragraph_format.space_after = Pt(0)
        set_run(p1.add_run(v), 10.5, False, False, DARK)
    set_tbl_col_widths(t_info, [5.4, 11.4])

    sp_cov = doc.add_paragraph()
    sp_cov.paragraph_format.space_before = Pt(18)
    sp_cov.paragraph_format.space_after = Pt(6)
    sp_cov.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run(sp_cov.add_run("NHÓM THỰC HIỆN: NHÓM 02 (GR02)"), 12.0, True, False, NAVY)

    members = [
        ["1", "Dư Tấn Lên", "096206004014", "Nhóm trưởng · Ch1, Ch6, MLP, Dashboard & FINAL", "100%"],
        ["2", "Lê Thị Ngọc Lan", "079306017714", "Ch2 Cơ sở lý thuyết · Random Forest (Champion)", "100%"],
        ["3", "Huỳnh Thị Lam Linh", "089306002004", "Ch3 Dữ liệu DataCo, EDA & Leakage Audit", "100%"],
        ["4", "Võ Trúc Chi", "052306005167", "Ch4 Temporal Split, Dummy, tích hợp & Champion", "100%"],
        ["5", "Nguyễn Lương Vĩnh Chi", "054306005382", "Ch5 Frozen Test độc lập, Calibration, Top-K & Lỗi", "100%"],
    ]
    add_table(
        doc,
        ["STT", "Họ và tên", "MSSV", "Phụ trách chính", "Đóng góp"],
        members,
        widths=[1.1, 4.1, 2.7, 7.3, 1.8],
        font_size=9.1,
        left_cols={1, 3},
        center_cols={0, 2, 4},
    )

    p_ft = doc.add_paragraph()
    p_ft.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_ft.paragraph_format.space_before = Pt(36)
    set_run(p_ft.add_run("TP. Hồ Chí Minh, Học kỳ I — Năm học 2026–2027"), 11.0, True, True, MUTED)

    # ─────────── SECTION 2: MỤC LỤC + NỘI DUNG ───────────
    sec1 = doc.add_section(WD_SECTION.NEW_PAGE)
    setup_page(sec1)
    sec1.different_first_page_header_footer = False
    setup_hf(sec1)

    p_toc = doc.add_paragraph()
    p_toc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_toc.paragraph_format.space_after = Pt(10)
    set_run(p_toc.add_run("MỤC LỤC"), 15.0, True, False, NAVY)

    p_fld = doc.add_paragraph()
    r1 = p_fld.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin"); r1._r.append(f1)
    r2 = p_fld.add_run()
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = ' TOC \\o "1-2" \\h \\z \\u '; r2._r.append(it)
    r3 = p_fld.add_run()
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate"); r3._r.append(f2)
    r4 = p_fld.add_run("(Mục lục sẽ tự động cập nhật bằng Microsoft Word...)")
    set_run(r4, 10.0, False, True, MUTED)
    r5 = p_fld.add_run()
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end"); r5._r.append(f3)

    add_callout(
        doc,
        "Ghi chú sử dụng tài liệu:",
        "Tài liệu này được thiết kế làm 'sổ tay kỹ thuật & bảo vệ' đi kèm trực tiếp bộ slide HTML reports/slides_GR02_DataCo.html (20 slide, 21 hình). "
        "Phần 1 giải đáp rốt ráo câu hỏi về tổng số bản ghi, 3 bảng CSV trong bộ dữ liệu DataCo gốc và thứ tự ưu tiên tiền xử lý. "
        "Phần 2 nhúng trực tiếp đủ 21 biểu đồ (Hình 1 → Hình 21), giải thích cơ chế hoạt động, số liệu thực nghiệm, liên hệ lý thuyết các môn học phần và câu hỏi phản biện gợi ý. "
        "Phần 3 cung cấp bảng tra cứu nhanh 1 trang để cả nhóm ôn luyện trước giờ bảo vệ.",
        bg="EFF6FF", border="1D4ED8", size=9.8,
    )

    # ═══════════ PHẦN 1: TỔNG QUAN DATACO & CSV ═══════════
    add_part(doc, "PHẦN 1. TỔNG QUAN BỘ DỮ LIỆU DATACO, 3 BẢNG CSV & ƯU TIÊN TIỀN XỬ LÝ", page_break=True)

    add_h2(doc, "1.1. Tổng quan số lượng dữ liệu & So sánh nhanh với Olist cũ")
    add_p(
        doc,
        "Bộ dữ liệu mới được nhóm chuyển đổi sang là DataCo Smart Supply Chain for Big Data Analysis (nguồn Kaggle: "
        "shashwatwork/dataco-smart-supply-chain-for-big-data-analysis; DOI Mendeley gốc: 10.17632/8gx2fvg2k6.5). "
        "Toàn bộ kho dữ liệu gốc gồm ĐÚNG 3 tệp CSV (tổng dung lượng ~191,36 MB), trong đó bảng giao dịch chính "
        "chứa 180.519 dòng sản phẩm (order-item) × 53 cột, tương ứng 65.752 đơn hàng duy nhất (Order Id) trải dài "
        "37 tháng liên tục từ 01/01/2015 đến 31/01/2018. Để dễ hình dung sự khác biệt khi bảo vệ trước giảng viên, "
        "bảng dưới đối chiếu trực tiếp với bộ Olist cũ."
    )

    add_table(
        doc,
        ["Tiêu chí", "Olist cũ (không đạt yêu cầu)", "DataCo mới (GR02 hiện tại)"],
        [
            ["Tổng số file CSV gốc", "9 file CSV quan hệ (phải nối 6–7 bảng)", "3 file CSV (chỉ 1 bảng chính đủ 53 cột!)"],
            ["File giao dịch chính", "orders (99.441 đơn) + items + reviews...", "DataCoSupplyChainDataset.csv (180.519 × 53)"],
            ["Số đơn hàng duy nhất", "96.476 đơn đã giao", "65.752 đơn → 62.897 đơn hợp lệ (loại hủy/gian lận)"],
            ["Số đơn dùng huấn luyện/đánh giá", "~96.000 (Test: 14.469)", "62.505 (Train 43.828 · Val 9.242 · Test 9.435)"],
            ["Tỷ lệ lớp trễ (lớp dương)", "4,28% (mất cân bằng cực đoan)", "57,31% toàn bộ · 57,54% trên Test (gần cân bằng)"],
            ["Tín hiệu dự báo ΔAP (RF − Dummy)", "+0,0040 (gần như nhiễu trắng)", "+0,2807 (tín hiệu học thật mạnh ~70×)"],
            ["Độ phức tạp bảng phụ / clickstream", "Cần join khóa ngoại phức tạp", "Bảng log web 469.977 dòng tùy chọn mở rộng"],
        ],
        widths=[4.6, 5.6, 6.8],
        font_size=8.8,
        left_cols={0, 1, 2},
    )

    add_h2(doc, "1.2. Chi tiết 3 tệp CSV trong gói dữ liệu DataCo gốc")
    add_p(
        doc,
        "Nhiều bạn khi giải nén archive (7) từ Kaggle thường thắc mắc 'có tổng bao nhiêu file CSV, có phải xử lý hết không?'. "
        "Kết quả kiểm tra trực tiếp thư mục nguồn cho thấy gói dữ liệu có ĐÚNG 3 tệp CSV với vai trò và mức độ ưu tiên rất khác nhau:"
    )

    add_table(
        doc,
        ["Tên tệp CSV", "Dung lượng", "Kích thước", "Encoding", "Đã copy vào data/raw/?", "Mức độ quan trọng & Vai trò thực tế"],
        [
            [
                "DataCoSupplyChainDataset.csv",
                "95.910.149 bytes\n(~91,47 MB)",
                "180.519 dòng × 53 cột\n(65.752 Order Id)",
                "latin1",
                "CÓ\n(bảng chính)",
                "★ QUAN TRỌNG NHẤT (BẮT BUỘC TIỀN XỬ LÝ)\nChứa toàn bộ thông tin đơn hàng, vận chuyển, giờ đặt, khách hàng, sản phẩm, giá trị, trạng thái và nhãn Late_delivery_risk. Toàn bộ EDA, Temporal Split, Train/Val/Test và Dashboard đều xuất phát từ tệp này.",
            ],
            [
                "DescriptionDataCoSupplyChain.csv",
                "3.444 bytes\n(~3,4 KB)",
                "53 dòng × 2 cột\n(FIELDS, DESCRIPTION)",
                "utf-8",
                "CÓ\n(tài liệu schema)",
                "QUAN TRỌNG THỨ 2 (THAM CHIẾU TỪ ĐIỂN)\nBảng từ điển giải thích ý nghĩa 53 cột của tệp chính. Dùng để đối chiếu tên biến, phân loại biến trước/sau t₀ và chống rò rỉ (Data Dictionary); KHÔNG đưa vào huấn luyện mô hình.",
            ],
            [
                "tokenized_access_logs.csv",
                "95.446.364 bytes\n(~91,02 MB)",
                "469.977 dòng × 8 cột\n(Product, Category, Date, Month, Hour, Department, ip, url)",
                "utf-8",
                "KHÔNG\n(tùy chọn)",
                "KHÔNG DÙNG TRONG PIPELINE DỰ ĐOÁN TRỄ\nNhật ký truy cập web (clickstream) ẩn danh theo IP/URL từ 09/2017–01/2018. KHÔNG có khóa Order Id hay Customer Id để nối trực tiếp 1-1 với đơn hàng giao trễ; chỉ giữ làm hướng mở rộng (phân tích lưu lượng truy cập/gợi ý sản phẩm).",
            ],
        ],
        widths=[4.0, 2.2, 2.6, 1.3, 1.7, 5.2],
        font_size=8.2,
        left_cols={0, 5},
        center_cols={1, 2, 3, 4},
    )

    add_callout(
        doc,
        "Câu trả lời ngắn khi giảng viên hỏi về số bảng CSV:",
        "'Bộ dữ liệu DataCo gốc có tổng cộng 3 file CSV (tổng ~650.496 dòng dữ liệu giao dịch + log nếu cộng cả clickstream: 180.519 dòng đơn hàng, 469.977 dòng log truy cập web và 53 dòng từ điển cột). Tuy nhiên, để xây dựng mô hình dự đoán giao trễ không rò rỉ, chỉ DUY NHẤT tệp DataCoSupplyChainDataset.csv (180.519 dòng × 53 cột) là cốt lõi và bắt buộc tiền xử lý chuyên sâu, kết hợp tệp DescriptionDataCoSupplyChain.csv làm từ điển kiểm toán cột. File tokenized_access_logs.csv là clickstream web không có khóa Order Id nên không thể join đáng tin cậy để dự đoán giao trễ.'",
        bg="FFFBEB", border="D97706", size=9.6,
    )

    add_h2(doc, "1.3. Quy trình phễu làm sạch dữ liệu & Kiểm toán nhất quán cấp đơn")
    add_p(
        doc,
        "Vì DataCoSupplyChainDataset.csv được lưu ở mức chi tiết dòng sản phẩm (order-item grain: một đơn hàng mua 3 món "
        "sẽ chiếm 3 dòng lặp lại), bước tiền xử lý sống còn đầu tiên là kiểm toán tính nhất quán trên 12 trường cấp đơn "
        "trước khi gom về mức Order Id duy nhất. Kết quả audit từ báo cáo cleaning_summary.csv và order_consistency_audit.csv:"
    )

    clean_rows = [[str(r["step"]), f"{int(r['rows']):,}".replace(",", "."), str(r["note"])] for _, r in clean_df.iterrows()]
    add_table(
        doc,
        ["Bước xử lý", "Số dòng còn lại", "Ghi chú kiểm toán thực tế"],
        clean_rows,
        widths=[5.2, 2.5, 9.3],
        font_size=8.6,
        left_cols={0, 2},
        center_cols={1},
    )

    add_p(
        doc,
        "Kiểm toán 12 trường cấp đơn (Late_delivery_risk, Delivery Status, Order Status, Shipping Mode, Days for shipment (scheduled), "
        "order date, shipping date, Order Region, Order Country, Market, Customer Segment, Type): ĐÚNG 0 / 65.752 đơn có xung đột giá trị "
        "(100% nhất quán khi gom nhóm theo Order Id).",
        bold_prefix="Kết quả kiểm toán nhất quán: ",
        size=10.2,
    )

    # Hai bảng kiểm toán nhãn cạnh nhau (tuần tự gọn)
    del_rows = [
        [str(r["Delivery Status"]), f"{int(r['0']):,}".replace(",", "."), f"{int(r['1']):,}".replace(",", "."), f"{int(r['All']):,}".replace(",", ".")]
        for _, r in del_status_df.iterrows()
    ]
    add_table(
        doc,
        ["Delivery Status (kiểm toán nhãn rò rỉ)", "Nhãn 0 (đúng hạn)", "Nhãn 1 (trễ)", "Tổng dòng item"],
        del_rows,
        widths=[6.0, 3.6, 3.6, 3.8],
        font_size=8.4,
        left_cols={0},
        center_cols={1, 2, 3},
    )

    ord_rows = [
        [str(r["Order Status"]), f"{int(r['0']):,}".replace(",", "."), f"{int(r['1']):,}".replace(",", "."), f"{int(r['All']):,}".replace(",", ".")]
        for _, r in ord_status_df.iterrows()
    ]
    add_table(
        doc,
        ["Order Status (phát hiện 2 trạng thái gây lệch nhãn)", "Nhãn 0", "Nhãn 1", "Tổng dòng item"],
        ord_rows,
        widths=[6.0, 3.6, 3.6, 3.8],
        font_size=8.2,
        left_cols={0},
        center_cols={1, 2, 3},
    )

    add_h2(doc, "1.4. Những bước & nhóm dữ liệu QUAN TRỌNG NHẤT cần tiền xử lý")
    add_p(
        doc,
        "Nếu chỉ có thời gian ngắn để giải trình 'nhóm đã tiền xử lý những gì quan trọng nhất trên DataCoSupplyChainDataset.csv?', "
        "hãy trình bày theo đúng 4 cấp độ ưu tiên từ sống còn đến hoàn thiện:"
    )

    prio_rows = [
        [
            "Cấp 1\n(Sống còn — chống rò rỉ)",
            "Delivery Status,\nDays for shipping (real),\nshipping date (DateOrders),\nOrder Status",
            "Delivery Status khớp 100% nhãn Late_delivery_risk; days_real chỉ biết sau khi giao; shipping_date chỉ được phép dùng kiểm tra Label Maturity. Bắt buộc loại khỏi ma trận X.",
        ],
        [
            "Cấp 2\n(Sống còn — sạch nhãn & đơn vị)",
            "Encoding latin1,\nOrder Id (180.519→65.752),\nCANCELED (1.367 đơn) &\nSUSPECTED_FRAUD (1.488 đơn)",
            "Đọc sai utf-8 sẽ lỗi ký tự địa danh tiếng Pháp/Tây Ban Nha. Không gom Order Id sẽ làm nhân bản đơn hàng (rò rỉ Train↔Test). Không loại 2.855 đơn hủy sẽ làm nhiễm 2.855 nhãn 0 giả.",
        ],
        [
            "Cấp 3\n(Bắt buộc — xử lý thiếu, rác, PII, trùng)",
            "Product Description (100% null),\nOrder Zipcode (86,24% null),\nCustomer Lname (8 null), Zipcode (3 null),\nDays scheduled, Benefit/Profit,\nProduct Status, Email/Password, City/State",
            "Loại cột 100%/86% thiếu; loại PII/hằng số/URL rác; loại Days for shipment (scheduled) vì trùng 1-1 với Shipping Mode; loại 3 cột lợi nhuận đối soát sau đơn; loại địa lý cardinality quá cao (3.597 thành phố).",
        ],
        [
            "Cấp 4\n(Chuẩn hóa ML — Fit Train-only)",
            "17 đặc trưng sạch (11 số + 6 phân loại)\n→ 56 cột sau biến đổi",
            "Trích order_month/weekday/hour từ order date; gom tổng/TB/mode ở cấp đơn; SimpleImputer (median/most_frequent) + StandardScaler (11 số) + OneHotEncoder(handle_unknown='ignore') (6 phân loại) chỉ .fit() trên Train 43.828 đơn.",
        ],
    ]
    add_table(
        doc,
        ["Mức ưu tiên", "Cột / Thành phần trọng tâm", "Lý do & Thao tác tiền xử lý cụ thể"],
        prio_rows,
        widths=[3.0, 5.4, 8.6],
        font_size=8.3,
        left_cols={1, 2},
        center_cols={0},
    )

    add_h2(doc, "1.5. Kiểm kê đầy đủ 53 cột gốc trong DataCoSupplyChainDataset.csv")
    add_p(
        doc,
        "Bảng dưới được xuất trực tiếp từ báo cáo raw_column_profile.csv (chính xác từng cột, kiểu dữ liệu, số null, "
        "tỷ lệ null và số giá trị duy nhất trên 180.519 dòng thô) kèm quyết định xử lý cuối cùng của Nhóm 02."
    )

    col_rows = []
    for idx, r in raw_prof.iterrows():
        cname = str(r["column"])
        role, reason = map_column_group(cname, reg_map)
        col_rows.append([
            str(idx + 1),
            cname,
            str(r["dtype"]),
            f"{int(r['n_null']):,}".replace(",", ".") + f" ({r['null_pct']}%)",
            f"{int(r['n_unique']):,}".replace(",", "."),
            role,
            reason,
        ])
    add_table(
        doc,
        ["#", "Tên cột gốc", "Kiểu", "Null (%)", "Unique", "Vai trò", "Quyết định / Lý do xử lý"],
        col_rows,
        widths=[0.7, 3.6, 1.2, 2.0, 1.3, 2.3, 5.9],
        font_size=7.0,
        left_cols={1, 5, 6},
        center_cols={0, 2, 3, 4},
    )

    # ═══════════ PHẦN 2: PHÂN TÍCH 21 BIỂU ĐỒ ═══════════
    add_part(doc, "PHẦN 2. PHÂN TÍCH CHUYÊN SÂU TOÀN BỘ 21 BIỂU ĐỒ TRONG SLIDE BÁO CÁO", page_break=True)
    add_p(
        doc,
        "Tất cả 21 hình ảnh nhúng dưới đây giữ ĐÚNG số thứ tự (Hình 1 → Hình 21) và ĐÚNG tệp ảnh nguồn trong bộ slide "
        "HTML reports/slides_GR02_DataCo.html. Mỗi hình đều được mổ xẻ theo 4 trục: (1) Cơ chế hoạt động & cách đọc, "
        "(2) Phát hiện & số liệu thực nghiệm, (3) Liên hệ lý thuyết các môn học phần, và (4) Câu hỏi giảng viên hay hỏi."
    )

    for i, item in enumerate(charts):
        # Mỗi 1 biểu đồ lớn hoặc ngắt trang hợp lý để bố cục Word không bị cụt
        add_chart_card(doc, item, page_break=(i > 0))

    # ═══════════ PHẦN 3: BẢNG TỔNG HỢP ÔN TẬP ═══════════
    add_part(doc, "PHẦN 3. BẢNG ÁNH XẠ TỔNG HỢP & HƯỚNG DẪN ÔN TẬP THEO THÀNH VIÊN", page_break=True)

    add_h2(doc, "3.1. Bảng tra cứu nhanh 21 biểu đồ → Lý thuyết học phần → Số liệu chốt")
    summary_rows = []
    short_key = {
        1: "RF ΔAP=+0,2807 (vs +0,0040 Olist)",
        2: "180.519→65.752→62.897; 17 biến sạch",
        3: "Loại 2.855 hủy/gian lận; 57,31% trễ",
        4: "First 100%, SameDay 0%/100%, 2nd 80%, Std 40%",
        5: "11h: 53,74% → 12h: 62,28% (+8,54 đ%)",
        6: "37 tháng đều 55%–59,9%; cuối 2017 >2k/th",
        7: "Canada 52,58% → C.Africa 60,04% (±3%)",
        8: "Loại 392 chưa trưởng thành; SHA256 khóa",
        9: "Test 9.435; 5 ngành mới (4.548 = 48,2%)",
        10: "4 họ mô hình · 17 biến → 56 cột số hóa",
        11: "Loss 0,624→0,497; đỉnh val 0,714 (ep.23)",
        12: "τ_F1=0,10–0,25 bẫy; τ_MCC=0,50–0,55",
        13: "RF AUC 0,774 ≈ Bayes 0,775; AP 0,856",
        14: "LR ECE=0,018; RF Brier=0,178 (tốt nhất)",
        15: "Ảnh τ_F1 (MCC~0,18) vs bảng τ_MCC=0,505",
        16: "Bỏ mode→0,523; +t.tác LR→0,776",
        17: "Top RF: mode & hour; LR First β=+6,44",
        18: "Top10%: P=100%, Lift 1,74×; Top20%: 97,2%",
        19: "SameDay Brier 0,034; Mới 0,177≈Cũ 0,179",
        20: "τ_F1 FP=3.793 vs τ_MCC FP=376 (−90%)",
        21: "Read-only SHA256 · 4 tab · pytest 20/20",
    }
    for it in charts:
        summary_rows.append([
            f"H{it['num']}",
            f"S{it['slide_num']}",
            it["title"][:44] + ("…" if len(it["title"]) > 44 else ""),
            it["subjects_short"],
            short_key[it["num"]],
        ])

    add_table(
        doc,
        ["Hình", "Slide", "Nội dung biểu đồ", "Môn học phần liên quan", "Số liệu chốt cần nhớ"],
        summary_rows,
        widths=[1.0, 1.0, 5.5, 4.4, 5.1],
        font_size=7.6,
        left_cols={2, 3, 4},
        center_cols={0, 1},
    )

    add_h2(doc, "3.2. Phân công ôn tập & phản biện theo 5 thành viên Nhóm 02")
    role_rows = [
        ["Dư Tấn Lên\n(Nhóm trưởng)", "Hình 1, 2, 10, 11, 21", "Lý do bỏ Olist sang DataCo (ΔAP +0,2807); hội tụ MLP 34 epochs (Adam + early stopping); kiến trúc Dashboard read-only SHA256 & kiểm thử pytest 20/20."],
        ["Huỳnh Thị Lam Linh", "Hình 3, 4, 5, 6, 7", "3 file CSV DataCo (DataCoSupplyChainDataset.csv là chính); phễu 180.519→65.752→62.897; phát hiện First Class 100% & cutoff 12:00 của Same Day; 37 tháng & 23 vùng."],
        ["Võ Trúc Chi", "Hình 8, 9, 10, 12", "Temporal Split 70/15/15 & Label Maturity (loại 392 đơn); Distribution shift (5 ngành mới); Baseline Dummy; Bẫy ngưỡng F1 (τ_F1 vs τ_MCC)."],
        ["Lê Thị Ngọc Lan", "Hình 10, 16, 17", "Toán của Logistic Regression (L2, L-BFGS, Odds Ratio), Random Forest (Gini/Bagging) & MLP; Ablation Study chứng minh 0 rò rỉ ẩn; thiên vị MDI của biến số."],
        ["Nguyễn Lương Vĩnh Chi", "Hình 13, 14, 15, 18, 19, 20", "ROC/PR vs Bayes Limit (giải thích tie penalty AP=0,825); Reliability Diagram & Murphy decomposition; giải thích Hình 15 ở τ_F1 vs bảng τ_MCC; Top-K Lift 1,74× & phân tích lỗi 5 ngành mới."],
    ]
    add_table(
        doc,
        ["Thành viên", "Hình phụ trách chính", "Trọng tâm lý thuyết & câu hỏi cần nắm chắc"],
        role_rows,
        widths=[3.4, 3.0, 10.6],
        font_size=8.6,
        left_cols={0, 2},
        center_cols={1},
    )

    add_callout(
        doc,
        "Cam kết liêm chính học thuật của Nhóm 02:",
        "Toàn bộ số liệu, bảng kiểm toán và 21 biểu đồ trong tài liệu này được trích xuất trực tiếp từ thực nghiệm tái lập trên dữ liệu thật DataCo (split_id = 5fecbc70414ee4d77635, Frozen Test n = 9.435). Nhóm KHÔNG chỉnh sửa nhãn, KHÔNG thêm biến rò rỉ, KHÔNG lọc bỏ gói Standard/Second Class để đẩy điểm ảo lên 0,90–1,00, và báo cáo trung thực giới hạn Bayes Limit (0,7747) cùng bản chất mô phỏng của dữ liệu DataCo.",
        bg="F0FDF4", border="059669", size=9.6,
    )

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"SAVED: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes, {len(charts)} charts, {len(raw_prof)} cols)")


if __name__ == "__main__":
    main()
