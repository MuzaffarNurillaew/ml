# CLAUDE.md — MLDA CW1 (6COSC017C-n)

Individual ML coursework, 50% of the module. **Deadline: Fri 4 Dec 2026.** There is very little time.
Full spec: `cw_spec.md` (same file as `resources/md/ML Coursework 2026-2027_new_template.md`).

## How to work here

- **Report text: compact and elegant (main rule).** 1–3 sentences per subsection: the finding, the number, the reason in a clause. No padding, no tables for obvious things, nothing the notebook hasn't shown.
- **No throwaway scripts for values we use later (rule).** If a value, list, code table or number comes from extracting or computing something (parsing a codebook, counting, mapping), do it in a script saved on disk (`scripts/` or `src/`) with a `make` target, write the result to a file under `data/`, and have the code read that file. Never paste extracted values by hand, and never rely on a one-off heredoc for anything that ends up in the code, notebook or report. Quick look-ups for your own curiosity are fine, but anything we keep must be reproducible by one command.
- **Speed and simplicity first.** Get a working end-to-end version, then improve it. No over-engineering, no abstractions "for later", no extra features beyond the rubric.
- **Aim at the marking scheme** (table below). Every hour should go to something that earns marks.
- **The student has to defend everything in a viva.** Write plain, readable sklearn/pandas code in the style of the seminar notebooks (`resources/org/seminars/`). Avoid clever tricks the student couldn't explain. Add short comments where the reasoning matters.
- **Every step needs a justification** (why this plot, why this imputation, why this metric). Put a 1–3 sentence markdown cell in the notebook explaining it. The report reuses these explanations.
- Use only lecture topics (`resources/md/Week *.md`): EDA, preprocessing, LinReg/LogReg, KNN, Naive Bayes, SVM, Decision Trees, ensembles (RF/GBM), clustering, imbalanced data (SMOTE, class weights), and simple ANN (MLP). Cite lecture terms in the justifications.
- Commit often with meaningful messages (see Git below). **Never backdate commits or fake history.**
- Ask the user only for things that are genuinely theirs to decide (dataset choice, student ID, repo URL). Default everything else.

## Hard constraints from the spec

- Dataset: public, **NOT from Kaggle**, with enough rows/features. The student must reserve it on the module Discussions forum (topic + URL) before using it. Good fast sources: UCI ML Repository (`ucimlrepo` package), OpenML (`sklearn.datasets.fetch_openml`), government open data portals.
- The solution must not copy an existing online solution (an exact copy = 0 marks). Pick a less common dataset/target and do our own analysis.
- At least **3 ML models**, hyperparameter tuning, and evaluation on a **held-out test set**.
- Report: Times New Roman/Arial 12, single-spaced, A4. Cover page with **student ID, module title, marker (Ruslan Isaev)**. **No student name anywhere**, ID on every page, a table of contents, page numbers, Harvard referencing.
- Submission zip: `MLDA.CW1.<ID>.zip` (no leading zeros) containing the report, the notebook, and the dataset.

## Task plan

Follow `tasks.md` strictly in order (T01 → T36). Tick each box when it's done and commit with the message given there. Don't skip ahead.

## Session rules (learned so far)

- Scratch work goes in `/home/muzaffar/tmp`, not `/tmp` (WSL restarts wipe `/tmp`).
- Git: push over SSH (`origin` = git@github.com:MuzaffarNurillaew/ml.git). `gh` is not installed. Commit messages: **no Co-Authored-By line**, and **never backdate** (the user agreed to honest dates).
- Downloads from ncses.nsf.gov are slow and stall. Use `curl -C - -y 30 -Y 1000` in a retry loop.
- Web search tools often return nothing here. Verify URLs with `curl -sIL`.

## Current state / decisions

