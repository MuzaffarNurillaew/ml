# ---
# jupyter:
#   kernelspec:
#     display_name: ml (3.12.3)
#     language: python
#     name: python3
# ---

# %% [markdown]
# # Model evaluation
#
# Section D3-D4 of the report. We score the 14 pipelines tuned in `Models.ipynb` **once** on the held-out test set (15,861 workers), compare them, pick the final model of each task, and then ask the research question: what drives pay and satisfaction in Computing, Business and Teaching. Nothing is refitted here: every model is loaded from `models/`.

# %%
import json
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.metrics import ConfusionMatrixDisplay, RocCurveDisplay

sys.path.insert(0, "..")
from src.evaluation import (MODEL_NAMES, MODELS_DIR, classification_metrics, importance_by_career, load_clean,
                            load_model, regression_metrics, scores_of, test_set, weighted_median)
from src.pipeline import CAREERS, ROOT, model_columns

FIGURES = ROOT / "report" / "figures"
test = test_set()  # the same 80 / 20 split as in training, plus salary_residual from the saved boosting model
with open(MODELS_DIR / "metrics.json") as f:
    metrics = json.load(f)  # CV scores from Models.ipynb; we add the test results to it at the end
{"test rows": len(test), "very satisfied share": round(test["very_satisfied"].mean(), 3)}

# %% [markdown]
# ## 4.1 Regression on the test set
#
# **Why:** RMSE on `log_salary` is the score the models were tuned on, so it is the main comparison; MAE and RMSE in dollars (after `exp`) say how far off a prediction is in money, and R² says how much of the variation in log salary the features explain. Each metric is computed twice: unweighted (the sample) and weighted with `weight` (an estimate for all US graduates).

# %%
X_reg = test[model_columns("regression")]
regression_predictions = {}
rows = {}
for name in MODEL_NAMES:
    regression_predictions[name] = load_model("regression", name).predict(X_reg)
    unweighted = regression_metrics(test["log_salary"], regression_predictions[name])
    weighted = regression_metrics(test["log_salary"], regression_predictions[name], weight=test["weight"])
    rows[name] = unweighted | {"weighted " + k: v for k, v in weighted.items()}
regression_table = pd.DataFrame(rows).T
regression_table.round(3)

# %% [markdown]
# **What it shows.** Boosting is best on every metric except RMSE in dollars, where SVM is marginally lower (\$70,426 against \$70,662): RMSE 0.483 in log dollars (baseline 0.779), R² 0.613, and a typical error (MAE) of \$33,349. SVM (0.493) beats Ridge and KNN (0.509, 0.510) despite training on only 10,000 rows, and the single tree is worst (0.569). The weighted errors are larger for every model (boosting 0.550), so graduates who stand for many people are harder to predict than the sample suggests.

# %% [markdown]
# ## 4.2 Classification on the test set
#
# **Why:** the coursework's example table (TPR, TNR, AUC, recall, precision) plus accuracy and F1. ROC-AUC is the main metric: it was the tuning score, it does not depend on a threshold, and it is fair with 44 / 56 classes, where a model that always says "not very satisfied" already gets 56% accuracy. TPR (recall) is the share of very satisfied workers found, TNR the share of the others correctly rejected. SVC has no `predict_proba`, so its ROC curve uses `decision_function`.

# %%
X_cls = test[model_columns("classification")]
y_cls = test["very_satisfied"]
classification_predictions = {}
classification_scores = {}
rows = {}
for name in MODEL_NAMES:
    model = load_model("classification", name)
    classification_predictions[name] = model.predict(X_cls)
    classification_scores[name] = scores_of(model, X_cls)
    unweighted = classification_metrics(y_cls, classification_predictions[name], classification_scores[name])
    weighted = classification_metrics(y_cls, classification_predictions[name], classification_scores[name],
                                      weight=test["weight"])
    rows[name] = unweighted | {"weighted " + k: v for k, v in weighted.items()}
classification_table = pd.DataFrame(rows).T
classification_table.round(3)

# %% [markdown]
# **What it shows.** Every model beats the baseline, but the signal is weak: the best ROC-AUC is 0.656 (forest and boosting), and accuracy is at most 0.619 against 0.561 for always answering "not very satisfied". The baseline shows why accuracy alone misleads: 56% accuracy with a TPR of 0. At the 0.5 threshold most models favour TNR over TPR (forest 0.845 against 0.322); the tree finds the most very satisfied workers (TPR 0.498) at the cost of the lowest TNR (0.674).

# %% [markdown]
# **Confusion matrices and ROC curves.** The confusion matrix shows the four counts behind TPR and TNR at the default threshold (0.5), the ROC curve shows the trade-off between them over every threshold.

# %%
fig, axes = plt.subplots(2, 4, figsize=(16, 7.5))
for ax, name in zip(axes.flat, MODEL_NAMES):
    ConfusionMatrixDisplay.from_predictions(y_cls, classification_predictions[name], ax=ax, colorbar=False,
                                            display_labels=["not very", "very"])
    ax.set_title(name)
