# D. Modelling

## D0. Summary

We tune seven models for two tasks — salary regression (`log_salary`) and satisfaction classification (`very_satisfied`) — each in its own preparation pipeline, with 3-fold cross-validation (CV) on train only and survey weights in every fit that accepts them. Boosting wins salary (CV RMSE 0.4937 vs. 0.7917 baseline) and random forest wins satisfaction (CV AUC 0.6514 vs. 0.5). KNN and SVM use a fixed 10,000-row subsample of train (slow on 63,440); the other five use all training rows. The test set is used once, in D4, confirming both as final models.

## D1. The algorithms

**Baseline.** Predicts the training median or class prior; learns nothing from features. The score every real model must beat.

**Ridge / logistic regression.** A weighted sum of features (log salary / log-odds of "very satisfied"), penalty-shrunk. Assumes a linear, additive effect per feature — biased when effects interact (a degree pays differently by career) — but fast and explainable.

**KNN.** Predicts from the `n_neighbors` most similar workers by standardised distance. Assumes close workers behave alike, which suffers at 126–128 columns; has no `sample_weight`. Kept as a lecture algorithm and model-free comparison.

**SVM (RBF).** Fits a non-linear boundary in standardised space (SVR ignores small errors; SVC maximises margin), with `C` controlling the error/margin trade-off. Scales badly with rows, hence the subsample (Cortes and Vapnik, 1995).

**Decision tree.** Splits repeatedly on the best-separating feature, giving readable rules. High variance; overfits without a depth limit, so we tune depth and leaf size.

**Random forest.** Averages 100 bootstrapped trees with random feature subsets per split, cancelling most single-tree variance. Handles interactions and mixed types without scaling, but less explainable than one tree (Breiman, 2001).

**Histogram gradient boosting.** Adds small trees sequentially, each correcting prior errors (Friedman, 2001), with histogram binning for speed. Captures interactions and non-linearity, usually best on tabular data; sklearn's internal early stopping guards against overfitting (best regression model stops at 145 of up to 300 trees), so learning rate and depth matter more than the iteration cap.

## D2. Tuning

All models come from scikit-learn (Pedregosa et al., 2011), each in a `Pipeline` with the preprocessor so preprocessing is fitted per CV fold only. `GridSearchCV` uses 3 folds (shuffled, stratified for classification, `random_state=42`), parallelised at one level. Cross-validation stands in for a separate validation set — every training row validates once. The CV score (negative RMSE of `log_salary`; ROC-AUC for classification, threshold-free and suited to 44/56 classes) selects the model.

**Table D2a. Regression (CV score = RMSE of `log_salary`, lower is better).**

| Model | Hyperparameter | What it controls | Grid and why | Best |
|---|---|---|---|---|
| Baseline | none | always the median | not tuned | RMSE 0.7917 |
| Ridge | `alpha` | penalty strength | 0.1–100, four steps: almost none to strong | 100 (0.5256) |
| KNN | `n_neighbors` | workers averaged | 5, 15, 40: noisy to smooth | 15 (0.5282) |
| SVM | `C` | error penalty | 0.1, 1, 10 around default | 1 (0.5093) |
| Tree | `max_depth`, `min_samples_leaf` | splits, smallest leaf | 5/8/12, 20/50: shallow to deep | 12, 50 (0.5846) |
| Forest | `max_depth`, `min_samples_leaf` | same, per tree (100 trees) | 8/12, 5/20: trees averaged, can go deeper | 12, 5 (0.5260) |
| Boosting | `learning_rate`, `max_depth`, `max_iter` | step size, depth, tree count | 0.05/0.1; 3/6; 100/300: small step needs more iterations | 0.05, 6, 300 (0.4937) |

**Table D2b. Classification (CV score = ROC-AUC, higher is better).**

| Model | Hyperparameter | What it controls | Grid and why | Best |
|---|---|---|---|---|
| Baseline | none | always the class prior | not tuned | AUC 0.5000 |
| Logistic regression | `C` | inverse penalty | 0.01–10, four steps | 0.01 (0.6428) |
| KNN | `n_neighbors` | workers voting | 5, 15, 40 | 40 (0.6094) |
| SVM | `C` | error penalty | 0.1, 1, 10 | 0.1 (0.6165) |
| Tree | `max_depth`, `min_samples_leaf` | splits, smallest leaf | 5/8/12, 20/50 | 5, 50 (0.6059) |
| Forest | `max_depth`, `min_samples_leaf` | same, per tree | 8/12, 5/20 | 12, 20 (0.6514) |
| Boosting | `learning_rate`, `max_depth`, `max_iter` | step size, depth, tree count | 0.05/0.1; 3/6; 100/300 | 0.05, 3, 300 (0.6469) |

