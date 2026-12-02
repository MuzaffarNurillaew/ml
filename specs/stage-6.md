# Stage 6: Streamlit app (tasks T21 to T26)

Shared rules and decisions: `specs/README.md` (read it first).

Files: `app/Home.py`, `app/common.py` (cached loading, relative paths), `app/pages/1_Data_Exploration.py`, `2_Preprocessing.py`, `3_Training.py`, `4_Evaluation.py`, `5_Predict.py`. Use `st.cache_data` for data and `st.cache_resource` for models. Paths are relative to the repo root.

- **Home**: the research question, the dataset, the headline result.
- **Data Exploration**: career filter; a histogram of a chosen numeric column; the correlation heatmap; share very satisfied by a chosen category.
- **Preprocessing**: the cleaning steps with row counts (from `data/prep_summary.json`); a numeric column before and after standardisation, and `salary` before and after the log transform.
- **Training**: pick task, model and two hyperparameters; train on a 10,000-row sample of `train`; show the test score and the time.
- **Evaluation** (the 5-mark dashboard): the metric tables, a model comparison bar chart, confusion matrix and ROC for a chosen model (computed live from the saved pipeline on `test`), the per-career table, and the per-career importance chart with a career and task selector.
- **Predict**: a form for about 10 inputs (occupation group, degree level and field, age, hours, weeks, employer sector and size, remote work, degree-job match). Everything else defaults to the most common value in `data/clean.csv`. Shows the predicted salary and the probability of being very satisfied; the satisfaction model receives the predicted `log_salary`.

**Also**: a minimal `Dockerfile` (`python:3.12-slim`, install `requirements.txt`, `streamlit run app/Home.py`); `make docker`; `scripts/check_app.py` + `make check-app`, which opens every page with `streamlit.testing.v1.AppTest` and fails on any exception.

**Accept when:** `make check-app` passes; the app starts with `make app` on a machine without `data/nscg.csv` or the survey zip; no page takes more than a few seconds to load; the Predict page returns a salary and a probability for the default inputs.

**Reading the data.** `data/clean.csv` must be read with `dtype=str` for the categorical columns (`CATEGORICAL_FEATURES` in `src/pipeline.py`), or codes such as `employer_region` "09" turn into 9 and no longer match the saved pipelines.