- Dataset: **chosen 29 Nov 2026: NSF NCSES National Survey of College Graduates (NSCG) 2023 public-use file.** Comparison and rejected options are in `shortlist.md`.
  - URL: https://ncses.nsf.gov/822/assets/0/files/college_grads_2023.zip (64 MB). Listing page: https://ncses.nsf.gov/explore-data/microdata/national-survey-college-graduates. Public-use US federal data; cite NCSES (Harvard style).
  - The zip contains `pcg23Public/epcg23.csv` (94,606 rows × 548 cols), the `Dpcg23.xlsx` dictionary (needs `openpyxl`) and `Ppcg23.pdf`, the codebook with value labels. Stored locally in `data/college_grads_2023.zip` and unzipped to `data/pcg23Public/`. **The zip and the 3 big data files (epcg23.csv / .sas7bdat / .DAT) are gitignored**; only the small docs are committed. So `load_data()` must download the zip from the NSF URL if it is missing (this matters for fresh clones and Streamlit Cloud), unzip it, then read the CSV.
  - `src/codebook.py` + `data/codebook.csv` already exist (written by the student/another session): code → label parsing from `Dpcg23.xlsx` + `Ldpcg23.sps`. Reuse them; don't rewrite.
  - Read everything as `dtype=str`, then convert. `L` = logical skip (not working: 14,806 rows). `salary` 9999998 = skip.
  - **Topic:** "Programming vs business vs teaching: what drives pay and job satisfaction among US graduates?"
  - **Targets:** (1) regression on `salary`; (2) binary classification `job_satisfaction == '1'` (very satisfied, 43.9% of 79,800 workers).
  - **Careers (settled 30 Nov): official codes + labels are extracted by `scripts/extract_occupations.py` (`make occupations`) into `data/occupations.csv`; our judgement of code → career is `data/career_rules.csv`; `load_career_rules()`/`add_career()` in `src/pipeline.py` read and check both. Never hand-typed code lists in Python.** Six: Computing (group 11 + `640530`) 9,421 workers, $125k, 43.3% very satisfied; Business (71, 72) 12,435, $115k, 48.7%; Science (math/life/physical/social scientists + engineers) 17,886, $107k, 45.1%; Medicine (61) 9,280, $80k, 44.9%; Teaching (pre-college 73, 63 + postsecondary 18, 28, 38, 48, 58, 74) 7,754, $67.5k, 40.3%; Other 23,024, $75k, 41.6%. Computing vs Business vs Teaching stays the central contrast. 61% of teachers report a salary for a contract year under 52 weeks (computing 1%), so control for `weeks_per_year`. `add_occupation_group()` gives the 39 official groups (labels from the codebook).
  - **Documentation facts (agent read all of `data/pcg23Public`):** SALARY is top-coded per cohort at the mean of salaries above $500k (827,838 = cohort K, 976,934 = cohorts G/H/J), so keep them. No strata or replicate weights, so standard errors from `WTSURVY` are naive. SALARY is as reported, not scaled to 52 weeks. `SEX_2023` uses `M` for male.
  - **Leakage:** exclude the `SAT*` facet items (SATSAL, SATADV, …) and `FAC*` job-importance items from the satisfaction model, and anything salary-derived from the salary model.
  - **Originality twist:** compare pay drivers vs satisfaction drivers across the 3 careers. Originality check (29 Nov): **low–medium risk**.
    - **Closest:** github.com/RishiNatarajan6932/What_Drives_Career_Sucess uses the same `epcg23.csv`, but combines SALARY+JOBSATIS+SUPWK into one composite "success" score; it has no models and no occupation comparison.
    - **Cite (salary ML):** "Explainable salary forecasting for recent college graduates", Knowledge-Based Systems 2026, doi:10.1016/j.knosys.2026.116810. Uses NSCG 2003–2019, recent graduates only, RF/XGB.
    - **Cite (satisfaction by occupation):** Payseno (2018), CU Boulder thesis. NSCG 2010/13, logit per occupation.
    - **Must-do twists:**
      - (1) use survey weights `WTSURVY` (sample_weight + weighted estimates);
      - (2) make the 3-career comparison the core, with per-group permutation importance ("what drives pay for teachers vs developers");
      - (3) add the salary residual (over/under-paid) as a satisfaction feature, plus degree–job match `OCEDRLP`.
    - Never combine the targets into one "success" score.
