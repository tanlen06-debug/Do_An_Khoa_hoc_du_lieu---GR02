"""Thực thi tuần tự toàn bộ code cell của `06_FINAL_tong_hop_do_an.ipynb` (không cần Tornado/SSL).

Ghi lại trung thực:
- stdout (output_type='stream', name='stdout')
- IPython.display.Image -> output_type='display_data' (image/png base64)
- IPython.display.Markdown -> output_type='display_data' (text/markdown)
- pandas DataFrame / Styler -> output_type='display_data' (text/html + text/plain)
Và dừng ngay nếu có bất kỳ exception nào (zero error tracebacks).
"""
from __future__ import annotations

import base64
import contextlib
import io
import json
from pathlib import Path

import IPython.display as ipd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
NB_PATH = ROOT / "notebooks" / "06_FINAL_tong_hop_do_an.ipynb"


def main() -> None:
    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    ns: dict = {"__name__": "__main__"}
    exec_counter = 0

    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        exec_counter += 1
        outputs: list[dict] = []
        buf = io.StringIO()

        def _flush_stdout() -> None:
            text = buf.getvalue()
            if text:
                outputs.append({
                    "output_type": "stream",
                    "name": "stdout",
                    "text": text.splitlines(keepends=True),
                })
                buf.seek(0)
                buf.truncate(0)

        def _capture_display(*objs, **kwargs) -> None:
            del kwargs
            _flush_stdout()
            for obj in objs:
                if isinstance(obj, ipd.Image):
                    raw = obj.data if obj.data is not None else Path(obj.filename).read_bytes()
                    b64 = base64.b64encode(raw).decode("ascii")
                    outputs.append({
                        "output_type": "display_data",
                        "data": {
                            "image/png": b64,
                            "text/plain": ["<IPython.core.display.Image object>"],
                        },
                        "metadata": {"image/png": {"width": obj.width}} if getattr(obj, "width", None) else {},
                    })
                elif isinstance(obj, ipd.Markdown):
                    md_text = str(obj.data)
                    outputs.append({
                        "output_type": "display_data",
                        "data": {
                            "text/markdown": md_text.splitlines(keepends=True),
                            "text/plain": md_text.splitlines(keepends=True),
                        },
                        "metadata": {},
                    })
                elif hasattr(obj, "to_html"):
                    html_str = obj.to_html()
                    plain_str = repr(obj)
                    if hasattr(obj, "data") and isinstance(obj.data, pd.DataFrame):
                        plain_str = obj.data.to_string(index=False)
                    elif isinstance(obj, pd.DataFrame):
                        plain_str = obj.to_string(index=False)
                    outputs.append({
                        "output_type": "display_data",
                        "data": {
                            "text/html": html_str.splitlines(keepends=True),
                            "text/plain": plain_str.splitlines(keepends=True),
                        },
                        "metadata": {},
                    })
                else:
                    s = str(obj)
                    outputs.append({
                        "output_type": "display_data",
                        "data": {"text/plain": s.splitlines(keepends=True)},
                        "metadata": {},
                    })

        orig_display = ipd.display
        ipd.display = _capture_display
        ns["display"] = _capture_display
        src = "".join(cell["source"]) if isinstance(cell["source"], list) else cell["source"]
        try:
            with contextlib.redirect_stdout(buf):
                exec(compile(src, f"06_FINAL::cell-{exec_counter}", "exec"), ns)
            _flush_stdout()
        finally:
            ipd.display = orig_display

        cell["execution_count"] = exec_counter
        cell["outputs"] = outputs
        print(f"  [OK] Executed code cell #{exec_counter} ({len(outputs)} outputs)")

    NB_PATH.write_text(json.dumps(nb, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"HOÀN TẤT THỰC THI {exec_counter} CODE CELL -> {NB_PATH}")


if __name__ == "__main__":
    main()
