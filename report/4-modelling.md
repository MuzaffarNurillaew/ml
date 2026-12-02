# D. Modelling

## D0. Summary

We tune seven models for each of two tasks, salary regression (target `log_salary`) and satisfaction classification (target `very_satisfied`), with one preparation pipeline per model, 3-fold cross-validation (CV) on the training set only, and the survey weights in every fit that accepts them. Boosting is the best salary model (RMSE 0.4937 in log dollars against 0.7917 for the baseline) and the random forest the best satisfaction model (ROC-AUC 0.6514 against 0.5). KNN and SVM are tuned and fitted on a fixed random subsample of 10,000 training rows because they are slow on 63,440; the other five models use all training rows. The test set is used once, for the comparison in D4, where boosting and the random forest are confirmed as the final models.

## D1. The algorithms

**Baseline.** It predicts the training median (regression) or the class prior (classification), so it learns nothing from the features. It is the score every real model must beat, and it shows how much of the result comes from the features.

**Ridge and logistic regression.** Both fit a weighted sum of the features, Ridge to the log salary and logistic regression to the log-odds of "very satisfied", and both shrink the coefficients with a penalty. They assume a linear, additive effect of each feature, which is biased when effects interact (a degree pays differently in each career), but they are fast and explainable (WIUT, 2026a), and the one-hot columns let them learn one effect per category.

**KNN.** It predicts from the mean (or vote) of the `n_neighbors` most similar workers, with similarity measured as distance on the standardised columns. It assumes that close workers behave alike, which suffers when the preprocessed table it trains on still has 126 columns (128 for classification, which adds `salary_residual`), and it cannot use `sample_weight`; we keep it because it is a lecture algorithm and a model-free comparison (WIUT, 2026b).

**SVM (RBF kernel).** It fits a smooth, non-linear boundary in the standardised feature space: for regression (SVR) it ignores errors smaller than a margin, and for classification (SVC) it separates the classes with the widest margin, with the penalty `C` controlling how many points may sit inside or on the wrong side of that margin. It scales badly with rows, which is why it uses the 10,000-row subsample (Cortes and Vapnik, 1995).

**Decision tree.** It splits the workers again and again on the feature value that best separates the target, giving readable rules ("computing, 10 years in the job, ..."). It has high variance (a different sample gives a different tree) and a single tree overfits unless its depth is limited, so we tune the depth and the leaf size (WIUT, 2026c).

**Random forest.** It averages 100 trees, each grown on a bootstrap sample with a random subset of features at each split, which cancels most of the variance of a single tree. It handles interactions and mixed feature types without scaling and is hard to overfit, but its predictions are less explainable than one tree (Breiman, 2001).

**Histogram gradient boosting.** It adds small trees one after another, each correcting the errors of the sum so far (Friedman, 2001), and bins the features into histograms to be fast on 63,440 rows. It captures interactions and non-linear effects and usually gives the best accuracy on tables like ours, but it can overfit if it has too many iterations; sklearn's built-in early stopping on an internal validation split guards against this, so `max_iter` only caps the number of trees and the best regression model stops itself at 145 trees against a grid of up to 300 (219 for classification), which is why the learning rate and the tree depth matter more than the cap.

## D2. Tuning

All models come from scikit-learn (Pedregosa et al., 2011). Every model sits in a `Pipeline` with the preprocessor, so imputing, scaling and encoding are fitted on the training part of each CV fold only. `GridSearchCV` uses 3 folds (shuffled, stratified for classification, `random_state=42`) and runs in parallel at one level only (the grid search, not the models). Cross-validation takes the place of a separate validation set: every training row is used for validation once, which is more reliable than one fixed split. The CV score selects the model: the negative RMSE of `log_salary` for regression, and the ROC-AUC for classification, which ranks satisfied above unsatisfied workers whatever the threshold and suits classes that are 44 / 56 without resampling.

**Table D2a. Regression (CV score = RMSE of `log_salary`, lower is better).**

