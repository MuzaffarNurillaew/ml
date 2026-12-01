"""Read the NSCG data dictionary (Dpcg23.xlsx) and save it as a plain CSV.

The Excel file has one sheet with one row per column of epcg23.csv (548 rows).
Output: data/metadata.csv, one row per variable, with readable column names.

Usage: uv run python scripts/fetch_metadata.py      (or: make metadata)
"""

import warnings
from pathlib import Path

import pandas as pd

RAW_DIR = Path(__file__).resolve().parents[1] / "data"
XLSX_PATH = RAW_DIR / "pcg23Public" / "Dpcg23.xlsx"
CSV_PATH = RAW_DIR / "pcg23Public" / "epcg23.csv"
OUT_PATH = RAW_DIR / "metadata.csv"

# Names in the Excel header -> names we use
RENAME = {
    "SAS_NAME": "column",         # name of the column in epcg23.csv
    "DESCRIPTION": "description",  # short label
    "QUESTION": "question",        # exact survey question
    "DOMAIN": "domain",            # who was asked (e.g. only people who were working)
    "SAS_FMT": "format",           # name of the SAS value-label set (blank for numeric columns)
    "SOURCE": "source",            # questionnaire item or how the value was derived
    "SESTAT_NAME": "sestat_name",  # long name used in the SESTAT database
}


def fetch_metadata() -> pd.DataFrame:
    with warnings.catch_warnings():
        # the xlsx has no default style; openpyxl warns but reads it fine
        warnings.simplefilter("ignore", UserWarning)
        raw = pd.read_excel(XLSX_PATH, dtype=str)
    return raw.rename(columns=RENAME)[list(RENAME.values())]


if __name__ == "__main__":
    meta = fetch_metadata()

    # Sanity check: the dictionary must describe exactly the columns in the CSV
    csv_columns = pd.read_csv(CSV_PATH, nrows=0).columns
    assert set(meta["column"]) == set(csv_columns), "dictionary and CSV columns differ"
    assert meta["column"].is_unique

    meta.to_csv(OUT_PATH, index=False)
    print(f"{len(meta)} variables -> {OUT_PATH.relative_to(RAW_DIR.parent)}")