axes.flat[-1].axis("off")
plt.tight_layout()
plt.savefig(FIGURES / "confusion_matrices.png", dpi=150, bbox_inches="tight")
plt.show()

fig, ax = plt.subplots(figsize=(6, 6))
for name in MODEL_NAMES:
    RocCurveDisplay.from_predictions(y_cls, classification_scores[name], name=name, ax=ax)
ax.set_title("ROC curves, test set")
plt.savefig(FIGURES / "roc_curves.png", dpi=150, bbox_inches="tight")
plt.show()

# %% [markdown]
# **What it shows.** The confusion matrices confirm that every model predicts "not very satisfied" more often than it should (forest: 4,724 very satisfied workers missed, 1,380 false alarms). The ROC curves of forest, boosting and logistic regression lie almost on top of each other, well above the diagonal and the tree, so the ranking does not depend on the threshold.

# %% [markdown]
# ## 4.3 Final model per task
#
# **Why:** the final model is the one with the best **cross-validation** score on the training set, so the test set is not used to choose; it only confirms the choice.

# %%
cv = pd.DataFrame({task: {name: metrics[task][name]["cv_score"] for name in MODEL_NAMES}
                   for task in ["regression", "classification"]})
final = {"regression": cv["regression"].idxmax(), "classification": cv["classification"].idxmax()}
{"final regression model (best CV)": final["regression"],
 "best regression model on test (RMSE log)": regression_table["RMSE (log)"].idxmin(),
 "final classification model (best CV)": final["classification"],
 "best classification model on test (ROC-AUC)": classification_table["ROC-AUC"].idxmax()}

# %% [markdown]
# **What it shows.** The best-CV model is also the best on the test set for both tasks: boosting for salary, the random forest for satisfaction. The test set confirms the choice rather than making it. Forest and boosting tie on test ROC-AUC (0.656), and logistic regression is only 0.008 behind and far easier to explain, which is worth remembering when reading the importances.

# %% [markdown]
# **Predicted against actual salary, and residuals, for the final regression model.** The residual plot checks whether the errors are centred at zero over the whole salary range or grow at the ends.

# %%
predicted = regression_predictions[final["regression"]]
residuals = test["log_salary"] - predicted
fig, axes = plt.subplots(1, 2, figsize=(13, 5))
axes[0].hexbin(predicted, test["log_salary"], gridsize=60, bins="log", cmap="Blues")
low, high = test["log_salary"].min(), test["log_salary"].max()
axes[0].plot([low, high], [low, high], color="black", linewidth=1)
axes[0].set_xlabel("predicted log salary")
axes[0].set_ylabel("actual log salary")
axes[0].set_title("Predicted against actual (line = perfect)")
axes[1].hexbin(predicted, residuals, gridsize=60, bins="log", cmap="Blues")
axes[1].axhline(0, color="black", linewidth=1)
axes[1].set_xlabel("predicted log salary")
axes[1].set_ylabel("residual (actual - predicted)")
axes[1].set_title("Residuals")
plt.savefig(FIGURES / "regression_residuals.png", dpi=150, bbox_inches="tight")
plt.show()

# share of workers whose salary is predicted within 25% of the truth
within_25 = (np.abs(np.exp(predicted) / np.exp(test["log_salary"]) - 1) <= 0.25).mean()
{"residual mean": round(residuals.mean(), 3), "within 25% of the true salary": round(within_25, 3),
 "residual std, predicted below $50,000": round(residuals[predicted < np.log(50_000)].std(), 3),
 "residual std, predicted $50,000 or more": round(residuals[predicted >= np.log(50_000)].std(), 3)}

# %% [markdown]
# **What it shows.** The predictions follow the diagonal and the residuals are centred (mean 0.024), so there is no systematic bias over most of the range. The errors are much larger for low predicted salaries (standard deviation 0.728 below \$50,000 against 0.429 above): part-time and part-year pay is hard to predict from the features. The flat row at the top is the top-coded salaries, which the model cannot reach. 53.8% of workers are predicted within 25% of their true salary.

# %% [markdown]
# ## 4.4 Per-career results
#
# **Why:** one model serves all careers, so we check that it works about equally well in each career before comparing their drivers. Each row uses only the test workers of that career.

# %%
rows = {}
for career in CAREERS:
    in_career = (test["career"] == career).to_numpy()
    reg = regression_metrics(test["log_salary"][in_career], regression_predictions[final["regression"]][in_career])
    cls = classification_metrics(y_cls[in_career], classification_predictions[final["classification"]][in_career],
                                 classification_scores[final["classification"]][in_career])
    rows[career] = {"test rows": int(in_career.sum()), "RMSE (log)": reg["RMSE (log)"], "R² (log)": reg["R² (log)"],
                    "ROC-AUC": cls["ROC-AUC"], "Accuracy": cls["Accuracy"]}
career_table = pd.DataFrame(rows).T
career_table.round(3)

# %% [markdown]
# **What it shows.** The salary model explains the most variation within Teaching (R² 0.652) and the least within Computing (0.423), where salaries are high and close together (RMSE 0.397). The satisfaction model is weakest in Computing (ROC-AUC 0.611) and best in Business (0.662) among the three focus careers, so its drivers are least certain for computing workers.