| Model | Hyperparameter | What it controls | Grid and why | Best |
|---|---|---|---|---|
| Baseline | none | always the median | not tuned | RMSE 0.7917 |
| Ridge | `alpha` | strength of the coefficient penalty | 0.1 to 100, four steps of ten, from almost none to strong | 100 (0.5256) |
| KNN | `n_neighbors` | how many workers are averaged | 5, 15, 40: noisy to smooth | 15 (0.5282) |
| SVM | `C` | penalty on errors (large = more flexible) | 0.1, 1, 10 around the default | 1 (0.5093) |
| Tree | `max_depth`, `min_samples_leaf` | number of splits, smallest leaf | depth 5, 8, 12 and leaf 20, 50: shallow to deep, with and without small leaves | 12 and 50 (0.5846) |
| Forest | `max_depth`, `min_samples_leaf` | the same, per tree (100 trees) | depth 8, 12 and leaf 5, 20: trees are averaged, so they can be deeper | 12 and 5 (0.5260) |
| Boosting | `learning_rate`, `max_depth`, `max_iter` | step size, tree depth, number of trees | 0.05, 0.1; 3, 6; 100, 300: a small step needs more iterations | 0.05, 6 and 300 (0.4937) |

**Table D2b. Classification (CV score = ROC-AUC, higher is better).**

| Model | Hyperparameter | What it controls | Grid and why | Best |
|---|---|---|---|---|
| Baseline | none | always the class prior | not tuned | AUC 0.5000 |
| Logistic regression | `C` | inverse penalty strength (small = stronger) | 0.01 to 10, four steps of ten | 0.01 (0.6428) |
| KNN | `n_neighbors` | how many workers vote | 5, 15, 40 | 40 (0.6094) |
| SVM | `C` | penalty on errors | 0.1, 1, 10 | 0.1 (0.6165) |
| Tree | `max_depth`, `min_samples_leaf` | number of splits, smallest leaf | depth 5, 8, 12 and leaf 20, 50 | 5 and 50 (0.6059) |
| Forest | `max_depth`, `min_samples_leaf` | the same, per tree | depth 8, 12 and leaf 5, 20 | 12 and 20 (0.6514) |
| Boosting | `learning_rate`, `max_depth`, `max_iter` | step size, tree depth, number of trees | 0.05, 0.1; 3, 6; 100, 300 | 0.05, 3 and 300 (0.6469) |

