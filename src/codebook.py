"""Turn the NSCG 2023 coded columns into readable names and labels.

The raw CSV stores every answer as a short code (e.g. JOBSATIS = "1").
The survey ships two documentation files that explain them:
  - Dpcg23.xlsx : one row per column -> plain-English description
  - Ldpcg23.sps : SPSS "VALUE LABELS" block -> what each code means
This module parses both so the notebook and the app can show labels.
"""

import re
from pathlib import Path

import pandas as pd

RAW_DIR = Path(__file__).resolve().parents[1] / "data" / "raw" / "pcg23Public"


def load_descriptions() -> pd.DataFrame:
    """Column name -> description, exact survey question and who was asked (domain)."""
    d = pd.read_excel(RAW_DIR / "Dpcg23.xlsx", dtype=str)
    return d[["SAS_NAME", "DESCRIPTION", "QUESTION", "DOMAIN"]].rename(columns={"SAS_NAME": "column"})


def load_value_labels() -> dict[str, dict[str, str]]:
    """{column: {code: label}} parsed from the SPSS syntax file."""
    text = (RAW_DIR / "Ldpcg23.sps").read_text(encoding="latin-1")
    block = text.split("VALUE LABELS", 1)[1]
    labels: dict[str, dict[str, str]] = {}
    current = None
    for line in block.splitlines():
        line = line.strip()
        # a new variable starts with "/NAME" (the first one has no slash)
        m = re.fullmatch(r"/?([A-Z0-9_]+)", line)
        if m:
            current = m.group(1)
            labels[current] = {}
            continue
        # a code line looks like:  "1"   "1: Very satisfied"
        m = re.fullmatch(r'"([^"]*)"\s+"[^:"]*:?\s*([^"]*)"', line)
        if m and current:
            labels[current][m.group(1).strip()] = m.group(2).strip()
    return labels


def write_codebook(path: Path = RAW_DIR.parent / "codebook.csv") -> pd.DataFrame:
    """Save one row per (column, code, label) for quick lookup in a spreadsheet."""
    desc = load_descriptions().set_index("column")
    labels = load_value_labels()
    rows = []
    for col in desc.index:
        codes = labels.get(col, {})
        if not codes:
            rows.append((col, desc.at[col, "DESCRIPTION"], desc.at[col, "DOMAIN"], "", "(numeric)", desc.at[col, "QUESTION"]))
        for code, label in codes.items():
            rows.append((col, desc.at[col, "DESCRIPTION"], desc.at[col, "DOMAIN"], code, label, desc.at[col, "QUESTION"]))
    out = pd.DataFrame(rows, columns=["column", "description", "domain", "code", "label", "question"])
    out.to_csv(path, index=False)
    return out


if __name__ == "__main__":
    cb = write_codebook()
    print(f"{cb.column.nunique()} columns, {len(cb)} rows -> data/raw/codebook.csv")
