# Stage 4: models and tuning (tasks T14 to T16)

Shared rules and decisions: `specs/README.md` (read it first).

New notebook `notebooks/Models.ipynb` (steps 3.x), added to `NOTEBOOKS` in the `Makefile`. Report `report/4-modelling.md`, sections D0 to D2.

**`src/pipeline.py`**: `make_models(task)` returns `{name: (pipeline, param_grid)}`, each pipeline being `Pipeline([("prep", build_preprocessor(...)), ("model", estimator)])`.

| Model | Regression (target `log_salary`, scoring `neg_root_mean_squared_error`) | Classification (target `very_satisfied`, scoring `roc_auc`) |
|---|---|---|
| Baseline | `DummyRegressor(median)` | `DummyClassifier(prior)` |
| Linear | `Ridge`: `alpha` in 0.1, 1, 10, 100 | `LogisticRegression(max_iter=1000)`: `C` in 0.01, 0.1, 1, 10 |
| KNN (10,000-row subsample) | `KNeighborsRegressor`: `n_neighbors` in 5, 15, 40 | `KNeighborsClassifier`: same |
| SVM (10,000-row subsample) | `SVR(kernel="rbf")`: `C` in 0.1, 1, 10 | `SVC(kernel="rbf")`: `C` in 0.1, 1, 10 |
| Tree | `DecisionTreeRegressor`: `max_depth` in 5, 8, 12; `min_samples_leaf` in 20, 50 | same grid, classifier |
| Forest | `RandomForestRegressor(n_estimators=100)`: `max_depth` in 8, 12; `min_samples_leaf` in 5, 20 | same grid, classifier |
| Boosting | `HistGradientBoostingRegressor`: `learning_rate` in 0.05, 0.1; `max_depth` in 3, 6; `max_iter` in 100, 300 | same grid, classifier |

Grids are small on purpose. The baseline is not tuned.

**Weights.** `sample_weight = train["weight"] / train["weight"].mean()`. Pass it to `fit` as `model__sample_weight=` for every model except KNN, which has no `sample_weight`; say so in the notebook. First print the Kish effective sample size `sum(w)**2 / sum(w**2)` as a labelled dict so the cost of the unequal weights is visible. CV scores stay unweighted (decision 1); check that `GridSearchCV` slices the weights per fold, and report any problem under Deviations.

**Salary residual.** After the regression models are tuned, `salary_residual` is built from the tuned `HistGradientBoostingRegressor` (always this model, because it is fast; the winner of the table may differ): for train rows `log_salary - cross_val_predict(best_boosting, X_train, y_train, cv=3)` (out-of-fold, so a row is never predicted by a model that saw it); for test rows `log_salary - best_boosting.predict(X_test)` with the model fitted on all of train. Add it to both tables and to the numeric list for classification (`features_for("classification")` plus `salary_residual`). Show its distribution and its correlation with `very_satisfied`.

**Notebook**
1. Features and target per task come from `features_for`; fit and tune on `train` only. The regression models come first (the residual needs them).
2. `GridSearchCV` with 3 folds (`StratifiedKFold` for classification, shuffled, `RANDOM_STATE`). Parallelise at one level only and measure the time.
3. **Time budget: the notebook runs in under 12 minutes on this 8-core machine.** KNN and SVM use the fixed 10,000-row subsample for tuning and fitting (`train.sample(10_000, random_state=RANDOM_STATE)`). If the others still exceed the budget, tune them on a 20,000-row subsample and refit the best parameters on all of `train`; say so in the notebook and in D2.
4. Per model, print the best parameters and the best CV score, and a table of all CV scores.
5. Save every fitted pipeline to `models/{task}_{name}.joblib` (`compress=3`, each file under 25 MB; reduce the grid or `n_estimators` if larger) and write `models/metrics.json` with the CV scores and best parameters.

**Report** (the modelling section carries 17 marks, so this one may use more words, but stays compact):
- **D0** summary: two tasks, seven models each, one preparation pipeline, 3-fold CV, survey weights in training, the salary residual, and that KNN and SVM use a subsample.
- **D1** one short paragraph per algorithm: how it works (1 sentence), its assumption or bias (1), why it fits this data (1).
- **D2** one table per task: hyperparameter, what it controls, grid, best value, with one line justifying each grid. A short paragraph on the weights (effective sample size) and the residual feature (what it means, why out-of-fold).

**Accept when:** `Models.ipynb` runs top to bottom in under 12 minutes; fourteen `.joblib` files and `metrics.json` exist; `git ls-files models` stays under 100 MB; the best model beats the baseline on CV for both tasks; `salary_residual` for train rows is out-of-fold; `make report` builds.
