"""Select and rename the survey columns, once.

Reads data/column_names.csv (survey column -> our snake_case name, plus its topic) and the
raw survey file, keeps exactly those columns under their new names and saves data/nscg.csv.
From here on the pipeline, the notebook and the app use only the new names.

Usage: uv run python scripts/rename_columns.py      (or: make columns)
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CSV_PATH = ROOT / "data" / "pcg23Public" / "epcg23.csv"
NAMES_PATH = ROOT / "data" / "column_names.csv"
OUT_PATH = ROOT / "data" / "nscg.csv"


def rename_columns() -> pd.DataFrame:
    names = pd.read_csv(NAMES_PATH, dtype=str)
    assert names["column"].is_unique, "a survey column is listed twice"
    assert names["name"].is_unique, "two columns share a name"
    assert names["name"].str.fullmatch(r"[a-z][a-z0-9_]*").all(), "names must be snake_case"

    header = pd.read_csv(CSV_PATH, nrows=0).columns
    missing = set(names["column"]) - set(header)
    assert not missing, f"not in the survey file: {sorted(missing)}"

    # Read as text: codes such as '09' or 'L' must stay exactly as they are
    df = pd.read_csv(CSV_PATH, dtype=str, usecols=list(names["column"]))[list(names["column"])]
    return df.rename(columns=dict(zip(names["column"], names["name"])))


if __name__ == "__main__":
    df = rename_columns()
    df.to_csv(OUT_PATH, index=False)
    print(f"{df.shape[0]} rows x {df.shape[1]} columns -> {OUT_PATH.relative_to(ROOT)}")
