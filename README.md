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
| `make notebook` | run the four notebooks in order (see below) |
| `make evaluate` | re-run only the evaluation notebook (loads the saved models) |
| `make check`    | check notebooks are executed, no placeholders, report figures exist |
| `make check-app`| open every app page headlessly and fail on errors |
| `make app`      | run the Streamlit app locally                   |
| `make docker`   | run the app in Docker                           |
| `make report`   | combine `report/*.md` into `build/report.docx` |
| `make zip`      | build the submission zip `MLDA.CW1.17920.zip` |
| `make lock`     | update `uv.lock` and re-export `requirements.txt` |
| `make help`     | list every target                               |

## Notebooks: what to read, and in what order

Read them in this order; each one starts from the output of the one before. The report's step numbers, such as (step 2.5), point to these cells. Every step is a short **Why** cell, the code, and a **What it shows** cell.

1. **`notebooks/EDA.ipynb`: loading and exploration** (report: Exploratory Data Analysis)
   - *1.1–1.6 Loading.* How 548 cryptic survey columns become 32 readable ones: who was asked each question (1.2), which columns leak the target (1.3), and what was kept per topic (1.4–1.5).
   - *1.7 Missing values.* Skip codes become `NaN`; 19 columns are empty for the same 14,806 unemployed people.
   - *1.8 Careers.* The 129 occupations are grouped into six careers.
   - *1.9–1.15 Exploration.* Summary statistics (mean, variance, std), the two targets, the career comparison, the correlation heatmap, scatter plots and outlier boxplots.

2. **`notebooks/Preparation.ipynb`: cleaning and features** (report: Data Preparation)
   - *2.2–2.7 Cleaning.* Each step with row counts before and after. Look at 2.5, where salaries under \$1,000 turn out to be \$0.38 an hour.
   - *2.9 New features.* `hours_per_year`, `years_since_degree`, `years_in_job`.
   - *2.11–2.12 Split and preprocessing.* The 80/20 split and the scaling/encoding pipeline, fitted on training rows only.

3. **`notebooks/Models.ipynb`: training and tuning** (report: Modelling; about 9 minutes)
   - *3.1–3.2 Survey weights.* How they are used, and a check that cross-validation slices them correctly.
   - *3.3 and 3.5 Tuning.* `GridSearchCV` for seven salary models and seven satisfaction models; each grid prints every setting tried.
   - *3.4 Salary residual.* The over- or under-paid feature, computed out-of-fold.
   - *3.6–3.7 Results.* Cross-validation summary, then the fitted pipelines saved to `models/`.

4. **`notebooks/Evaluation.ipynb`: test-set results** (report: Modelling and Conclusion; about 3 minutes, loads `models/`, no refitting)
   - *4.1–4.2 Test-set tables.* Regression and classification, with residual plots, confusion matrices and ROC curves.
   - *4.3 Final model.* Boosting for salary, random forest for satisfaction.
   - *4.4–4.5 Per career.* How well the models work in each career, and what drives pay and satisfaction for Computing, Business and Teaching. This is the core answer to the research question.
   - *4.7 Key findings.*

`notebooks/Evaluation.py` is the jupytext source of the last notebook. `make notebook` runs all four in order from a fresh kernel. The app needs only `data/clean.csv` and `models/`, both committed, so it starts without downloading the survey.

Live app: https://00017920.streamlit.app/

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