- Student ID: **17920** (report cover/header; zip = `MLDA.CW1.17920.zip`).
- GitHub repo: https://github.com/MuzaffarNurillaew/ml (remote is SSH; `main` tracks `origin/main`). Streamlit Cloud URL: **TBD.**
- Repo initialised and pushed on 30 Nov 2026. MIT LICENSE already exists (from GitHub). Never backdate commits.
- Progress 1 Dec: T01–T04 and T06–T10 done. EDA finished (`notebooks/EDA.ipynb` 1.1–1.15, report B1–B15, committed 955bb3f). Preparation started in `notebooks/Preparation.ipynb` (steps 2.1–2.8, report C1–C5): `clean()` in `src/pipeline.py` = employed only, no duplicates, salary >= $1,000, `industry`/`federal_funding` gaps -> "unknown", `log_salary`; result 79,301 rows. Kept on purpose: top-coded salaries, hours up to 96. Next: T11 rest (scaling/encoding go in the sklearn pipeline), T12 feature engineering (years since degree, etc.), T13 preprocessor + 80/20 split. Stale draft files (`notebooks/cw1.*`, 5 old figures) are untracked; delete them.
- **Column names (rule): survey codes are converted once.** `data/column_names.csv` (survey column → snake_case name, topic) drives `scripts/rename_columns.py` (`make columns`), which saves `data/nscg.csv` (gitignored). `load_data()` returns it; the pipeline, notebook and app use ONLY the new names (`salary`, `job_satisfaction`, `occupation`, `weeks_per_year`, `career`, ...). Survey codes appear only in steps 1.1–1.5 of the notebook (browsing the dictionary) and in the extraction scripts.
- Env (T01 done 30 Nov): Python 3.12 via uv; all deps in `pyproject.toml` + `uv.lock`; `requirements.txt` exported.

## Target layout (keep it flat)

```
data/            # downloaded dataset (committed; small, and it goes in the zip anyway)
notebooks/cw1.py     # jupytext "percent" source, which is what gets edited
notebooks/cw1.ipynb  # generated + executed notebook (submitted)
src/pipeline.py      # shared: load_data(), clean(), build_preprocessor(), MODELS, evaluate()
models/              # joblib-saved fitted pipelines + metrics.json (used by the app)
app/Home.py          # Streamlit entry point
app/pages/1_Data_Exploration.py
app/pages/2_Preprocessing.py
app/pages/3_Training.py
app/pages/4_Evaluation.py   # dashboard: metric table, confusion matrix/ROC or residuals, feature importance
app/pages/5_Predict.py      # inference form
report/1-introduction.md … 6-references.md  # one md per section; metadata.yaml = cover page
scripts/build_reference_docx.py   # Word style template (Arial 12, single, A4, ID header, page no.)
build/report.docx    # `make report` output (gitignored)
README.md  LICENSE (MIT)  pyproject.toml  uv.lock  requirements.txt  Dockerfile
```

`src/pipeline.py` is the single source of truth. The notebook and the app both import it, so there is no duplicated logic.

## Tooling and commands (shell is fish)

**The student loves `Makefile`: every command lives in `Makefile` (`make help`). When a new recurring command appears, add a target there; prefer `make <target>` in docs/README.** Build system = uv (`pyproject.toml` + `uv.lock`).

```fish
uv python pin 3.12
uv add pandas numpy matplotlib seaborn scikit-learn streamlit joblib jupyter jupytext ucimlrepo imbalanced-learn
uv add --dev pypandoc-binary          # gives us pandoc for md -> docx
uv export --no-hashes --no-dev -o requirements.txt   # re-run after every dependency change

# Notebook: edit notebooks/cw1.py, then build and execute it
uv run jupytext --to ipynb notebooks/cw1.py
uv run jupyter nbconvert --to notebook --execute --inplace notebooks/cw1.ipynb

# App
uv run streamlit run app/Home.py

# Report: combine report/*.md sections -> build/report.docx (cover, TOC, ID header, page numbers)
make report   # then in Word: Ctrl+A, F9 to refresh the TOC/page numbers
```

- Always run the notebook end to end after changes. It must execute cleanly from a fresh kernel.
- Use a fixed `RANDOM_STATE = 42` everywhere for reproducibility.
- In notebook outputs, save figures with `plt.savefig("report/figures/<name>.png", dpi=150, bbox_inches="tight")` so the report can reuse them.

## ML recipe (default, adapt to the dataset)

