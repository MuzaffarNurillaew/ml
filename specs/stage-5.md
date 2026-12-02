# Stage 5: evaluation (tasks T17 to T20)

Shared rules and decisions: `specs/README.md` (read it first).

Same notebook, steps 4.x, continuing after Stage 4. Report D3 and D4 in `report/4-modelling.md`.

1. Load the saved pipelines and predict on `test`; **do not refit**.
2. Regression table (all seven models): MAE and RMSE in dollars (after `exp`), R² on `log_salary`, each unweighted and weighted (`sample_weight=weight`). Figures: predicted against actual and a residual plot for the final model.
3. Classification table (all seven models): accuracy, precision, recall (TPR), TNR, F1, ROC-AUC, unweighted and weighted. Use `decision_function` where a model has no `predict_proba` (SVM). Figures: confusion matrices in one grid, and all ROC curves overlaid.
4. Final model per task by decision 5 (best CV score). One sentence saying whether the test ranking agrees.
5. Per career (six rows) for each final model: test RMSE and R² (regression), ROC-AUC and accuracy (classification), with the number of test rows.
6. **Permutation importance** (`n_repeats=5`, `RANDOM_STATE`) for each final model on the test rows of Computing, Business and Teaching, computed on the raw input columns (scoring: RMSE on `log_salary`; ROC-AUC). Figure: top 8 columns per career, one panel per career, per task. This is the answer to the research question.
7. Extend `models/metrics.json` with test metrics, final model names, per-career metrics and the importances (the app reads it).
8. A closing markdown cell with the key findings in plain words (it feeds the conclusion).

**Report**
- **D3** metrics: what each metric means; why ROC-AUC is the primary classification metric (44 / 56 classes, threshold-free) and RMSE on the log scale for regression; why accuracy alone is not enough.
- **D4** comparison: the two tables, the figures, the final model per task and why (score, simplicity, speed), the per-career table and importance figure with a one-sentence reading each.

**Accept when:** every number in D3 and D4 appears in a notebook output; figures are saved in `report/figures/`; `models/metrics.json` has all keys the app needs; tick T14 to T20.
