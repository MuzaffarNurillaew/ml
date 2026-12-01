"""Extract the official occupation codes and labels from the NSCG codebook source.

Source: data/pcg23Public/Ldpcg23.sps, the SPSS value labels shipped with the survey
(parsed by src/codebook.py).
Output: data/occupations.csv, one row per code:
  code   - N3OCPRNG: 2-digit minor group (39 in the data), or N3OCPR: 6-digit occupation (129)
  level  - "group" or "occupation"
  label  - the official label

Usage: uv run python scripts/extract_occupations.py      (or: make occupations)
"""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.codebook import load_value_labels  # noqa: E402

CSV_PATH = ROOT / "data" / "pcg23Public" / "epcg23.csv"
OUT_PATH = ROOT / "data" / "occupations.csv"

# column in the data file -> level name
LEVELS = {"N3OCPRNG": "group", "N3OCPR": "occupation"}


def extract() -> pd.DataFrame:
    labels = load_value_labels()
    rows = []
    for column, level in LEVELS.items():
        for code, label in labels[column].items():
            if "skip" in label.lower():  # 'Logical Skip' is a missing-value code, not an occupation
                continue
            rows.append((code, level, label))
    return pd.DataFrame(rows, columns=["code", "level", "label"])


def check(occupations: pd.DataFrame) -> None:
    """The extracted codes must agree with each other and with the data file."""
    groups = set(occupations.loc[occupations["level"] == "group", "code"])
    detailed = set(occupations.loc[occupations["level"] == "occupation", "code"])
    assert occupations["code"].is_unique, "a code is used at two levels"
    assert all(c[:2] in groups for c in detailed), "an occupation is outside every group"

    data = pd.read_csv(CSV_PATH, dtype=str, usecols=list(LEVELS))
    for column, level in LEVELS.items():
        in_data = set(data[column].dropna()) - {"98", "999989"}  # skip codes
        known = groups if level == "group" else detailed
        assert in_data <= known, f"{column}: codes in the data but not in the codebook: {sorted(in_data - known)}"
        print(f"{level}: {len(known)} in the codebook, {len(in_data)} in the data")


if __name__ == "__main__":
    occupations = extract()
    check(occupations)
    occupations.to_csv(OUT_PATH, index=False)
    print(f"{len(occupations)} codes -> {OUT_PATH.relative_to(ROOT)}")
