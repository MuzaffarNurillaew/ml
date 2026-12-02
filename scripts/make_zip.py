"""Build the submission zip MLDA.CW1.17920.zip: the report, the four notebooks, the dataset and
what the notebooks need to run (src/, scripts/, the small data files, requirements, lockfile).

Usage: uv run python scripts/make_zip.py      (or: make zip, after make report)
"""

import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ZIP = ROOT / "MLDA.CW1.17920.zip"

files = [ROOT / "build" / "report.docx", ROOT / "data" / "college_grads_2023.zip",
         ROOT / "requirements.txt", ROOT / "pyproject.toml", ROOT / "uv.lock", ROOT / "Makefile", ROOT / "README.md"]
files += sorted((ROOT / "notebooks").glob("*.ipynb"))
files += sorted((ROOT / "src").glob("*.py")) + sorted((ROOT / "scripts").glob("*.py"))
files += sorted((ROOT / "data").glob("*.csv")) + sorted((ROOT / "data").glob("*.json"))
files = [f for f in files if f.name != "nscg.csv"]  # regenerated from the dataset zip by `make columns`

for f in files:
    assert f.exists(), f"missing {f.relative_to(ROOT)} (run make report first?)"

with zipfile.ZipFile(ZIP, "w", zipfile.ZIP_DEFLATED) as z:
    for f in files:
        z.write(f, f.relative_to(ROOT))
print({"zip": ZIP.name, "files": len(files), "MB": round(ZIP.stat().st_size / 1e6, 1)})
