"""Kiểm tra tính nhất quán tĩnh cho notebook FINAL và tài liệu giới thiệu GR02 (DataCo)."""
from __future__ import annotations

import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "notebooks" / "06_FINAL_tong_hop_do_an.ipynb"
INTRO = ROOT / "docs" / "FINAL_GIOI_THIEU.md"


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
    for token in ("WHAT", "WHY", "WHERE", "WHEN", "HOW", "AI WORKFLOW", "DataCo", "Top-K", "Random Forest"):
        assert token in markdown, f"Missing token in FINAL notebook: {token}"


def test_final_code_is_valid_and_has_no_stale_outputs() -> None:
    nb = _read(FINAL)
    for cell in nb["cells"]:
        if cell["cell_type"] == "code":
            assert cell["execution_count"] is None
            assert cell["outputs"] == []
            ast.parse(_source(cell), filename=f"FINAL::{cell.get('id')}")

    intro = INTRO.read_text(encoding="utf-8")
    assert "WHAT" in intro and "WHY" in intro and "HOW" in intro
    assert "https://www.kaggle.com/datasets/shashwatwork/dataco-smart-supply-chain-for-big-data-analysis" in intro
    assert "Random Forest" in intro and "Logistic Regression" in intro and "MLP" in intro
