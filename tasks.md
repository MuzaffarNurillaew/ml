# CW1 task plan (chronological)

Work through the tasks strictly in order. Each task is small, ends in a verifiable "done when", and most end with **one commit** (message in `code`).
👤 = needs the student (an account, a personal decision or Word work). Everything else Claude can do.
Marks in brackets refer to the rubric in `cw_spec.md`.

Deadline **Fri 4 Dec 2026**. Plan: Mon 30 Nov setup + data + EDA · Tue 1 Dec preparation + models · Wed 2 Dec evaluation + app · Thu 3 Dec report · Fri 4 Dec polish + submit.

---

## Phase 0: Setup (Mon 30 Nov)

- [x] **T01: Python environment.** Pin Python 3.12, `uv add` the deps (pandas, numpy, matplotlib, seaborn, scikit-learn, streamlit, joblib, jupyter, jupytext, openpyxl), `uv add --dev pypandoc-binary`, export `requirements.txt`.
  Done when: `uv run python -c "import sklearn, streamlit"` works, and `uv.lock` + `requirements.txt` exist. [Reproducibility 5]
- [x] **T02: Repo basics.** ~~Branch rename, LICENSE, .gitignore~~ (done 30 Nov; the LICENSE came from GitHub). README skeleton + `Makefile` (all commands) done 30 Nov.
  Done when: `git status` is clean after the commit. `Initial project setup: uv env, lockfile, licence, README`
- [x] **T03 👤: GitHub repo.** Done 30 Nov: https://github.com/MuzaffarNurillaew/ml, pushed over SSH. The student picks the name and visibility (public is needed for the free Streamlit Cloud tier). Claude creates it with `gh` and pushes.
  Done when: the repo URL is in `CLAUDE.md` and the first commit is visible on GitHub.

## Phase 1: Data load (Mon 30 Nov) [Data load 5]

