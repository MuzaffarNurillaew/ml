import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.metrics import ConfusionMatrixDisplay, RocCurveDisplay

from common import TASK_LABELS, metrics, model, train_test
from src.evaluation import MODEL_NAMES, scores_of
from src.pipeline import model_columns

st.title("Evaluation dashboard")
m = metrics()
st.caption(f"Held-out test set. Final models (best cross-validation score): salary = **{m['final_model']['regression']}**, "
           f"satisfaction = **{m['final_model']['classification']}**.")

task = st.radio("Task", list(TASK_LABELS), format_func=TASK_LABELS.get, horizontal=True)
table = pd.DataFrame(m["test"][task]).T.loc[MODEL_NAMES]
cv = pd.Series({name: m[task][name]["cv_score"] for name in MODEL_NAMES})

st.header("Metrics on the test set")
st.dataframe(table.round(3))

st.header("Model comparison")
main = "RMSE (log)" if task == "regression" else "ROC-AUC"
comparison = pd.DataFrame({"test": table[main], "cross-validation": -cv if task == "regression" else cv})
fig, ax = plt.subplots(figsize=(8, 3.5))
comparison.plot.bar(ax=ax)
ax.set_ylabel(main + (" (lower is better)" if task == "regression" else " (higher is better)"))
st.pyplot(fig)

st.header("Plots for one model")
name = st.selectbox("Model", MODEL_NAMES, index=MODEL_NAMES.index(m["final_model"][task]))
_, test = train_test()
X = test[model_columns(task)]
fitted = model(task, name)
if task == "regression":
    predicted = fitted.predict(X)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    axes[0].hexbin(predicted, test["log_salary"], gridsize=50, bins="log", cmap="Blues")
    axes[0].plot([7, 14], [7, 14], color="black", linewidth=1)
    axes[0].set_xlabel("predicted log salary")
    axes[0].set_ylabel("actual log salary")
    axes[1].hexbin(predicted, test["log_salary"] - predicted, gridsize=50, bins="log", cmap="Blues")
    axes[1].axhline(0, color="black", linewidth=1)
    axes[1].set_xlabel("predicted log salary")
    axes[1].set_ylabel("residual")
    st.pyplot(fig)
else:
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.5))
    ConfusionMatrixDisplay.from_predictions(test["very_satisfied"], fitted.predict(X), ax=axes[0], colorbar=False,
                                            display_labels=["not very", "very"])
    RocCurveDisplay.from_predictions(test["very_satisfied"], scores_of(fitted, X), name=name, ax=axes[1])
    axes[1].plot([0, 1], [0, 1], color="grey", linestyle="--")
    st.pyplot(fig)

st.header("Per career (final models)")
st.dataframe(pd.DataFrame(m["per_career"]).T.round(3))

st.header("What drives each career (permutation importance)")
st.caption("How much the final model's score gets worse when one column is shuffled in the test rows of a career.")
importance = pd.DataFrame(m["importance"][task])
career = st.selectbox("Career", list(importance.columns))
top = importance[career].sort_values(ascending=False).head(10)
fig, ax = plt.subplots(figsize=(8, 4))
ax.barh(top.index[::-1], top.values[::-1])
ax.set_xlabel("increase in RMSE (log)" if task == "regression" else "drop in ROC-AUC")
st.pyplot(fig)

st.header("Survey-weighted population estimates")
st.dataframe(pd.DataFrame(m["population"]).T.round(3))
