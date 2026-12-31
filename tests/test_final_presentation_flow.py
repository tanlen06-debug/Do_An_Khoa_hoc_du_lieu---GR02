"""Kiểm tra tính nhất quán tĩnh cho notebook FINAL và tài liệu giới thiệu GR02 (DataCo)."""
from __future__ import annotations

import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "notebooks" / "06_FINAL_tong_hop_do_an.ipynb"
INTRO = ROOT / "docs" / "FINAL_GIOI_THIEU.md"
ALLOWED_OUTPUT_TYPES = {
    "stream", "display_data", "execute_result", "update_display_data"
}


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _source(cell: dict) -> str:
    content = cell["source"]
    return "".join(content) if isinstance(content, list) else content


def test_final_notebook_covers_dataco_story() -> None:
    nb = _read(FINAL)
    assert nb["nbformat"] == 4
    markdown = "\n".join(
        _source(c) for c in nb["cells"] if c["cell_type"] == "markdown"
    )
    for token in (
        "WHAT", "WHY", "WHERE", "WHEN", "HOW", "AI WORKFLOW",
        "DataCo", "Top-K", "Random Forest", "Logistic Regression", "MLP",
        "Mốc tham chiếu", "Luật đơn giản", "MCC", "Ablation", "Nhận xét phản biện",
    ):
        assert token in markdown, f"Missing token in FINAL notebook: {token}"


def test_final_code_is_valid_and_has_no_error_outputs() -> None:
    nb = _read(FINAL)
    for cell in nb["cells"]:
        if cell["cell_type"] == "code":
            ast.parse(_source(cell), filename=f"FINAL::{cell.get('id')}")
            count = cell.get("execution_count")
            outputs = cell.get("outputs", [])
            assert count is None or (type(count) is int and count >= 1)
            assert count is not None or not outputs
            for out in outputs:
                assert out.get("output_type") in ALLOWED_OUTPUT_TYPES, (
                    f"Lỗi output trong FINAL notebook: {out.get('output_type')!r}"
                )

    intro = INTRO.read_text(encoding="utf-8")
    assert "WHAT" in intro and "WHY" in intro and "HOW" in intro
    assert "https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis" in intro
    assert "Random Forest" in intro and "Logistic Regression" in intro and "MLP" in intro
