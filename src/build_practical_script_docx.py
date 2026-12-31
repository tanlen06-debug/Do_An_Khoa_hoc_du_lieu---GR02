"""Sinh file Word thiết kế tối ưu để IN RA CẦM TAY đọc lúc bảo vệ đồ án GR02,
khớp 100% với bộ slide thực tế MỚI NHẤT (16 slide · ~10 phút 00 giây):
    reports/slides_DataCo_ThucTe_Dashboard_GR02.html

Bao gồm:
  - Trang 1: Bảng phân công 10:00 + Bảng số liệu bỏ túi + Phím tắt & nút tương tác
  - Trang giữa: 16 thẻ kịch bản chi tiết từng chữ (đánh dấu đậm con số & thao tác bấm)
  - Trang cuối: Tờ cứu nguy hỏi–đáp thực tế (có sẵn câu trả lời Recall = 58,92%!)

Chạy:
    .venv\\Scripts\\python.exe src\\build_practical_script_docx.py
"""
from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parents[1]
OUT_DOCX = ROOT / "reports" / "Kich_Ban_16_Slide_ThucTe_Dashboard_GR02_v2.docx"

FONT_BODY = "Times New Roman"
NAVY = RGBColor(0x0F, 0x2E, 0x5C)
BLUE = RGBColor(0x1D, 0x4E, 0xD8)
AMBER = RGBColor(0x92, 0x40, 0x0E)
DARK = RGBColor(0x11, 0x18, 0x27)
MUTED = RGBColor(0x47, 0x55, 0x69)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def set_shading(cell, hex_color: str) -> None:
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def set_margins(cell, top=50, bottom=50, left=100, right=95) -> None:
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


def set_run(run, size=10.6, bold=False, italic=False, color=DARK, name=FONT_BODY) -> None:
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run._element.rPr.rFonts.set(qn("w:cs"), name)
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color


def add_rich_runs(p, text: str, size=10.6, color=DARK) -> None:
    for tok in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**"):
            set_run(p.add_run(tok[2:-2]), size=size, bold=True, color=NAVY)
        elif tok.startswith("*") and tok.endswith("*"):
            set_run(p.add_run(tok[1:-1]), size=size, italic=True, color=BLUE)
        else:
            set_run(p.add_run(tok), size=size, color=color)


def add_field(p, field: str, size=8.8, color=MUTED) -> None:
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
                      widths: list[float], font_size=8.8, header_bg="0F2E5C",
                      left_cols: set[int] | None = None, center_cols: set[int] | None = None) -> None:
    t = doc.add_table(rows=1 + len(rows), cols=len(headers))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders(t, color="CBD5E1", sz="4")
    hdr = t.rows[0]
    trPr = hdr._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    for j, h in enumerate(headers):
        c = hdr.cells[j]; set_shading(c, header_bg); set_margins(c, top=40, bottom=40, left=55, right=55)
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
        set_run(p.add_run(h), size=font_size, bold=True, color=WHITE)
    for i, r in enumerate(rows):
        tr = t.rows[i + 1]
        tr._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = "F8FAFC" if i % 2 == 1 else "FFFFFF"
        for j, v in enumerate(r):
            c = tr.cells[j]; set_shading(c, bg); set_margins(c, top=34, bottom=34, left=55, right=55)
            c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0); p.paragraph_format.line_spacing = 1.15
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if (center_cols and j in center_cols) else WD_ALIGN_PARAGRAPH.LEFT
            add_rich_runs(p, v, size=font_size, color=DARK)
    set_tbl_col_widths(t, widths)
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(3)


