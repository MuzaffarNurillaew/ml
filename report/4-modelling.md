# Modelling

Both tasks are supervised. We trained seven algorithms for each and tuned them with `GridSearchCV` (3-fold cross-validation on training data, replacing a separate validation set), passing survey weights as `sample_weight` so the models describe all US graduates (step 3.1).

| Model | How it works, and why we tried it | Tuned (what it controls) | Best: salary / satisfaction |
|---|---|---|---|
| Baseline | predicts the median or the majority class; the score to beat | none | n/a |
| Ridge / Logistic | a weighted sum of features; simple and explainable, but assumes effects add up | `alpha` / `C` (penalty strength) | 100 / 0.01 |
| KNN | averages the most similar workers; no assumptions about shape | `n_neighbors` (5, 15, 40) | 15 / 40 |
| SVM (RBF) | draws a curved boundary with the widest margin (Cortes and Vapnik, 1995) | `C` (error penalty: 0.1, 1, 10) | 1 / 0.1 |
| Decision tree | readable if-then splits, but overfits easily | `max_depth`, `min_samples_leaf` | 12, 50 / 5, 50 |
| Random forest | averages 100 trees on random samples, cancelling their noise (Breiman, 2001) | same, per tree | 12, 5 / 12, 20 |
| Gradient boosting | adds small trees one by one, each fixing the last one's errors (Friedman, 2001) | `learning_rate`, `max_depth`, `max_iter` | 0.05, 6, 300 / 0.05, 3, 300 |

Two things did not go to plan. KNN and SVM were far too slow on 63,000 rows, so we tuned them on a fixed 10,000-row sample (step 3.3). And in classification most best settings landed on the *simplest* end of the grid: with a weak signal, flexible models only memorise noise.

**Metrics.** For salary we tune on RMSE of log salary, which treats a 10% miss alike at \$40,000 and \$400,000; MAE in dollars is readable and R² gives the share explained. For satisfaction **ROC-AUC** is primary because it does not depend on a threshold, while accuracy misleads (always answering "not very satisfied" already scores 56%). TPR and TNR matter too: a career tool that errs in only one direction misleads.

**Salary, test set (step 4.1)**

| Model | MAE (\$) | RMSE (log) | R² (log) |
|---|---|---|---|
| Baseline | 53,519 | 0.779 | -0.008 |
| Ridge | 35,807 | 0.509 | 0.569 |
| KNN | 35,217 | 0.510 | 0.569 |
| SVM | 34,091 | 0.493 | 0.597 |
| Tree | 39,594 | 0.569 | 0.462 |
| Forest | 36,260 | 0.517 | 0.557 |
| **Boosting** | **33,349** | **0.483** | **0.613** |

**Satisfaction, test set (step 4.2)**

| Model | TPR | TNR | AUC | Precision | F1 |
|---|---|---|---|---|---|
| Baseline | 0.000 | 1.000 | 0.500 | 0.000 | 0.000 |
| Logistic | 0.440 | 0.753 | 0.648 | 0.583 | 0.502 |
| KNN | 0.328 | 0.815 | 0.621 | 0.582 | 0.419 |
| SVM | 0.320 | 0.828 | 0.628 | 0.593 | 0.415 |
| Tree | 0.498 | 0.674 | 0.611 | 0.545 | 0.520 |
| **Forest** | 0.322 | 0.845 | **0.656** | 0.619 | 0.424 |
| Boosting | 0.421 | 0.775 | 0.656 | 0.594 | 0.493 |

![ROC curves of the seven classifiers](figures/roc_curves.png)

**Final models** (step 4.3). Each final model was picked by cross-validation score, and the test set agreed. **Gradient boosting** predicts salary best on MAE, log RMSE and R² (0.613); only its dollar RMSE is marginally behind SVM's. For satisfaction **random forest** wins (AUC 0.656), tied with boosting, but plain logistic regression is only 0.008 behind: extra flexibility buys little here. At the default threshold the forest is cautious, catching only a third of very satisfied workers (TPR 0.322).

![Final salary model: predicted against actual, and residuals](figures/regression_residuals.png)

Errors are much wider below \$50,000 predicted, where part-time pay is hard to guess.

**What drives each career** (step 4.5). Permutation importance shuffles one column within a career's test rows and measures how much the score drops.

![Top drivers per career: salary (top), satisfaction (bottom)](figures/importance_by_career.png)

Hours per year drive pay in all three careers, most strongly in teaching (shuffling it raises RMSE by 0.156, against 0.029 in computing). Satisfaction has different drivers: degree–job match leads in computing, while salary leads in business and teaching.