# %% [markdown]
# **Survey-weighted population estimates.** The weights turn the sample into estimates for all US graduates: the weighted median salary and the weighted share of very satisfied workers in each career, over all 79,301 cleaned workers.

# %%
df = load_clean()
rows = {}
for career in CAREERS:
    group = df[df["career"] == career]
    rows[career] = {"workers": len(group), "graduates represented (millions)": group["weight"].sum() / 1e6,
                    "median salary": group["salary"].median(),
                    "weighted median salary": weighted_median(group["salary"], group["weight"]),
                    "weighted very satisfied": np.average(group["very_satisfied"], weights=group["weight"])}
population_table = pd.DataFrame(rows).T
population_table.round(3)

# %% [markdown]
# **What it shows.** Weighting lowers the median salary in every career except medicine (Teaching \$68,000 to \$56,000, Business \$116,000 to \$105,000), because the sample over-represents better-paid groups. Computing still pays the most (\$120,000 weighted) and Business still has the most very satisfied workers (50.4%), Teaching the fewest (36.4%) and the lowest pay.

# %% [markdown]
# ## 4.5 What drives pay and satisfaction in each career
#
# **Why:** this answers the research question. **Permutation importance** shuffles one input column at a time in the test rows of one career and measures how much the final model's score drops (RMSE of `log_salary`; ROC-AUC); a large drop means the model relies on that column for that career. It works on the raw columns (a whole category, not one one-hot column), needs no refit, and is computed on test rows the model never saw (5 repeats, `random_state=42`). `career` itself is constant within a career, so its importance is zero there.

# %%
focus = ["Computing", "Business", "Teaching"]
importance = {}
for task in ["regression", "classification"]:
    importance[task] = importance_by_career(load_model(task, final[task]), task, test, focus)

fig, axes = plt.subplots(2, 3, figsize=(16, 9))
for row, (task, title) in enumerate([("regression", "salary: increase in RMSE (log)"),
                                     ("classification", "very satisfied: drop in ROC-AUC")]):
    for col, career in enumerate(focus):
        top = importance[task][career].sort_values(ascending=False).head(8)
        axes[row, col].barh(top.index[::-1], top.values[::-1])
        axes[row, col].set_title(f"{career}: {title}")
plt.tight_layout()
plt.savefig(FIGURES / "importance_by_career.png", dpi=150, bbox_inches="tight")
plt.show()

{task: {career: importance[task][career].sort_values(ascending=False).head(5).round(4).to_dict() for career in focus}
 for task in importance}

# %% [markdown]
# **What it shows.** **Pay** depends above all on `hours_per_year` in all three careers, but how much differs: shuffling it raises the RMSE by 0.156 in Teaching (many part-year contracts), 0.073 in Business and 0.029 in Computing. After hours, computing pay depends on *where and for whom* (region, sector, size), teaching pay on *benefits and degree* (health insurance, degree level, pension) and business pay on degree, remote work and employer size. **Satisfaction** is driven by different things: in Computing the fit between degree and job matters most (0.025 AUC), in Business and Teaching the salary itself (0.012 and 0.013), and the over- or under-payment `salary_residual` appears among the top drivers only in Teaching. All satisfaction importances are small (at most 0.025 AUC), matching the weak overall signal; they describe what the model uses, not causes.

# %% [markdown]
# ## 4.6 Saving the results for the app
#
# **Why:** the Streamlit dashboard reads these numbers instead of recomputing them, so the app and the report show the same results.

# %%
metrics["final_model"] = final
metrics["test"] = {"regression": regression_table.to_dict(orient="index"),
                   "classification": classification_table.to_dict(orient="index")}
metrics["per_career"] = career_table.to_dict(orient="index")
metrics["population"] = population_table.to_dict(orient="index")
metrics["importance"] = {task: importance[task].to_dict() for task in importance}
with open(MODELS_DIR / "metrics.json", "w") as f:
    json.dump(metrics, f, indent=2, default=float)
list(metrics)

# %% [markdown]
# ## 4.7 Key findings
#
# **Key findings.**
#
# 1. **Pay is predictable, satisfaction much less so.** The final boosting model explains 61% of the variation in log salary (test R² 0.613), while the best satisfaction model reaches a ROC-AUC of only 0.656: being very satisfied depends mostly on things the survey does not measure.
# 2. **Pay and satisfaction rank the careers differently.** Computing pays the most (weighted median \$120,000), Business has the most very satisfied workers (50.4%), and Teaching is last on both (\$56,000, 36.4%).
# 3. **The drivers differ by career.** Hours worked drive pay everywhere, most of all in Teaching. After that, computing pay depends on the employer, teaching pay on benefits and degree level. Satisfaction depends on doing work related to one's degree in Computing, and on salary in Business and Teaching.
# 4. **Model choice.** Boosting (salary) and the random forest (satisfaction) win on CV and on test; the gain over the linear models is small for satisfaction (0.008 AUC), so a simpler model would give almost the same answer.
