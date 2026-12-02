# Spec: preparation, models, evaluation, app

Goal: finish the practical part and its report sections with the simplest solution that earns the marks in `cw_spec.md`.
The work runs as a pipeline of stages. Each stage has its own file `specs/stage-N.md`; the shared rules and decisions are below.

## Global rules (every stage)

- Read `CLAUDE.md` first; its rules win. Highlights: compact report text (1 to 3 sentences per subsection), snake_case names only (`data/column_names.csv`), nothing extracted or computed is typed by hand (saved script + `make` target + output file), no throwaway scripts for values we keep.
- **Simple code.** Plain pandas and sklearn in the style of `resources/org/seminars/`: explicit loops and `groupby`, no clever one-liners, no classes unless sklearn needs one, no helper used only once, no new dependencies without a reason.
- **One source of truth.** Shared logic lives in `src/pipeline.py`; notebooks and the app import it. Constants (`RANDOM_STATE = 42`) are defined once.
- **Notebooks.** Each step is: a markdown "why" cell, a code cell, a markdown "what it shows" cell (1 to 3 sentences). Counts print as labelled dicts (`{"rows": ..., "columns": ...}`), never bare tuples. Each notebook runs alone, top to bottom, with no errors, and is committed with its outputs.
- **Report text** comes only from real outputs. Look at every figure before describing it. Every number in the text must appear in a notebook output. End the stage report with a list of "number, where it comes from".
- **Git.** The implementer does not commit or push. After the reviewer's PASS the main session commits one commit per stage (short message, **no Co-Authored-By line**, never backdate), with the user's okay. Do not touch `notebooks/cw1.*` or the old figures (they are being deleted).
- **Report back** with: what was done, key numbers, deviations from this spec and why, open questions. Do not ask questions mid-stage unless blocked.

## Decisions (fixed unless the user overrules)

| # | Decision | Why |
|---|---|---|
| 1 | **Survey weights are used in training** (`sample_weight = weight / weight.mean()`, for every model that accepts it) and in the test metrics, which are reported both unweighted and weighted. Cross-validation scores used to pick models stay unweighted | the weights are part of the survey design; weighted metrics estimate performance on all US graduates |
| 2 | **Salary residual feature** for the satisfaction model: `salary_residual = log_salary - predicted log_salary` (over- or under-paid for the profile), predicted out-of-fold on train so nothing leaks | tests whether being paid more than expected, not just paying more, goes with satisfaction |
| 3 | Seven models per task: baseline (`Dummy`), linear (`Ridge` / `LogisticRegression`), **KNN**, **SVM** (RBF), decision tree, random forest, histogram gradient boosting. KNN and SVM are tuned and fitted on a fixed random 10,000-row subsample of train (they are slow on 63,000 rows); the others use all of train. **No SMOTE or class weights**: the classes are 44 / 56 | lecture algorithms (KNN, SVM) are covered, and the subsample is stated openly |
| 4 | **One model per task on all workers**, with `career` as a feature. Per-career metrics and per-career permutation importance come from the test rows of each career | answers "what drives pay for teachers vs developers" without three separate models |
| 5 | Final model per task = best **cross-validation** score on the training set. The test set is used once, for the comparison table | avoids choosing on the test set |
| 6 | The app reads the committed `data/clean.csv` and `models/`, and never downloads the survey | deployed apps cannot rely on the slow NSF download |

## Not in scope

Naive Bayes, SMOTE and class weights (classes are 44 / 56), separate models per career, plotly, authentication, tests beyond `check-app`, Docker Compose, extra pages or widgets.

## Left to the user

Streamlit Community Cloud deployment (T27), the final Word check of the report (T32), the anti-plagiarism check and the upload (T36). The main session writes the conclusion (report section E) from the Stage 5 findings.

## Pipeline

For each stage N (3, 4, 5, 6, 7), one after the other:
1. **Implementer** (`.claude/agents/implementer.md`) builds the stage from `specs/stage-N.md`. It leaves the changes uncommitted.
2. **Reviewer** (`.claude/agents/reviewer.md`) checks it against the same spec and rules and returns `PASS` or `FIX` with numbered findings.
3. On `FIX`, the implementer fixes the findings and the reviewer checks again. At most two rounds; after that the main session decides.
4. The main session reads the final report and spot-checks the key numbers, then asks the user. With the user's okay it commits the stage and starts the next one.

