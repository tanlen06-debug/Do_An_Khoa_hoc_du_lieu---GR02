"""Kiểm thử tĩnh Notebook FINAL trình bày GR02.

Không chạy Olist/Train/Test trong CI. Chỉ kiểm tra cú pháp, nguồn cell gốc,
thứ tự khối và việc không lưu output cũ.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "notebooks" / "06_FINAL_thuyet_trinh_GR02.ipynb"
INTRO = ROOT / "reports" / "FINAL_GIOI_THIEU_5W1H_AI_GR02.md"

EXPECTED_SECTIONS = [
    "# GIAI ĐOẠN 1.",
    "# GIAI ĐOẠN 2.",
    "# GIAI ĐOẠN 3A.",
    "# GIAI ĐOẠN 3B.",
    "# GIAI ĐOẠN 4.",
    "# GIAI ĐOẠN 5.",
    "# GIAI ĐOẠN 6.",
    "# GIAI ĐOẠN 7.",
    "# KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN",
]


def _load() -> dict:
    with FINAL.open(encoding="utf-8") as handle:
        return json.load(handle)


def _source(cell: dict) -> str:
    text = cell.get("source", "")
    return "".join(text) if isinstance(text, list) else text


def test_final_structure_and_markdown() -> None:
    notebook = _load()
    assert notebook["nbformat"] == 4
    assert notebook["nbformat_minor"] == 5
    cells = notebook["cells"]
    assert len(cells) >= 200
    assert len({c["id"] for c in cells}) == len(cells)
    assert all(isinstance(c["metadata"], dict) for c in cells)

    for cell in cells:
        if cell["cell_type"] == "code":
            assert cell["execution_count"] is None
            assert cell["outputs"] == []
        else:
            assert cell["cell_type"] == "markdown"

    full_text = "\n".join(_source(c) for c in cells if c["cell_type"] == "markdown")
    assert "Workflow sử dụng AI" in full_text
    assert "What – Nghiên cứu gì?" in full_text
    assert "Why – Vì sao?" in full_text
    assert "Where – Dữ liệu ở đâu?" in full_text
    assert "When – Dự đoán lúc nào?" in full_text
    assert "How – Làm thế nào?" in full_text
    assert "Precision@K" in full_text
    assert "Average Precision" in full_text
    assert "Random Forest" in full_text
    assert "Dummy Classifier" in full_text
    assert "MLP" in full_text

    indices = [next(i for i, c in enumerate(cells) if _source(c).startswith(h)) for h in EXPECTED_SECTIONS]
    assert indices == sorted(indices)

    intro = INTRO.read_text(encoding="utf-8")
    assert "https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce" in intro
    assert "https://doi.org/" in intro
    assert "AI" in intro


def test_final_code_compiles_without_running_models() -> None:
    notebook = _load()
    code_cells = [c for c in notebook["cells"] if c["cell_type"] == "code"]
    for cell in code_cells:
        # Syntax-only: no model fits, no data downloads, no Test labels opened.
        compile(_source(cell), f"FINAL/{cell['id']}", "exec")


def test_original_code_sources_match_member_notebooks() -> None:
    notebook = _load()
    source_cache = {}
    num_original = 0
    num_dynamic = 0
    for cell in notebook["cells"]:
        if cell["cell_type"] != "code":
            continue
        meta = cell["metadata"]
        if meta.get("gr02_original_code"):
            origin = meta["gr02_source"]
            src_path = origin["notebook"]
            if src_path not in source_cache:
                source_cache[src_path] = json.loads(
                    (ROOT / src_path).read_text(encoding="utf-8")
                )
            src_index = origin["cell_index"]
            original = source_cache[src_path]["cells"][src_index]
            assert original["cell_type"] == "code"
            assert _source(cell) == _source(original)
            num_original += 1
        elif meta.get("gr02_generated"):
            num_dynamic += 1

    assert num_original == 73, f"Số cell nguồn khác dự kiến: {num_original}"
    assert num_dynamic >= 16
