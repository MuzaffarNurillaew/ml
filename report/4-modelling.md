# D. Modelling

## D0. Summary

We tune seven models for each of two tasks, salary regression (target `log_salary`) and satisfaction classification (target `very_satisfied`), with one preparation pipeline per model, 3-fold cross-validation (CV) on the training set only, and the survey weights in every fit that accepts them. Boosting is the best salary model (RMSE 0.4937 in log dollars against 0.7917 for the baseline) and the random forest the best satisfaction model (ROC-AUC 0.6514 against 0.5). KNN and SVM are tuned and fitted on a fixed random subsample of 10,000 training rows because they are slow on 63,440; the other five models use all training rows. The test set is not touched here.

## D1. The algorithms

**Baseline.** It predicts the training median (regression) or the class prior (classification), so it learns nothing from the features. It is the score every real model must beat, and it shows how much of the result comes from the features.

**Ridge and logistic regression.** Both fit a weighted sum of the features, Ridge to the log salary and logistic regression to the log-odds of "very satisfied", and both shrink the coefficients with a penalty. They assume a linear, additive effect of each feature, which is biased when effects interact (a degree pays differently in each career), but they are fast and explainable, and the one-hot columns let them learn one effect per category.

**KNN.** It predicts from the mean (or vote) of the `n_neighbors` most similar workers, with similarity measured as distance on the standardised columns. It assumes that close workers behave alike, which suffers when the preprocessed table it trains on still has 126 columns (128 for classification, which adds `salary_residual`), and it cannot use `sample_weight`; we keep it because it is a lecture algorithm and a model-free comparison.

**SVM (RBF kernel).** It fits a smooth, non-linear boundary in the standardised feature space: for regression (SVR) it ignores errors smaller than a margin, and for classification (SVC) it separates the classes with the widest margin, with the penalty `C` controlling how many points may sit inside or on the wrong side of that margin. It scales badly with rows, which is why it uses the 10,000-row subsample.

**Decision tree.** It splits the workers again and again on the feature value that best separates the target, giving readable rules ("computing, 10 years in the job, ..."). It has high variance (a different sample gives a different tree) and a single tree overfits unless its depth is limited, so we tune the depth and the leaf size.

**Random forest.** It averages 100 trees, each grown on a bootstrap sample with a random subset of features at each split, which cancels most of the variance of a single tree. It handles interactions and mixed feature types without scaling and is hard to overfit, but its predictions are less explainable than one tree.

**Histogram gradient boosting.** It adds small trees one after another, each correcting the errors of the sum so far, and bins the features into histograms to be fast on 63,440 rows. It captures interactions and non-linear effects and usually gives the best accuracy on tables like ours, but it can overfit if it has too many iterations; sklearn's built-in early stopping on an internal validation split guards against this, so `max_iter` only caps the number of trees and the best regression model stops itself at 145 trees against a grid of up to 300 (219 for classification), which is why the learning rate and the tree depth matter more than the cap.

## D2. Tuning

Every model sits in a `Pipeline` with the preprocessor, so imputing, scaling and encoding are fitted on the training part of each CV fold only. `GridSearchCV` uses 3 folds (shuffled, stratified for classification, `random_state=42`) and runs in parallel at one level only (the grid search, not the models). The CV score selects the model: the negative RMSE of `log_salary` for regression, and the ROC-AUC for classification, which ranks satisfied above unsatisfied workers whatever the threshold and suits classes that are 44 / 56 without resampling.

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

**Survey weights.** Each respondent stands for a different number of graduates, so the fits use `weight / mean(weight)` as `sample_weight` (every model except KNN, which has none). The weights are very unequal (0.001 to 102.89 times the mean): the Kish effective sample size is **9,006** against 63,440 training workers (14%), so the weighted models are noisier than the row count suggests. We checked that `GridSearchCV` slices the weights per fold: its RMSE for one Ridge model equals a manual loop that slices them (0.54294 in both), while a fit without weights gives 0.51986. CV scores are unweighted, so they are not comparable with the weighted test metrics of Stage 5.

**Salary residual.** For the satisfaction model we add `salary_residual`, the log salary minus the salary the tuned boosting model predicts for the worker's profile: positive means paid more than expected, negative less. For training workers the prediction is **out-of-fold** (`cross_val_predict`, 3 folds), so no worker is predicted by a model that saw them; the in-sample residuals are smaller (standard deviation 0.477 against 0.493 out-of-fold), which would leak information about the salary. For test workers we use the boosting model fitted on all of train (standard deviation 0.482). The residual correlates weakly with `very_satisfied` (0.085, against 0.103 for the log salary itself). One limit: inside the classification models' own CV, the residual of a fit-fold row still comes from a boosting model that saw that row's salary in its validation fold, a stacking-style leak confined to CV (the held-out test set is unaffected), so the classification CV scores above may be slightly optimistic.

![Out-of-fold salary residual of the training workers: centred at zero (mean 0.017), with long tails on both sides.](figures/salary_residual_hist.png)
