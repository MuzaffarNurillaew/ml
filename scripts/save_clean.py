"""Save the modelling table and the row counts of the cleaning steps, for the app.

Writes data/clean.csv (the prepare() table, what the app reads instead of the 64 MB survey)
and data/prep_summary.json (rows left after each cleaning step).

Usage: uv run python scripts/save_clean.py      (or: make clean-data)
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.pipeline import (drop_low_salary, drop_zero_salary,
                          keep_employed, load_data, prepare, skip_to_nan, to_numeric)

df = to_numeric(skip_to_nan(load_data()))
summary = {"all respondents": len(df)}
df = keep_employed(df)
summary["employed"] = len(df)
df = df.drop_duplicates()
summary["no duplicates"] = len(df)
df = drop_zero_salary(df)
summary["salary above 0"] = len(df)
df = drop_low_salary(df)
summary["salary at least 1,000"] = len(df)

clean = prepare()
assert len(clean) == summary["salary at least 1,000"], "prepare() and the steps above disagree"
clean.to_csv(ROOT / "data" / "clean.csv", index=False)
with open(ROOT / "data" / "prep_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
print(summary)