- [x] **T04: `src/pipeline.py: load_data()`.** Download the zip from the NSF URL if it is missing (it's gitignored), unzip it if `pcg23Public/` is missing, read `epcg23.csv` with `dtype=str`, and keep a chosen list of ~30 relevant columns (targets, occupation, degree, employer, demographics, hours, weights). Add a `CAREER` mapping from `N3OCPR` and readable label dicts for the key codes (reuse the existing `src/codebook.py`).
  Done when: `load_data()` returns about 94.6k rows with the selected columns.
- [ ] **T05: Notebook skeleton.** Replaced by `notebooks/EDA.ipynb` (steps 1.1–1.15, built in pair-programming; it covers loading and EDA). Still to do: headings C–F (preparation, models, evaluation, deployment) when we reach them; the old `cw1.py` draft is stale.
  Done when: the notebook builds and executes. `Add data loading and notebook skeleton`

## Phase 2: EDA (Mon 30 Nov) [EDA 10, report B]

- [x] **T06: Statistical summary.** `shape`, `dtypes`, `info()`, `describe()`, plus an explicit mean / variance / std table for the numeric columns, and a missing-value table (with the `L` skip codes counted as missing).
- [x] **T07: Target and career plots.** Salary histogram (raw and log), JOBSATIS bar chart, salary boxplot by career, % very satisfied by career.
- [x] **T08: Correlations and other graphs.** Correlation heatmap (numeric + ordinal features + both targets), age vs salary scatter, hours vs salary scatter, outlier boxplots.
- [x] **T09: Justify every EDA step.** Under each output, a 1–3 sentence markdown cell: *why this step* + *what it shows*. Save all figures to `report/figures/`.
  Done when: the notebook runs clean and there are ≥6 saved figures. `Add EDA: summary stats, distributions, correlation heatmap, career comparison`

## Phase 3: Data preparation (Tue 1 Dec) [Prep 10, report C]

- [x] **T10: Correct error data.** Convert the skip codes (`L`, 9999998, 96/98) to NaN, convert types, remove duplicates, and flag impossible values (salary 0 for full-time workers, hours > 100, age outside working range). Show before/after counts and one concrete example.
- [ ] **T11: Missing values and outliers.** Decide imputation per column (median for numeric, most-frequent for categorical, inside the pipeline), cap or remove extreme salaries using IQR / the 1st–99th percentiles, and log-transform the salary target. Justify each choice.
- [ ] **T12: Feature engineering.** `CAREER` (programming / business / teaching / other), years since highest degree, degree–job match (`OCEDRLP`), full-time flag, plus one or two more that EDA motivated.
- [ ] **T13: Preprocessor + split.** A `ColumnTransformer` (impute + `StandardScaler` for numeric, impute + `OneHotEncoder` for categorical) in `src/pipeline.py`, and an 80/20 train/test split (stratified on JOBSATIS × CAREER) carrying `WTSURVY` weights.
  Done when: the shapes are printed and there's no leakage (everything is fitted on train only). `Add data cleaning, feature engineering and preprocessing pipeline`

## Phase 4: Model training (Tue 1 Dec) [Training 10, report D]

- [ ] **T14: Salary regression.** Linear Regression (Ridge), Decision Tree, Random Forest, Gradient Boosting (`HistGradientBoostingRegressor`), each with a small `GridSearchCV` (5-fold). Pass `sample_weight` where the model supports it. If tuning is slow, tune on a 20k subsample and refit on the full training set.
- [ ] **T15: Satisfaction classification.** Logistic Regression, KNN, Random Forest, Gradient Boosting with `GridSearchCV` (stratified 5-fold, scoring = ROC-AUC). Add the "salary residual" feature (over/under-paid vs the model), computed with `cross_val_predict` on the training set only to avoid leakage. Exclude the `SAT*`/`FAC*` columns.
- [ ] **T16: Save the models.** Save the best pipelines to `models/*.joblib` and the CV results + best hyperparameters to `models/metrics.json`. Explain every tuned hyperparameter in one line.
  Done when: the notebook runs end to end in reasonable time (< ~15 min). `Train and tune regression and classification models`

## Phase 5: Evaluation (Wed 2 Dec) [Evaluation 10, report D]

- [ ] **T17: Regression evaluation.** Test-set table of MAE, RMSE and R² (in dollars, after undoing the log), predicted vs actual plot, residual plot.
- [ ] **T18: Classification evaluation.** Test-set table in the spec's style (Accuracy, Precision, Recall/TPR, TNR, F1, ROC-AUC), confusion matrices, overlaid ROC curves.
- [ ] **T19: Per-career analysis (the originality twist).** Metrics per career group; permutation importance for salary and for satisfaction, computed separately for programming / business / teaching; survey-weighted population estimates (median pay, % very satisfied).
- [ ] **T20: Final model choice.** A markdown cell that picks a final model per target (metric + interpretability + speed) and lists the key findings.
  Done when: the notebook is fully executed with all outputs. `Evaluate models on test set and compare drivers across careers`

## Phase 6: Streamlit app (Wed 2 Dec) [Deployment 10]

- [ ] **T21: Home + Data Exploration page.** Project summary, career filter, histograms, correlation heatmap. `st.cache_data`.
- [ ] **T22: Preprocessing page.** Toggles for imputation / scaling / outlier capping / log target, with before/after statistics and plots.
- [ ] **T23: Training page.** Pick a target + model + hyperparameter sliders, train on a sample, show the CV score.
- [ ] **T24: Evaluation dashboard.** Metrics tables, ROC / residual plots, model comparison, per-career importance (from `models/`).
- [ ] **T25: Predict page.** Form (career, degree, age, hours, sector, …) → predicted salary + probability of being very satisfied.
- [ ] **T26: Local test + Dockerfile.** `uv run streamlit run app/Home.py` loads every page without errors, and a minimal `Dockerfile` builds.
  `Add multi-page Streamlit app and Dockerfile`
- [ ] **T27 👤: Deploy.** The student logs in to Streamlit Community Cloud and deploys `app/Home.py` from the repo. Claude checks the live link and adds it to the README.
  Done when: the public URL loads every page. `Add deployed app link`

## Phase 7: Report (Thu 3 Dec) [Report 35]

- [ ] **T28: Draft A Introduction + B EDA** in `report/1-introduction.md` + `report/2-eda.md`: the business case (the student's own career dilemma → a general question), dataset origin, licence, survey design; EDA with figures and justifications.
- [ ] **T29: Draft C Preparation + D Modelling.** D is 17 marks: for each algorithm, how it works, its assumptions/biases, why it fits; every hyperparameter + grid; why these metrics; the comparison tables; the final model rationale.
- [ ] **T30: Draft E Conclusion + references.** Findings, interpretation, limitations (cross-sectional data, self-reported answers, US only, survey design), future work, ethics (career-advice bias, demographic fairness, privacy). Harvard references: NCSES dataset, scikit-learn, Breiman 2001, Friedman 2001, the 2026 KBS paper, Payseno 2018, lecture notes. Add the repo and app links.
- [ ] **T31: Build the .docx** with `make report` (pipeline ready since 30 Nov). `Add report draft`
- [ ] **T32 👤: Word check.** `make report` already produces the cover (ID, module, marker), Arial 12 single-spaced A4, ID header, page numbers and TOC. In Word: Ctrl+A → F9, check layout and figures, confirm **no name anywhere**. Export PDF + docx.

## Phase 8: Polish and submit (Fri 4 Dec)

- [ ] **T33: Final reproducibility pass.** Fresh `uv sync`, re-execute the notebook from a clean kernel, re-export `requirements.txt`, and finish the README (setup via uv **and** pip, how to run the notebook and app, live link, structure). `Finalise README and reproducibility`
- [ ] **T34: Build the zip.** `MLDA.CW1.<ID>.zip` (no leading zeros) = report + `cw1.ipynb` + dataset zip + `src/` + `requirements.txt` (so the notebook can run). ⚠ Check the intranet upload size limit (the dataset zip alone is 64 MB). If it's too big, ship a trimmed CSV of the used columns instead.
- [ ] **T35: Viva cheat sheet.** One page: the pipeline in 5 steps, why each model, each hyperparameter, why these metrics, the key numbers, limitations, likely questions + answers.
- [ ] **T36 👤: Submit.** Anti-plagiarism check, upload to intranet.wiut.uz, confirm the app link still works.
