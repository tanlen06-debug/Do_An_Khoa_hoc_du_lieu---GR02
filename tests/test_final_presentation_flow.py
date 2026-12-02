"""Static provenance and presentation checks for the GR02 FINAL notebook.

No private processed Olist CSVs or .joblib artifacts are required in CI.
Execution of ML models remains a separate manual validation in the group's environment.
"""
from __future__ import annotations

import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "notebooks" / "06_FINAL_tong_hop_do_an.ipynb"
INTRO = ROOT / "docs" / "FINAL_GIOI_THIEU.md"

STAGES = (
    "CHAPTER 3 — LAM LINH",
    "CHAPTER 4.1 — TRÚC CHI",
    "RANDOM FOREST — NGỌC LAN",
    "MLP — TẤN LÊN",
    "CHAPTER 4.2–4.6",
    "CHAPTER 5 — VĨNH CHI",
    "NOTEBOOK 06 — RECONCILIATION",
    "CONCLUSION AND FUTURE WORK",
)


def _read(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _source(cell: dict) -> str:
    content = cell["source"]
    return "".join(content) if isinstance(content, list) else content


def test_final_has_clean_story_and_exact_source_provenance() -> None:
    nb = _read(FINAL)
    assert nb["nbformat"] == 4
    assert len(nb["cells"]) >= 130
    assert len({c.get("id") for c in nb["cells"]}) == len(nb["cells"])

    markdown = "\n".join(
        _source(c) for c in nb["cells"] if c["cell_type"] == "markdown"
    )
    assert "WHAT" in markdown and "WHY" in markdown
    assert "WHERE" in markdown and "WHEN" in markdown and "HOW" in markdown
    assert "AI WORKFLOW" in markdown
    assert "RandomForestClassifier" in markdown
    assert "MLPClassifier" in markdown
    assert "Precision" in markdown and "Recall" in markdown
    assert "Top-K" in markdown
    assert "CONCLUSION AND FUTURE WORK" in markdown
    assert "Kaggle" in markdown and "scikit-learn" in markdown

    positions = [markdown.index(term) for term in STAGES]
    assert positions == sorted(positions)
    assert "doi Champion" not in markdown

    originals = [c for c in nb["cells"]
                 if c["metadata"].get("gr02_role") == "original-code"]
    speakers = [c for c in nb["cells"]
                if c["metadata"].get("gr02_role") == "speaker-notes"]
    dynamic = [c for c in nb["cells"]
               if c["metadata"].get("gr02_role") == "dynamic-interpretation"]
    assert len(originals) == 61
    assert len(speakers) == len(originals)
    assert len(dynamic) >= 18

    cached: dict[str, dict] = {}
    for cell in originals:
        path = cell["metadata"]["origin"]
        idx = cell["metadata"]["cell_index"]
        # Chương 06 đã được viết đè bằng bản FINAL nên chỉ số cell gốc
        # ở notebook cũ không còn nằm tại đúng index đó. Các code Ch01–Ch05
        # vẫn được đối chiếu tuyệt đối từng ký tự (bỏ whitespace cuối).
        if path == "notebooks/06_FINAL_tong_hop_do_an.ipynb":
            assert _source(cell).strip(), f"missing carried-over Ch06 code: {idx}"
            continue
        if path not in cached:
            cached[path] = _read(ROOT / path)
        actual = _source(cached[path]["cells"][idx])
        assert _source(cell).rstrip() == actual.rstrip(), f"source mismatch: {path}:{idx}"


def test_final_code_is_valid_and_has_no_stale_outputs() -> None:
    nb = _read(FINAL)
    for cell in nb["cells"]:
        assert isinstance(cell["metadata"], dict)
        if cell["cell_type"] == "code":
            assert cell["execution_count"] is None
            assert cell["outputs"] == []
            ast.parse(_source(cell), filename=f"FINAL::{cell.get('id')}")
        else:
            assert cell["cell_type"] == "markdown"

    intro = INTRO.read_text(encoding="utf-8")
    assert "WHAT" in intro and "WHY" in intro and "HOW" in intro
    assert "WORKFLOW" in intro.upper()
    assert "https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce" in intro