def add_slide_card(doc: Document, s: dict) -> None:
    colors = {
        "INTRO": ("0F2E5C", "EFF6FF"),
        "P1": ("0369A1", "F0F9FF"),
        "P2": ("B45309", "FFFBEB"),
        "P3": ("047857", "ECFDF5"),
        "CLOSE": ("5B21B6", "F5F3FF"),
    }
    accent, cue_bg = colors[s["part"]]
    t = doc.add_table(rows=3, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders(t, color=accent, sz="6")

    r0 = t.rows[0]
    r0._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    c00, c01 = r0.cells[0], r0.cells[1]
    set_shading(c00, accent); set_shading(c01, accent)
    set_margins(c00, top=50, bottom=50, left=90, right=75)
    set_margins(c01, top=50, bottom=50, left=55, right=90)
    c00.vertical_alignment = WD_ALIGN_VERTICAL.CENTER; c01.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p00 = c00.paragraphs[0]; p00.paragraph_format.space_after = Pt(0); p00.paragraph_format.keep_with_next = True
    set_run(p00.add_run(f"SLIDE {s['num']} · {s['title']}"), size=10.6, bold=True, color=WHITE)
    p01 = c01.paragraphs[0]; p01.alignment = WD_ALIGN_PARAGRAPH.RIGHT; p01.paragraph_format.space_after = Pt(0); p01.paragraph_format.keep_with_next = True
    set_run(p01.add_run(f"{s['time']}  |  {s['speaker']}"), size=9.2, bold=True, color=RGBColor(0xE0, 0xF2, 0xFE))

    r1 = t.rows[1]
    r1._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    c1 = r1.cells[0].merge(r1.cells[1])
    set_shading(c1, cue_bg); set_margins(c1, top=38, bottom=38, left=90, right=90)
    p1 = c1.paragraphs[0]; p1.paragraph_format.space_after = Pt(0); p1.paragraph_format.line_spacing = 1.15; p1.paragraph_format.keep_with_next = True
    set_run(p1.add_run("Thao tác: "), size=9.5, bold=True, color=NAVY)
    add_rich_runs(p1, s["action"], size=9.5, color=MUTED)

    r2 = t.rows[2]
    r2._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    c2 = r2.cells[0].merge(r2.cells[1])
    set_shading(c2, "FFFFFF"); set_margins(c2, top=68, bottom=68, left=105, right=100)
    for i, txt in enumerate(s["paragraphs"]):
        p = c2.paragraphs[0] if i == 0 else c2.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.23
        p.paragraph_format.space_after = Pt(3.5 if i < len(s["paragraphs"]) - 1 else 0)
        add_rich_runs(p, txt, size=10.4, color=DARK)

    set_tbl_col_widths(t, [12.3, 5.1])
    sp = doc.add_paragraph(); sp.paragraph_format.space_after = Pt(6.5)


def get_slides() -> list[dict]:
    return [
        {
            "num": 1, "part": "INTRO", "title": "Trang bìa",
            "time": "0:00–0:25 (25s)", "speaker": "Dư Tấn Lên",
            "action": "Bật toàn màn hình (**phím F**), click đồng hồ **10:00** bắt đầu đếm ngược, chỉ nhẹ 4 KPI chính giữa slide.",
            "paragraphs": [
                "Em xin kính chào Thầy Trần Thế Vinh và Quý Thầy/Cô trong Hội đồng. Hôm nay, Nhóm 02 xin báo cáo đồ án thực tế Khoa học Dữ liệu và AI trên bộ dữ liệu **DataCo Smart Supply Chain**.",
                "Bản trình bày hôm nay đi thẳng vào những gì thực tế nhất: **(1)** cách nhóm xử lý **180.519 dòng thô** thành **62.897 đơn hợp lệ (95,66% tổng đơn)** với **17 thông tin sạch**, **(2)** những phát hiện bên trong dữ liệu giao hàng, **(3)** đối chứng công bằng **Luật đơn giản, LR + tương tác** và **4 mô hình**, và **(4)** **demo trực tiếp 4 tab Dashboard tiếng Việt**.",
            ],
        },
        {
            "num": 2, "part": "INTRO", "title": "Lộ trình 3 phần & Thành viên Nhóm 02",
            "time": "0:25–0:50 (25s)", "speaker": "Dư Tấn Lên",
            "action": "Chỉ 3 thẻ màu bên trái (Phần 1/2/3), sau đó giới thiệu lướt 5 thành viên bên phải.",
            "paragraphs": [
                "Bài báo cáo gọn trong **10 phút** gồm 3 phần: **Phần 1 (Slide 3–6)** là cách xử lý dữ liệu thực tế; **Phần 2 (Slide 7–9)** là mô tả dữ liệu và phát hiện nghiệp vụ; **Phần 3 (Slide 10–16)** là bảng đánh giá 4 mô hình, demo thực tế Dashboard 4 tab và khuyến nghị hành động.",
                "Nhóm gồm 5 thành viên: em là **Dư Tấn Lên** (Nhóm trưởng), **Lê Thị Ngọc Lan**, **Huỳnh Thị Lam Linh**, **Võ Trúc Chi** và **Nguyễn Lương Vĩnh Chi** — cả 5 thành viên đều hoàn thành **100%** nhiệm vụ. Xin mời bạn **Lam Linh** mở đầu Phần 1.",
            ],
        },
        {
            "num": 3, "part": "P1", "title": "3 tệp CSV gốc & Lý do đổi từ Olist cũ",
            "time": "0:50–1:25 (35s)", "speaker": "Huỳnh Thị Lam Linh",
            "action": "Chỉ vào dòng xanh lá **DataCoSupplyChainDataset.csv**, sau đó chỉ sang biểu đồ so sánh bên phải.",
            "paragraphs": [
                "Cảm ơn anh Lên. Khi tải bộ DataCo gốc từ Kaggle về, trong thư mục có đúng **3 tệp CSV**: **(1) DataCoSupplyChainDataset.csv** (**91,5 MB**, **180.519 dòng × 53 cột**, phải đọc bằng mã hóa **latin1** để không lỗi dấu địa danh) — đây là **bảng chính duy nhất** nhóm xử lý; **(2) DescriptionDataCoSupplyChain.csv** (**53 dòng**) là bảng giải thích tên cột; **(3) tokenized_access_logs.csv** (**469.977 dòng**) là log xem web ẩn danh, **không có mã đơn hàng** nên không ghép được.",
                "Nhóm chuyển từ Olist cũ sang DataCo **không phải vì AP cao hơn** — **AP phụ thuộc rất mạnh vào tỷ lệ lớp** (Olist chỉ **4,3%** trễ vs DataCo **57,3%** trễ) nên so AP thô là không công bằng. Lý do thực tế là DataCo gói gọn trong 1 bảng chính và có tín hiệu rõ ràng tại thời điểm đặt đơn (**ΔAP = +0,281 vs +0,004**), phù hợp để minh họa trọn vẹn quy trình KHDL từ làm sạch → mô hình → Dashboard.",
            ],
        },
        {
            "num": 4, "part": "P1", "title": "Phễu làm sạch: 180.519 → 62.505 đơn sạch",
            "time": "1:25–2:00 (35s)", "speaker": "Huỳnh Thị Lam Linh",
            "action": "Chỉ từ trên xuống 4 bậc phễu bên trái, nhấn mạnh ô xanh **lỗi bẩn 2.855 đơn**, rồi chỉ 2 hình bên phải.",
            "paragraphs": [
                "Dữ liệu gốc lưu theo từng dòng sản phẩm nên 1 đơn mua 3 món sẽ lặp 3 dòng. Nhóm xử lý qua **4 bước thực tế**: đầu tiên kiểm tra **12 trường cấp đơn** thấy **0 mâu thuẫn**, gom gọn **180.519 dòng** về **65.752 đơn hàng duy nhất**.",
                "Bước quan trọng nhất: nhóm phát hiện **1.367 đơn bị hủy** (CANCELED, **2,08%**) và **1.488 đơn nghi gian lận** (SUSPECTED_FRAUD, **2,26%**) — tổng **2.855 / 65.752 đơn (4,34%)** — bị file gốc ghi nhầm là **đúng hạn (0)**. **Lưu ý phạm vi:** tại thời điểm đặt đơn chưa biết trước đơn nào sẽ hủy hay gian lận, nên kết quả **chỉ áp dụng cho 95,66% đơn hợp lệ ngoài hai nhóm này**. Cuối cùng, nhóm chia theo thời gian và tách **392 đơn** chưa giao xong ở ranh ngày → còn **62.505 đơn**.",
            ],
        },
        {
            "num": 5, "part": "P1", "title": "Lọc 53 cột → 17 thông tin CÓ THẬT lúc đặt đơn",
            "time": "2:00–2:30 (30s)", "speaker": "Huỳnh Thị Lam Linh",
            "action": "Chỉ ngang thanh màu 53 cột ở trên cùng, sau đó lướt 4 dòng bảng ngôn ngữ đời thường bên dưới.",
            "paragraphs": [
                "Quy tắc làm việc thực tế rất đơn giản: **muốn cảnh báo ngay khi khách vừa bấm 'Đặt hàng', ta chỉ được dùng thông tin đã có ngay lúc đó.** Trong **53 cột gốc**: nhóm **cấm 4 cột lộ đáp án** chỉ biết sau khi giao (Delivery Status trùng 100% nhãn, số ngày giao thực tế, ngày giao thực, trạng thái đơn); **bỏ 2 cột thiếu nặng** (Product Description trống **100%**, Order Zipcode trống **86,2%**); **bỏ 29 cột thừa/nhạy cảm** (email/mật khẩu bị che, ảnh, cột hằng số, lợi nhuận đối soát và 3.597 tên thành phố quá vụn).",
                "Kết quả giữ đúng **17 thông tin sạch tại lúc đặt đơn** (ngày giờ đặt, số món, tiền hàng, chiết khấu, gói giao, thanh toán, khu vực, ngành hàng chính) — hoàn toàn **0 ô bị thiếu**!",
            ],
        },
        {
            "num": 6, "part": "P1", "title": "Pipeline tự động 1 lệnh & Đóng gói cho App",
            "time": "2:30–2:55 (25s)", "speaker": "Huỳnh Thị Lam Linh",
            "action": "Chỉ sơ đồ trên cùng, lướt 4 thẻ quy trình, chỉ dải lệnh tối màu dưới đáy.",
            "paragraphs": [
                "Thay vì sửa tay bằng Excel, nhóm đóng gói toàn bộ quy trình vào **1 lệnh chạy duy nhất** (python src/pipeline_dataco.py): đọc file latin1 → gom cấp đơn & tạo biến → xử lý thiếu/chuẩn hóa chỉ học từ dữ liệu cũ Train → lưu chung bước xử lý và mô hình vào **models/*.joblib** có khóa kiểm tra **SHA256**.",
                "Nhờ vậy khi đưa đơn hàng mới vào Dashboard, kể cả gặp ngành hàng chưa từng thấy, ứng dụng vẫn chạy trơn tru và cho kết quả khớp tuyệt đối với lúc huấn luyện. Xin mời Thầy/Cô sang **Phần 2: Mô tả dữ liệu**.",
            ],
        },
        {
            "num": 7, "part": "P2", "title": "Chân dung đơn hàng, Ngành hàng & Nhóm phụ [TƯƠNG TÁC]",
            "time": "2:55–3:30 (35s)", "speaker": "Huỳnh Thị Lam Linh",
            "action": "Chỉ 4 thẻ KPI trên cùng, bảng Top 8 ngành hàng, rồi **BẤM LẦN LƯỢT 4 NÚT TAB**: Thị trường → Thanh toán → Khách hàng → Giá trị đơn.",
            "paragraphs": [
                "Mỗi đơn hàng DataCo trung bình có **2,75 dòng sản phẩm**, **5,84 món**, trị giá **503,1 USD** sau giảm giá với mức chiết khấu trung bình **10,2%**. Về ngành hàng, chỉ riêng 3 nhóm đầu (**Fan Shop, Apparel, Golf**) đã chiếm hơn **81%** toàn bộ đơn hàng.",
                "Em xin bấm thử 4 góc nhìn bên phải để đối chiếu với vạch đỏ **57,3%**: *(bấm Thị trường)* 5 vùng đều quanh **56,5%–57,7%**; *(bấm Thanh toán)* thẻ hay tiền mặt đều sát **56,7%–57,5%**; *(bấm Khách hàng)* cả 3 nhóm lệch chưa tới **0,6%**; *(bấm Giá trị đơn)* đơn 100 USD hay 1.000 USD đều trễ như nhau! Vậy **điều gì thực sự quyết định giao trễ?**",
            ],
        },
        {
            "num": 8, "part": "P2", "title": "Phát hiện đắt giá: Gói giao hàng × mốc 12:00 trưa",
            "time": "3:30–4:05 (35s)", "speaker": "Huỳnh Thị Lam Linh",
            "action": "Click phóng to **Hình trái** (cột Same Day 0% vs 100%) và chỉ **Hình phải** (bước nhảy tại 12:00), rồi lướt 4 thẻ gói giao hàng.",
            "paragraphs": [
                "Câu trả lời nằm trọn ở slide này — **phát hiện quan trọng nhất của dữ liệu thực tế**: • **First Class (15,3% đơn):** hứa giao 1 ngày nhưng thực tế luôn mất **2 ngày** → **trễ 100%**! • **Same Day (5,4% đơn):** đặt **trước 12:00 trưa** kịp trong ngày (**0% trễ**); chỉ cần qua **12:00 trưa** là **trễ 100%**! • **Second Class (19,5%):** hẹn 2 ngày nhưng thực tế giao 2–6 ngày (**~80% trễ**). • **Standard Class (59,8% — đông nhất):** hẹn 4 ngày, thực tế giao 2–6 ngày (**~39,8% trễ**).",
                "Chính vì mốc chốt **12:00 trưa**, tỷ lệ trễ toàn hệ thống bật thẳng từ **53,7% lúc 11h** lên **62,3% lúc 12h** chỉ trong đúng 1 giờ!",
            ],
        },
        {
            "num": 9, "part": "P2", "title": "37 tháng vận hành & 23 khu vực giao hàng",
            "time": "4:05–4:30 (25s)", "speaker": "Võ Trúc Chi",
            "action": "Chỉ biểu đồ tháng trên trái, biểu đồ chia Train/Val/Test dưới trái, và biểu đồ 23 vùng bên phải.",
            "paragraphs": [
                "Nhìn theo thời gian **37 tháng (2015–2018)**, cuối năm 2017 sản lượng đơn tăng vọt lên **hơn 2.000 đơn/tháng**, nhưng tỷ lệ trễ vẫn đi ngang quanh **56%–59%**. Nhìn theo **23 khu vực**, mức chênh lệch chỉ quanh **±3–4%** (Canada **52,6%** đến Central Africa **60,0%**). Như vậy giao trễ **không nằm ở riêng 1 mùa hay 1 vùng**, mà là vấn đề quy trình hứa SLA trên toàn hệ thống.",
                "Ở góc dưới trái là cách nhóm cắt thời gian 70/15/15: **Train 43.828 · Val 9.242 · Test 9.435 đơn**. Đáng chú ý ở tập Test xuất hiện **5 ngành hàng MỚI toanh (chiếm 48,2% Test)** — phép thử cực tốt cho tính thực tế của mô hình. Xin mời bạn **Ngọc Lan** sang Phần 3.",
            ],
        },
        {
            "num": 10, "part": "P3", "title": "Đối chứng Luật đơn giản, LR+tương tác & 4 mô hình",
            "time": "4:30–5:20 (50s)", "speaker": "Lê Thị Ngọc Lan",
            "action": "Chỉ thẳng vào **dòng Luật đơn giản** (**MCC 0,5062**), dòng **Random Forest ★** (**0,5047**), rồi chỉ bảng 2 dòng **LR + tương tác** (**AUC 0,7756**).",
            "paragraphs": [
                "Cảm ơn bạn Chi. Theo đúng góp ý của Thầy, nhóm đã bổ sung **baseline bằng Luật đơn giản** *(First Class, Second Class, hoặc Same Day ≥ 12h thì báo trễ)* và mô hình **LR + tương tác (mode × buổi, C=1,0)** chốt từ Validation để đối chứng công bằng trên **9.435 đơn Frozen Test**:",
                "• **Luật đơn giản:** **Acc 72,38% · Prec 89,75% · Rec 58,70% · Spec 90,91% · MCC 0,5062 · FP 364.** • **Random Forest ★ (τ=0,55):** **Acc 72,38% · Prec 89,48% · Rec 58,92% · Spec 90,61% · MCC 0,5047 · FP 376** — **khác biệt với Luật KHÔNG có ý nghĩa thống kê** (**ΔMCC = −0,0015 [−0,0039; +0,0007]**). • **LR + tương tác:** **AUC 0,7756 · AP 0,8585 · Log-Loss 0,5014 · Brier 0,1752** — **ngang/nhỉnh nhẹ RF (0,7735)** (**ΔAUC = +0,0021 [−0,004; +0,009]**) nhưng đơn giản và dễ giải thích hơn!",
                "Vậy **Học máy đóng góp thêm gì?** **(1)** Tự phát hiện quy luật 12:00 (luật chỉ viết được *sau* EDA); **(2)** xuất xác suất chuẩn hơn hẳn luật nhị phân (**Brier 0,175–0,178 vs 0,276**); và **(3)** tự mở rộng khi bổ sung dữ liệu vận hành thật.",
            ],
        },
        {
            "num": 11, "part": "P3", "title": "Đường cong đánh giá, Độ tin cậy & Chọn ngưỡng",
            "time": "5:20–6:00 (40s)", "speaker": "Nguyễn Lương Vĩnh Chi",
            "action": "Chỉ biểu đồ **ROC/PR** trái, **Calibration** phải, rồi chỉ mũi tên từ hộp **ĐỎ** sang hộp **XANH** dưới đáy.",
            "paragraphs": [
                "Ở **đồ thị ROC & PR bên trái**, đường xanh lá của Random Forest bám sát **mốc tham chiếu ước lượng từ tập Train (n = 43.828)** theo cặp (gói VC × buổi đặt) với **AUC = 0,7747** — nhóm gọi đúng bản chất là *mốc tham chiếu ước lượng* chứ không gọi quá mạnh là 'giới hạn Bayes' *(vì LR + tương tác đạt 0,7756 do dao động mẫu hữu hạn)*. Ở **biểu đồ độ tin cậy bên phải**, LR bám đường chéo sát nhất (lệch TB **1,8%**), RF hơi lệch (**4,5%**) nhưng **Brier** vẫn tốt (**0,178**).",
                "Dải đối chiếu dưới cùng cho thấy vì sao **chọn đúng ngưỡng quyết định sống còn**: nếu chạy theo cách tối ưu F1 thông thường (**τ = 0,25**), mô hình bắt hết đơn trễ nhưng **báo nhầm tới 3.793 đơn đúng hạn** khiến kho quá tải. Chuyển sang **τ_MCC = 0,55**, báo nhầm giảm **90%** (còn đúng **376 đơn**), tỷ lệ trúng vọt lên **89,5%**!",
            ],
        },
        {
            "num": 12, "part": "P3", "title": "Nhìn thẳng Top-K (không thổi phồng) & 0 rò rỉ",
            "time": "6:00–6:40 (40s)", "speaker": "Nguyễn Lương Vĩnh Chi",
            "action": "Chỉ bảng bóc tách **18,1% nhóm chắc chắn trễ** bên trái, rồi chỉ 2 cột **bỏ mode** rơi về 0,523 ở biểu đồ phải.",
            "paragraphs": [
                "Ở **biểu đồ Top-K bên trái**, nhóm **không thổi phồng** con số **'Top 10% đạt 100%'**: bảng bóc tách chỉ rõ trong 9.435 đơn Test có sẵn **1.708 đơn (18,10%)** thuộc 2 nhóm luôn trễ *(First Class 1.438 + Same Day ≥ 12h 270)*, nên **Top 10% đúng hết là điều dễ đạt** — cả LR, MLP lẫn Luật đều đạt 100%. Trong **79,37% nhóm bất định** (**7.489 đơn** Second + Standard), cả LR (**0,652**), RF (**0,650**) và Luật (**0,650**) đều ngang nhau; riêng **Standard Class** là **~0,50 (gần như ngẫu nhiên)**.",
                "Biểu đồ bên phải kiểm chứng tính trung thực: **bỏ gói giao hàng** thì cả RF lẫn LR rơi thẳng về **0,523** (**0 rò rỉ ẩn**); trước **5 ngành hàng MỚI toanh (48,2% Test)**, sai số vẫn giữ **0,177 ≈ 0,179**. Xin mời anh **Tấn Lên** sang phần **Demo Dashboard**.",
            ],
        },
        {
            "num": 13, "part": "P3", "title": "Demo Dashboard (Tab 1: Phân tích EDA)",
            "time": "6:40–7:25 (45s)", "speaker": "Dư Tấn Lên",
            "action": "Giới thiệu kiến trúc trên cùng, rồi *(nếu mở app thật streamlit run app/app.py)* làm đúng 4 bước ở khung phải!",
            "paragraphs": [
                "Cảm ơn bạn Vĩnh Chi. Toàn bộ dữ liệu sạch và 4 mô hình đã khóa SHA256 được đưa vào **Dashboard Streamlit tiếng Việt (4 tab)** hoàn toàn *chỉ đọc* — không huấn luyện lại khi bấm.",
                "Tại **Tab 1 — Phân tích EDA**, em thao tác nhanh 4 bước: **(1)** kéo thanh lọc riêng năm **2017** thấy sản lượng cuối năm vọt >2.000 đơn/tháng; **(2)** chọn riêng gói **Same Day**, biểu đồ lập tức tách đôi **0% sáng / 100% chiều**; **(3)** lọc thêm khu vực **Pacific Asia** để xem 4 thẻ KPI nhảy tức thì; và **(4)** bấm nút **Tải CSV** xuất thẳng bảng thống kê về mở bằng Excel.",
            ],
        },
        {
            "num": 14, "part": "P3", "title": "Demo Dashboard (Tab 2 & Tab 3: Top-K) [TƯƠNG TÁC]",
            "time": "7:25–8:10 (45s)", "speaker": "Dư Tấn Lên",
            "action": "Trên slide bấm lọc **Chỉ đơn cảnh báo (≥55%)** → **Đơn an toàn (<55%)**; nếu mở app thật kéo thử slider **K = 200**.",
            "paragraphs": [
                "**Tab 2** tổng hợp sẵn bảng điểm, 4 biểu đồ đối chứng và kiểm tra chéo. Còn **Tab 3 — Xếp hạng Top-K** là tab dùng trực tiếp cho vận hành kho hàng ngày: nhân viên có thể chọn tập Frozen Test hoặc **tải lên file CSV đơn hàng mới (17 cột)**.",
                "Hệ thống tự kiểm tra khóa **SHA256**, xếp giảm dần rủi ro, cho kéo thanh trượt **K** theo sức đóng gói mỗi ngày (ví dụ 200 đơn), rồi xuất file CSV gửi đội điều phối. Bảng bên phải là **11 mã đơn THẬT** trích từ Test — *(bấm lọc Đơn cảnh báo → Đơn an toàn)* Thầy/Cô thấy ngay cột thực tế khớp rất sát với xác suất mô hình!",
            ],
        },
        {
            "num": 15, "part": "P3", "title": "Demo Tab 4: Mô phỏng 1 đơn THẬT [ĐIỂM NHẤN!]",
            "time": "8:10–9:15 (65s)", "speaker": "Dư Tấn Lên",
            "action": "**BẤM TỪ TỪ** nút **Same Day · 09h sáng** (đợi 2s cho Hội đồng đọc **12,3%**) → rồi **BẤM Same Day · 14h chiều** (chỉ thẳng **88,2%** vs LR **47,8%**!) → bấm lướt First Class!",
            "paragraphs": [
                "Và đây là **Tab 4 — Mô phỏng 1 đơn hàng mới**, kết quả chạy **THẬT từ 4 file models/*.joblib** ngay lúc này! Em mời Thầy/Cô xem cùng **1 đơn hàng giống hệt nhau từng chi tiết** (Europe, Fan Shop, 3 món, 342 USD):",
                "• *(Bấm **Same Day · 09h sáng**)* Đặt lúc **9 giờ sáng** → Random Forest báo chỉ **12,3%** — **Dự kiến đúng hạn**! • *(Bấm **Same Day · 14h chiều**)* Bây giờ em **CHỈ ĐỔI mỗi giờ đặt sang 2 giờ chiều** → Random Forest bật ngay lên **88,2% — Cảnh báo giao trễ**, trong khi hồi quy Logistic thuần vẫn lúng túng ở **47,8%** vì không hiểu mốc 12:00! • *(Bấm **First Class · 10h sáng**)* Mọi mô hình học thật đều báo **>99%**!",
                "Trong app Streamlit thật có đủ 14 ô nhập tự do — lát nữa Thầy/Cô có thể cho nhóm bất kỳ đơn nào để thử trực tiếp ạ!",
            ],
        },
        {
            "num": 16, "part": "CLOSE", "title": "Kết luận, Hạn chế & Phạm vi áp dụng",
            "time": "9:15–10:00 (45s)", "speaker": "Dư Tấn Lên",
            "action": "Chỉ lần lượt 3 thẻ **Hạn chế mô phỏng · Phạm vi 95,66% · LR+tương tác**, cúi chào Hội đồng và giữ sẵn app Streamlit.",
            "paragraphs": [
                "Khép lại bài báo cáo, nhóm xin nêu rõ **3 kết luận trung thực & hạn chế quan trọng**: **01. Hạn chế dữ liệu mô phỏng:** các quy luật **0% / 100%** và phân phối đều **{2..6}** quá sạch → nhóm **không khuyến nghị doanh nghiệp thật sửa SLA** chỉ từ DataCo, mà cần kiểm chứng trên dữ liệu vận hành thật. **02. Phạm vi áp dụng:** tại lúc đặt đơn chưa biết đơn nào bị hủy (**2,08%**) hay nghi gian lận (**2,26%**), nên kết quả **chỉ áp dụng cho 95,66% đơn hợp lệ**. **03. Lựa chọn mô hình & hướng mở:** **LR + tương tác** (**AUC 0,7756**, dễ giải thích) ngang ngửa **RF (0,7735)** và ngang **Luật đơn giản** ở phân loại nhị phân — cần bổ sung tồn kho, thời tiết & hãng ship thật để ML vượt xa luật tay.",
                "Toàn bộ 7 góp ý của Thầy đã được nhóm tiếp thu đầy đủ. Nhóm 02 xin chân thành cảm ơn Thầy và Quý Hội đồng ạ!",
            ],
        },
    ]


def main() -> None:
    doc = Document()
    normal = doc.styles["Normal"]
    normal.font.name = FONT_BODY
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), FONT_BODY)
    normal.font.size = Pt(10.4)

    sec = doc.sections[0]
    sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.3); sec.bottom_margin = Cm(1.3)
    sec.left_margin = Cm(1.8); sec.right_margin = Cm(1.8)
    sec.header_distance = Cm(0.55); sec.footer_distance = Cm(0.55)

    hp = sec.header.paragraphs[0]; hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    set_run(hp.add_run("GR02 · KỊCH BẢN CẦM TAY 16 SLIDE THỰC TẾ & DEMO DASHBOARD (DATACO · 10:00)"), size=8.2, bold=True, color=NAVY)
    hp._p.get_or_add_pPr().append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="0F2E5C"/></w:pBdr>'))
    fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run(fp.add_run("Trang "), size=8.6, color=MUTED); add_field(fp, "PAGE", 8.6, MUTED)
    set_run(fp.add_run(" / "), size=8.6, color=MUTED); add_field(fp, "NUMPAGES", 8.6, MUTED)

    # ── TRANG 1: TỜ TRA CỨU NHANH ──
    p0 = doc.add_paragraph(); p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0.paragraph_format.space_after = Pt(2)
    set_run(p0.add_run("ĐẠI HỌC GIAO THÔNG VẬN TẢI TP.HCM · MÃ HP 012012710702 · GVHD: TS. TRẦN THẾ VINH"), size=9.0, bold=True, color=BLUE)
    p1 = doc.add_paragraph(); p1.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1.paragraph_format.space_after = Pt(2)
    set_run(p1.add_run("LỜI THOẠI THUYẾT TRÌNH CẦM TAY — BỘ 16 SLIDE THỰC TẾ & DEMO DASHBOARD"), size=14.6, bold=True, color=NAVY)
    p2 = doc.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER; p2.paragraph_format.space_after = Pt(8)
    set_run(p2.add_run("Đi kèm file: reports/slides_DataCo_ThucTe_Dashboard_GR02.html  ·  App: streamlit run app/app.py"), size=9.5, italic=True, color=MUTED)

    h1 = doc.add_paragraph(); h1.paragraph_format.space_after = Pt(3)
    set_run(h1.add_run("1. Phân công thời gian chuẩn 10 phút (đọc 1 người hoặc chia 5 người)"), size=10.8, bold=True, color=NAVY)
    add_compact_table(
        doc,
        ["Mốc giờ", "Slide", "Thành viên (100%)", "Nội dung chính", "Thời lượng"],
        [
            ["0:00 – 0:50", "S1 – S2", "**Dư Tấn Lên** (NT)", "Bìa, KPI, lộ trình 3 phần & 5 thành viên", "0:50"],
            ["0:50 – 2:55", "S3 – S6", "**Huỳnh Thị Lam Linh**", "3 CSV, phễu 62.505, lọc 53→17 cột, pipeline 1 lệnh", "2:05"],
            ["2:55 – 4:05", "S7 – S8", "**Huỳnh Thị Lam Linh**", "Đơn TB, 11 ngành, 4 tab EDA, SLA cutoff 12:00", "1:10"],
            ["4:05 – 4:30", "S9", "**Võ Trúc Chi**", "37 tháng, 23 vùng, cắt 70/15/15 & 5 ngành mới", "0:25"],
            ["4:30 – 5:20", "S10", "**Lê Thị Ngọc Lan**", "**Luật đơn giản, LR+tương tác & 4 mô hình**", "0:50"],
            ["5:20 – 6:40", "S11 – S12", "**Nguyễn Lương Vĩnh Chi**", "Mốc tham chiếu, bẫy F1, **bóc tách 18,1% luôn trễ**", "1:20"],
            ["6:40 – 9:15", "S13 – S15", "**Dư Tấn Lên** (NT)", "Demo Tab 1, Tab 2–3 (Top-K thật) & **Tab 4 (.joblib)**", "2:35"],
            ["9:15 – 10:00", "S16", "**Dư Tấn Lên** (NT)", "Hạn chế mô phỏng, **phạm vi 95,66%** & cảm ơn", "0:45"],
        ],
        widths=[2.2, 1.9, 3.8, 7.7, 1.8], font_size=8.6, center_cols={0, 1, 4}, left_cols={2, 3},
    )

    h2 = doc.add_paragraph(); h2.paragraph_format.space_before = Pt(3); h2.paragraph_format.space_after = Pt(3)
    set_run(h2.add_run("2. Bảng số liệu “bỏ túi” — nhìn 1 giây không bao giờ đọc nhầm"), size=10.8, bold=True, color=NAVY)
    add_compact_table(
        doc,
        ["Thông tin", "Số chuẩn", "Thông tin", "Số chuẩn"],
        [
            ["File CSV gốc", "**3 file** (chính 180.519×53)", "RF **τ_MCC = 0,55**", "Prec **89,48%** · Rec **58,92%**"],
            ["Phễu đơn sạch", "65.752 → **62.897** → **62.505**", "RF Spec / Bal.Acc / Acc", "**90,61%** / **74,77%** / **72,38%**"],
            ["Loại hủy/gian lận", "**2.855 / 65.752 (4,34%)**", "RF F1 / **MCC** / **FP**", "0,7106 / **0,5047** / **376 đơn**"],
            ["Luật đơn giản (Test)", "**MCC 0,5062** · FP **364**", "LR + tương tác (C=1,0)", "AUC **0,7756** · Brier **0,1752**"],
            ["Nhóm luôn trễ (Test)", "**1.708 đơn (18,10%)**", "Tab 4 demo Same Day", "09h: **12,3%** → 14h: **88,2%**"],
            ["Nhóm bất định (79,4%)", "AUC ≈ **0,65** (Std: **0,50**)", "Bỏ shipping_mode", "Rơi thẳng về **0,523** (0 rò rỉ)"],
        ],
        widths=[3.4, 5.3, 3.6, 5.1], font_size=8.6, left_cols={0, 1, 2, 3},
    )

    h3 = doc.add_paragraph(); h3.paragraph_format.space_before = Pt(3); h3.paragraph_format.space_after = Pt(3)
    set_run(h3.add_run("3. Phím tắt & Nút tương tác cần bấm khi thuyết trình"), size=10.8, bold=True, color=NAVY)
    add_compact_table(
        doc,
        ["Vị trí / Phím", "Tác dụng", "Lúc nào bấm?"],
        [
            ["**F** · **→ / ← / Space**", "Toàn màn hình · Chuyển slide", "Bật **F** trước khi chào Hội đồng"],
            ["**Click đồng hồ 10:00**", "Đếm ngược 10 phút (double-click reset)", "Bấm ngay lúc bắt đầu nói Slide 1"],
            ["**N** · **G** · **Click ảnh**", "Ghi chú · Lưới 16 slide · Phóng to ảnh", "Dùng **G** khi thầy/cô hỏi ngược slide cũ"],
            ["**Slide 7 (4 tab EDA)**", "Thị trường / Thanh toán / KH / Giá trị", "Bấm chuyển qua cả 4 để thấy đều ~57%"],
            ["**Slide 14 (Tab 3 mẫu)**", "Lọc 11 đơn thật (Cảnh báo / An toàn)", "Bấm đổi giữa ≥55% và <55%"],
            ["**Slide 15 (Tab 4 .joblib)**", "5 nút kịch bản đơn hàng chạy thật", "Bấm **Same Day 09h → 14h** (rất ấn tượng!)"],
        ],
        widths=[4.2, 6.2, 7.0], font_size=8.6, left_cols={0, 1, 2},
    )

    t_tip = doc.add_table(rows=1, cols=1); t_tip.alignment = WD_TABLE_ALIGNMENT.CENTER
    c = t_tip.cell(0, 0); set_shading(c, "FFFBEB"); set_margins(c, 50, 50, 95, 95)
    c._tc.get_or_add_tcPr().append(parse_xml(
        f'<w:tcBorders {nsdecls("w")}><w:left w:val="single" w:sz="22" w:space="0" w:color="D97706"/>'
        f'<w:top w:val="single" w:sz="4" w:space="0" w:color="FDE68A"/>'
        f'<w:right w:val="single" w:sz="4" w:space="0" w:color="FDE68A"/>'
        f'<w:bottom w:val="single" w:sz="4" w:space="0" w:color="FDE68A"/></w:tcBorders>'
    ))
    set_tbl_col_widths(t_tip, [17.4])
    pt = c.paragraphs[0]; pt.paragraph_format.space_after = Pt(0); pt.paragraph_format.line_spacing = 1.2
    set_run(pt.add_run("Mẹo cầm tay: "), size=9.2, bold=True, color=AMBER)
    add_rich_runs(pt, "In **A4 · Dọc · 2 mặt** rồi bấm ghim góc trái — tổng gọn gàng dễ lật, chuẩn bị sẵn 1 tab trình duyệt mở **streamlit run app/app.py** bên cạnh để demo tự do khi Hội đồng yêu cầu!", size=9.2, color=DARK)

    # ── TRANG GIỮA: 16 THẺ SLIDE ──
    doc.add_page_break()
    for s in get_slides():
        add_slide_card(doc, s)

    # ── TRANG CUỐI: TỜ CỨU NGUY HỎI–ĐÁP ──
    doc.add_page_break()
    pqa = doc.add_paragraph(); pqa.alignment = WD_ALIGN_PARAGRAPH.CENTER; pqa.paragraph_format.space_after = Pt(3)
    set_run(pqa.add_run("TỜ CỨU NGUY HỎI–ĐÁP THỰC TẾ (TRẢ LỜI NHANH 1–2 CÂU)"), size=13.4, bold=True, color=NAVY)
    pqa2 = doc.add_paragraph(); pqa2.alignment = WD_ALIGN_PARAGRAPH.CENTER; pqa2.paragraph_format.space_after = Pt(8)
    set_run(pqa2.add_run("In ngay trang cuối để lật xem khi giảng viên phản biện — nhớ nhấn phím G để nhảy về slide tương ứng"), size=9.3, italic=True, color=MUTED)

    add_compact_table(
        doc,
        ["Câu hỏi hay gặp (slide mở nhanh)", "Đáp án ngắn, chắc chắn & trung thực"],
        [
            ["**1. Bộ dữ liệu có bao nhiêu file CSV, sao không dùng file log?**\n*Mở Slide 3*",
             "Có **3 file CSV**: bảng chính **180.519×53**, bảng từ điển **53 dòng**, và log web **469.977 dòng**. File log web **không có mã Order Id/Customer Id** nên không thể nối 1-1 với đơn hàng giao trễ."],
            ["**2. Sao Recall của Random Forest chỉ có 58,92%? Có ảnh hưởng gì không?**\n*Mở Slide 8 & 10*",
             "**Không ảnh hưởng!** Vì RF đã bắt gần trọn 100% đơn trễ của **First Class (1.438) + Same Day chiều (270) + Second Class (1.479) = 3.187 đơn (58,70%)**, khớp sát **mốc tham chiếu ước lượng từ Train**! Gần như toàn bộ **2.230 đơn bỏ sót (FN)** nằm ở **Standard Class** (tỷ lệ trễ ngẫu nhiên **39,7% < 0,55**) — kéo Recall lên 100% làm báo nhầm vọt ×10 (**376 → 3.793**)!"],
            ["**3. Học máy đóng góp thêm gì khi Luật đơn giản đạt MCC = 0,5062?**\n*Mở Slide 10*",
             "Ở phân loại nhị phân, RF (**0,5047**) ngang Luật (**ΔMCC = −0,0015**, không có ý nghĩa). Đóng góp thật của ML: **(1)** tự học mốc 12:00 (luật viết *sau* EDA), **(2)** xuất xác suất chuẩn (**Brier 0,175–0,178 vs 0,276**), và **(3)** tự thích nghi khi có thêm dữ liệu thật."],
            ["**4. Sao không dùng luôn LR + tương tác thay cho RF?**\n*Mở Slide 10 & 11*",
             "Đúng ạ! **LR + tương tác (mode × buổi)** đạt **AUC 0,7756, Brier 0,1752**, ngang RF (**0,7735**, ΔAUC Bootstrap chứa 0) nhưng **dễ giải thích hơn** — nhóm giữ song song cả hai để Hội đồng đối chiếu!"],
            ["**5. Có phải Top 10% đạt 100% là thành tích riêng của RF?**\n*Mở Slide 12*",
             "**Không ạ!** Có tới **1.708 / 9.435 đơn (18,10%)** vốn luôn trễ (*First + SameDay ≥12h*) nên cả **LR, MLP và Luật** đều đạt 100% ở Top 10%."],
            ["**6. Làm sao chứng minh nhóm không bị rò rỉ dữ liệu?**\n*Mở Slide 5 & 12*",
             "Ba lớp khóa: **(1)** loại sạch 4 cột hậu nghiệm & lọc 392 đơn chưa giao xong ở biên ngày; **(2)** chia theo thời gian 70/15/15 khóa **SHA256**; **(3)** bỏ **shipping_mode** thì AUC rơi thẳng về **0,523** (chứng minh 0 rò rỉ ẩn!)."],
            ["**7. Khi nhập đơn hàng mới trên Tab 4 có sợ lệch với lúc huấn luyện?**\n*Mở Slide 6 & 15*",
             "Không! Cả bước điền thiếu, chuẩn hóa thang đo, mã hóa chữ và mô hình đều được đóng gói chung vào **1 file .joblib** duy nhất. Dashboard chỉ gọi dự đoán (**read-only**), đã kiểm thử tự động **pytest 20/20 passed**."],
        ],
        widths=[6.0, 11.4], font_size=9.1, left_cols={0, 1}, header_bg="047857",
    )

    p_end = doc.add_paragraph(); p_end.alignment = WD_ALIGN_PARAGRAPH.CENTER; p_end.paragraph_format.space_before = Pt(12)
    set_run(p_end.add_run("CHÚC NHÓM 02 BẢO VỆ THẬT TỰ TIN, MƯỢT MÀ VÀ ĐẠT ĐIỂM CAO!"), size=10.8, bold=True, color=NAVY)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"SAVED: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
