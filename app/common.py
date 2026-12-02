"""Cached loading shared by every page. Paths come from src/pipeline.py (relative to the repo root),
so the app works locally, in Docker and on Streamlit Community Cloud without the 64 MB survey."""

import json
import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src import evaluation  # noqa: E402
from src.pipeline import split_data, value_labels  # noqa: E402

TASK_LABELS = {"regression": "Salary (regression)", "classification": "Very satisfied (classification)"}


@st.cache_data
def clean_data():
    return evaluation.load_clean()


@st.cache_data
def train_test():
    """The same 80 / 20 split as in the notebooks; the test rows also get salary_residual."""
    train, test = split_data(clean_data())
    return train, evaluation.add_salary_residual(test)


@st.cache_data
def metrics():
    with open(ROOT / "models" / "metrics.json") as f:
        return json.load(f)


@st.cache_data
def prep_summary():
    with open(ROOT / "data" / "prep_summary.json") as f:
        return json.load(f)


@st.cache_resource
def model(task: str, name: str):
    return evaluation.load_model(task, name)


@st.cache_data
def labels(column: str) -> dict:
    """Survey code -> readable label, without the 'Logical Skip' code."""
    return {code: label for code, label in value_labels(column).items() if code != "L"}