1. **Load**: from the URL/`ucimlrepo` with a local cache in `data/`. If you use 2 sources, join them correctly and explain the join key (5 marks for loading).
2. **EDA**: `shape`, `dtypes`, `info`, `describe()` (+ variance/std explicitly), missing-value table, target distribution, histograms, boxplots, a **correlation heatmap**, scatter/pairplots for the top features. Each one comes with a "why + insight" markdown cell.
3. **Preparation**: remove duplicates, **fix error data** (impossible values, wrong types, bad category labels). Show at least one concrete example. Handle missing values (imputation inside the pipeline), handle outliers (IQR, justified), **feature engineering** (at least 1–2 meaningful derived features), encoding (OneHot), **scaling** (StandardScaler). Use a stratified train/test split (80/20). Do all fitting inside an sklearn `Pipeline`/`ColumnTransformer` to avoid leakage, and say so explicitly.
4. **Models (3–4)**: a simple baseline (LogReg/LinReg), plus KNN or SVM, plus Decision Tree, plus Random Forest/Gradient Boosting. Tune each with `GridSearchCV` (5-fold stratified CV, small grids so it runs in minutes). Explain every tuned hyperparameter in one line.
5. **Evaluation on the test set**: a comparison table like the spec's example.
   - Classification: Accuracy, Precision, Recall (TPR), TNR, F1, ROC-AUC + confusion matrices + ROC curves. If the classes are imbalanced, focus on F1/recall/PR-AUC and use class_weight/SMOTE (Week 9).
   - Regression: MAE, RMSE, R², residual plot.
   - Justify the primary metric with the business cost of errors, then pick the final model (metric + interpretability + speed trade-off).
6. **Save** the best pipelines with `joblib` into `models/` plus `models/metrics.json`. The app loads these and can also retrain with user-chosen hyperparameters (small data only).

## Streamlit app (10 marks: working link 2, clean 3, dashboard 5)

- Multi-page via `app/pages/`. Use `st.cache_data` for the data and `st.cache_resource` for the models.
- Pages: Exploration (filters, histograms, correlation heatmap), Preprocessing (toggles for imputation/scaling/outlier removal with a before/after view), Training (pick model + hyperparameters via sliders, train, show CV score), Evaluation dashboard (metrics table, plots, model comparison), Predict (input form → prediction + probability).
- Deploy on Streamlit Community Cloud from the GitHub repo (main file `app/Home.py`, Python 3.12). Put the live link in README and the report.
- Paths must be relative to the repo root (`Path(__file__).resolve().parents[1]`) so the app works when deployed.

## Git, README, reproducibility (15 marks total)

- Commit after each milestone: env setup → data load → EDA → preprocessing → models → evaluation → app → deploy → report. Make the messages descriptive (e.g. `Add EDA: distributions, correlation heatmap, outlier boxplots`).
- Add an MIT `LICENSE`.
- README: project summary, dataset + licence + URL, setup (`uv sync` **and** `pip install -r requirements.txt`), how to run the notebook and the app, live app link, structure.
- Reproducibility: `uv.lock` (native locking, 3 marks) + `requirements.txt` (2 marks). A minimal `Dockerfile` (python:3.12-slim, install requirements, `streamlit run app/Home.py`) is a cheap bonus.
- `.gitignore`: add `.ipynb_checkpoints/`, `.vscode/`, `docs/codemie/`, `report/*.docx`, `__pycache__/`. Don't commit `resources/` (course materials), so add it to `.gitignore` too.

## Report (35 marks), drafted in `report/1-introduction.md` … `report/6-references.md`

Sections A–E as in the spec, ~marks: Intro 5, EDA 5, Prep 3, Modelling 17, Conclusion 5. **Modelling carries half of the report marks**, so spend the words there: how each algorithm works, its assumptions/biases (LO2), why it fits this data, what each hyperparameter does and why that grid, why these metrics, and why the final model wins. Conclusion: findings, interpretation, limitations, future work, **ethics** (bias, privacy, misuse). Use Harvard references (dataset, sklearn, the original paper(s) behind the algorithms). Include the app and repo links. Never put the student's name in it.

## Mark-maximizing checklist

- [ ] Dataset chosen (non-Kaggle) and reserved on the forum
- [ ] Data loaded (+ join if multi-source)
- [ ] Stats summary, correlation matrix, ≥3 other plot types, each justified
- [ ] Missing values, scaling, error correction, feature engineering, train/test split, each visible and justified
- [ ] ≥3 models + GridSearchCV
- [ ] Test-set comparison table + plots + final model choice
- [ ] Multi-page Streamlit app deployed, link works, evaluation dashboard
- [ ] Commits throughout, README, MIT licence
- [ ] requirements.txt + uv.lock (+ Dockerfile)
- [ ] Report: cover (ID, module, marker), TOC, page numbers, ID on every page, Harvard refs, no name
- [ ] `MLDA.CW1.<ID>.zip` = report + notebook + dataset
