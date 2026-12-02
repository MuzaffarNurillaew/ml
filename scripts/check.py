"""Fast pre-commit check: every notebook fully executed without errors, no placeholder text,
and every figure the report uses exists.

Usage: uv run python scripts/check.py      (or: make check)
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLACEHOLDER = re.compile(r"TODO|TBD|placeholder|filled in after|after the run", re.IGNORECASE)
problems = []

for notebook in sorted((ROOT / "notebooks").glob("*.ipynb")):
    cells = json.loads(notebook.read_text())["cells"]
    for number, cell in enumerate(cells):
        source = "".join(cell["source"])
        if PLACEHOLDER.search(source):
            problems.append(f"{notebook.name} cell {number}: placeholder text")
        if cell["cell_type"] != "code" or not source.strip():
            continue
        if cell["execution_count"] is None:
            problems.append(f"{notebook.name} cell {number}: not executed")
        for output in cell["outputs"]:
            if output["output_type"] == "error":
                problems.append(f"{notebook.name} cell {number}: error {output['ename']}")

for section in sorted((ROOT / "report").glob("*.md")):
    text = section.read_text()
    if PLACEHOLDER.search(text):
        problems.append(f"{section.name}: placeholder text")
    for figure in re.findall(r"\]\((figures/[^)]+)\)", text):
        if not (ROOT / "report" / figure).exists():
            problems.append(f"{section.name}: missing {figure}")

print("\n".join(problems) or "check: all good")
sys.exit(1 if problems else 0)