The grids are small on purpose so that the whole notebook runs in 8.5 minutes on this 8-core machine, close to the 12-minute budget. On a slower machine the fallback is to tune the models that use all of train (Ridge/logistic, tree, forest, boosting) on a 20,000-row subsample instead and refit the best parameters on all of `train`. In the regression task the best Ridge, tree, forest and boosting settings sit at the edge of their grid (`alpha` 100, depth 12, 12 and 6), so a wider grid might gain a little. In the classification task all six tuned models sit at a grid edge (the simplest setting for the linear model, SVM and tree, the most neighbours for KNN, and boosting's learning rate and iteration cap too): the signal is weak, so flexible models overfit and the ROC-AUC of every model stays between 0.61 and 0.65.

**Survey weights.** Each respondent stands for a different number of graduates, so the fits use `weight / mean(weight)` as `sample_weight` (every model except KNN, which has none). The weights are very unequal (0.001 to 102.89 times the mean): the Kish effective sample size is **9,006** against 63,440 training workers (14%), so the weighted models are noisier than the row count suggests. We checked that `GridSearchCV` slices the weights per fold: its RMSE for one Ridge model equals a manual loop that slices them (0.54294 in both), while a fit without weights gives 0.51986. CV scores are unweighted, so they are not comparable with the weighted test metrics in D4.

**Salary residual.** For the satisfaction model we add `salary_residual`, the log salary minus the salary the tuned boosting model predicts for the worker's profile: positive means paid more than expected, negative less. For training workers the prediction is **out-of-fold** (`cross_val_predict`, 3 folds), so no worker is predicted by a model that saw them; the in-sample residuals are smaller (standard deviation 0.477 against 0.493 out-of-fold), which would leak information about the salary. For test workers we use the boosting model fitted on all of train (standard deviation 0.482). The residual correlates weakly with `very_satisfied` (0.085, against 0.103 for the log salary itself). One limit: inside the classification models' own CV, the residual of a fit-fold row still comes from a boosting model that saw that row's salary in its validation fold, a stacking-style leak confined to CV (the held-out test set is unaffected), so the classification CV scores above may be slightly optimistic.

![Out-of-fold salary residual of the training workers: centred at zero (mean 0.017), with long tails on both sides.](figures/salary_residual_hist.png)

## D3. Evaluation metrics

**Regression.** RMSE on `log_salary` was the tuning score and is the primary metric: it penalises large errors and, on the log scale, treats a 10% error the same for a teacher and a banker. MAE and RMSE in dollars (after `exp`) give the error in money, and R² the share of the variation in log salary that the features explain.

**Classification.** ROC-AUC is the primary metric: it measures how well the model ranks very satisfied workers above the others over every threshold, so it does not depend on the 0.5 cut-off and is fair with 44 / 56 classes. Accuracy alone is not enough, because answering "not very satisfied" for everyone already scores 56%. We also report the spec's TPR (recall: very satisfied workers found), TNR (the others correctly rejected), precision and F1 at the 0.5 threshold. Every metric is given unweighted (the sample) and weighted with the survey weights (an estimate for all US graduates).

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

**Final models.** By the CV score (decision 5) the final models are **boosting** for salary and the **random forest** for satisfaction, and the test set agrees: both are also best on test. Boosting wins every regression metric (R² 0.613, MAE \$33,349) and needs no subsample, unlike SVM. For satisfaction, forest and boosting tie (AUC 0.656) and logistic regression is only 0.008 behind, so the extra flexibility buys little; the signal is weak and most models favour TNR over TPR at 0.5 (forest misses 4,724 of 6,969 very satisfied workers). The weighted metrics are worse for every model (boosting RMSE 0.550), so the graduates with large weights are harder to predict.

![Final salary model: predicted against actual, and residuals](figures/regression_residuals.png)

The salary residuals are centred (mean 0.024) but much wider for predicted salaries under \$50,000 (standard deviation 0.728 against 0.429), where part-time and part-year pay is hard to predict; the top-coded salaries form a flat row the model cannot reach. 53.8% of workers are predicted within 25% of their true salary.

**Per career.** One model serves all careers, so we check it in each (test rows only).

| Career | Test rows | RMSE (log) | R² (log) | ROC-AUC | Accuracy |
|---|---|---|---|---|---|
| Computing | 1,878 | 0.397 | 0.423 | 0.611 | 0.582 |
| Business | 2,465 | 0.532 | 0.450 | 0.662 | 0.617 |
| Teaching | 1,545 | 0.480 | 0.652 | 0.633 | 0.634 |
| Medicine | 1,845 | 0.531 | 0.479 | 0.656 | 0.620 |
| Science | 3,568 | 0.365 | 0.581 | 0.645 | 0.599 |
| Other | 4,560 | 0.545 | 0.627 | 0.678 | 0.632 |

The salary model works in every career, best in Teaching (R² 0.652); the satisfaction model is weakest in Computing (AUC 0.611), so computing's satisfaction drivers are the least certain.

**What drives pay and satisfaction in each career.** Permutation importance (Breiman, 2001) shuffles one input column in the test rows of one career and measures how much the final model's score falls (5 repeats); it uses the raw columns, needs no refit and is measured on unseen rows.

![Permutation importance of the top 8 columns per career: salary (top), satisfaction (bottom)](figures/importance_by_career.png)

Hours per year drive pay in all three careers, most in Teaching (RMSE rises by 0.156, against 0.073 in Business and 0.029 in Computing). After hours, computing pay depends on the employer (region, sector, size) and teaching pay on benefits and degree level. Satisfaction has other drivers: degree–job match in Computing (0.025 AUC), salary in Business and Teaching (0.012 and 0.013), with `salary_residual` in the top five only for Teaching. These importances describe what the model relies on, not causes.