Grids are small so the notebook runs in 8.5 minutes (12-minute budget). In regression, Ridge/tree/forest/boosting sit at a grid edge, so a wider grid might gain slightly. In classification, all six tuned models sit at an edge (simplest setting for linear/SVM/tree, most neighbours for KNN): the signal is weak, flexible models overfit, and every tuned model's AUC stays between 0.606 (tree) and 0.651 (forest).

**Survey weights.** Fits use `weight / mean(weight)` as `sample_weight` (all but KNN). Weights are very unequal (0.001–102.89× mean): Kish effective sample size is **9,006** of 63,440 (14%), so weighted fits are noisier than the row count suggests. We confirmed `GridSearchCV` slices weights per fold (manual-loop RMSE 0.54294 matches; unweighted gives 0.51986). CV scores stay unweighted, so not comparable with D4's weighted test metrics.

**Salary residual.** For the satisfaction model, `salary_residual` = log salary minus the tuned boosting model's prediction (positive = overpaid). Train predictions are **out-of-fold** (`cross_val_predict`, 3 folds) to avoid leakage (in-sample std 0.477 vs. 0.493 out-of-fold); test uses the model fitted on all of train (std 0.482). Correlates weakly with `very_satisfied` (0.085, vs. 0.103 for log salary itself). One caveat: inside classification CV, a fit-fold row's residual still comes from a boosting model that saw that row's salary in its own validation fold — a stacking-style leak confined to CV (test is unaffected), so classification CV scores may be slightly optimistic.

![Out-of-fold salary residual of the training workers: centred at zero (mean 0.017), with long tails on both sides.](figures/salary_residual_hist.png)

## D3. Evaluation metrics

