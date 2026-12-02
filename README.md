# Programming vs business vs teaching: what drives pay and job satisfaction?

MLDA CW1 (6COSC017C-n), student ID 17920.

Predicts **salary** (regression) and **being very satisfied with the job** (classification) for US college graduates, then compares what drives each target for software developers, business/finance professionals and teachers.

**Result.** Boosting explains 61% of the variation in log salary (test R² 0.613); satisfaction is much harder (random forest, ROC-AUC 0.656). Computing pays the most, business is the most satisfying and teaching is last on both. Hours worked drive pay in every career; satisfaction depends on degree-job match in computing and on salary in business and teaching.

## Dataset

**National Survey of College Graduates (NSCG) 2023, public-use file.** Published by the National Center for Science and Engineering Statistics (NCSES), U.S. National Science Foundation. It has 94,606 respondents and 548 variables.

- Listing: https://ncses.nsf.gov/explore-data/microdata/national-survey-college-graduates
- File: https://ncses.nsf.gov/822/assets/0/files/college_grads_2023.zip (64 MB)
- Licence: US federal public-use data (public domain).

The raw files are too big for git. `make data` downloads them, or `load_data()` does it automatically on first use.

## Setup

With [uv](https://docs.astral.sh/uv/) (recommended, exact versions from `uv.lock`):

```bash
make setup        # = uv sync
make data         # download the dataset
```

With pip:

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Running

| Command         | What it does                                    |
|-----------------|-------------------------------------------------|
| `make notebook` | run the four notebooks in order (EDA, Preparation, Models ~9 min, Evaluation ~3 min) |
| `make evaluate` | re-run only the evaluation notebook (loads the saved models) |
| `make check`    | check notebooks are executed, no placeholders, report figures exist |
| `make check-app`| open every app page headlessly and fail on errors |
| `make app`      | run the Streamlit app locally                   |
| `make docker`   | run the app in Docker                           |
| `make report`   | combine `report/*.md` into `build/report.docx` |
| `make zip`      | build the submission zip `MLDA.CW1.17920.zip` |
| `make lock`     | update `uv.lock` and re-export `requirements.txt` |
| `make help`     | list every target                               |

The notebooks run in order: `EDA` (loading + EDA) → `Preparation` (cleaning, features, split) → `Models` (tuning, saves `models/`) → `Evaluation` (test set, per-career drivers). The app needs only `data/clean.csv` and `models/`, both committed, so it starts without downloading the survey.

Live app: _TBD_

## Structure

```
data/            dataset (downloaded), codebook, clean.csv (modelling table for the app)
notebooks/       EDA, Preparation, Models, Evaluation (Evaluation.py = jupytext source)
src/             pipeline.py (loading, cleaning, models), evaluation.py (test metrics, importance)
scripts/         data extraction, clean data, checks, report template
models/          saved fitted pipelines + metrics.json
app/             Streamlit multi-page app
report/          report sections (one .md each) + figures; `make report` -> build/report.docx
```

## Licence

MIT, see `LICENSE`.