**Regression.** RMSE on `log_salary` (the tuning score) penalises large errors and, because it is on the *log* scale, treats a 10% error the same at a \$40,000 salary as at a \$400,000 one — the right notion of error size for a quantity that spans two orders of magnitude; RMSE in raw dollars would instead be dominated by the highest earners. MAE/RMSE in dollars (after `exp`) convert that back to money so the error is interpretable, and R² is the share of the variation in log salary the features explain. The business cost of a miss is asymmetric: a graduate who trusts a \$33,000-too-high salary estimate (the final model's MAE) when comparing careers risks a worse-informed decision than one who is warned the estimate is uncertain, so the residual spread by salary band (D4) matters as much as the average error.

**Classification.** ROC-AUC (threshold-free, fair at 44/56 classes) is primary: it ranks a randomly chosen very-satisfied worker above a randomly chosen other one with probability equal to the score, whatever threshold a user later picks. We prefer it to accuracy, which is misleading here (always answering "not very satisfied" already scores 56%), and to balanced accuracy or PR-AUC, which fix a single threshold or treat the positive class as rare — neither problem applies at a 44/56 split. TPR (recall: the share of truly very-satisfied workers the model finds) and TNR (the share of the others it correctly rejects) matter together because a career-advice tool that is wrong in only one direction — missing satisfied workers, or wrongly reassuring dissatisfied ones — is more harmful than one with the same accuracy spread evenly; precision and F1 complete the spec's table. All classification metrics are given at the default 0.5 threshold, unweighted and survey-weighted.

## D4. Model comparison and final model

**Table D4a. Regression, test set (15,861 workers).**

| Model | MAE (\$) | RMSE (\$) | RMSE (log) | R² (log) | Weighted RMSE (log) | Weighted R² |
|---|---|---|---|---|---|---|
| Baseline | 53,519 | 93,526 | 0.779 | -0.008 | 0.887 | -0.016 |
| Ridge | 35,807 | 72,135 | 0.509 | 0.569 | 0.571 | 0.579 |
| KNN | 35,217 | 72,746 | 0.510 | 0.569 | 0.594 | 0.545 |
| SVM | 34,091 | 70,426 | 0.493 | 0.597 | 0.566 | 0.587 |
| Tree | 39,594 | 76,993 | 0.569 | 0.462 | 0.632 | 0.484 |
| Forest | 36,260 | 74,319 | 0.517 | 0.557 | 0.586 | 0.557 |
| **Boosting** | **33,349** | 70,662 | **0.483** | **0.613** | **0.550** | **0.610** |

**Table D4b. Classification, test set.**

| Model | TPR (recall) | TNR | AUC | Precision | Accuracy | F1 | Weighted AUC |
|---|---|---|---|---|---|---|---|
| Baseline | 0.000 | 1.000 | 0.500 | 0.000 | 0.561 | 0.000 | 0.500 |
| Logistic regression | 0.440 | 0.753 | 0.648 | 0.583 | 0.616 | 0.502 | 0.651 |
| KNN | 0.328 | 0.815 | 0.621 | 0.582 | 0.601 | 0.419 | 0.609 |
| SVM | 0.320 | 0.828 | 0.628 | 0.593 | 0.605 | 0.415 | 0.620 |
| Tree | 0.498 | 0.674 | 0.611 | 0.545 | 0.597 | 0.520 | 0.602 |
| **Forest** | 0.322 | 0.845 | **0.656** | 0.619 | 0.615 | 0.424 | 0.647 |
| Boosting | 0.421 | 0.775 | 0.656 | 0.594 | 0.619 | 0.493 | 0.645 |

![Confusion matrices of the seven classifiers at the 0.5 threshold](figures/confusion_matrices.png)

![ROC curves of the seven classifiers on the test set](figures/roc_curves.png)

**Final models.** By CV score (decision 5), the finals are **boosting** (salary) and **random forest** (satisfaction); the test set agrees on both. Boosting wins MAE, RMSE(log), R² and both weighted regression metrics, and needs no subsample, unlike SVM, whose dollar RMSE is marginally lower (\$70,426 vs. \$70,662) — a difference too small to change the choice. For satisfaction, forest and boosting tie (AUC 0.656) and logistic regression trails by only 0.008 — extra flexibility buys little against a weak signal, and most models favour TNR over TPR at 0.5 (forest misses 4,724 of 6,969 very satisfied workers). Weighted AUC is lower than unweighted for every model except logistic regression (0.651 vs. 0.648), so high-weight graduates are mostly, not universally, harder to predict.

![Final salary model: predicted against actual, and residuals](figures/regression_residuals.png)

Residuals are centred (mean 0.024) but much wider below \$50,000 predicted (std 0.728 vs. 0.429 above), where part-time/part-year pay is hard to predict; top-coded salaries form a flat row the model can't reach. 53.8% of workers are predicted within 25% of true salary.

**Per career** (one model serves all, checked separately):

| Career | Test rows | RMSE (log) | R² (log) | ROC-AUC | Accuracy |
|---|---|---|---|---|---|
| Computing | 1,878 | 0.397 | 0.423 | 0.611 | 0.582 |
| Business | 2,465 | 0.532 | 0.450 | 0.662 | 0.617 |
| Teaching | 1,545 | 0.480 | 0.652 | 0.633 | 0.634 |
| Medicine | 1,845 | 0.531 | 0.479 | 0.656 | 0.620 |
| Science | 3,568 | 0.365 | 0.581 | 0.645 | 0.599 |
| Other | 4,560 | 0.545 | 0.627 | 0.678 | 0.632 |

Salary works in every career (best in Teaching, R² 0.652); satisfaction is weakest in Computing (AUC 0.611), so its drivers there are least certain.

**Drivers by career.** Permutation importance (Breiman, 2001) shuffles one column at a time in a career's test rows and measures the score drop (5 repeats, unseen rows, no refit).

![Permutation importance of the top 8 columns per career: salary (top), satisfaction (bottom)](figures/importance_by_career.png)

`hours_per_year` drives pay in all three careers, most in Teaching (RMSE +0.156, vs. +0.073 Business, +0.029 Computing); after hours, computing pay depends on the employer (region/sector/size), teaching pay on benefits and degree level. Satisfaction has different drivers: degree-job match in Computing (0.025 AUC), salary in Business and Teaching (0.012/0.013), with `salary_residual` top-five only in Teaching. These describe reliance, not cause.
