import time

import streamlit as st
from sklearn.base import clone

from common import TASK_LABELS, model, train_test
from src.evaluation import classification_metrics, regression_metrics, scores_of
from src.pipeline import RANDOM_STATE, SUBSAMPLE, TARGET, make_models, model_columns

st.title("Train a model")
st.caption(f"Trains on a random {SUBSAMPLE:,}-row sample of the training set so it finishes in seconds, "
           "then scores on the full test set. The saved models in the notebook use all training rows.")

task = st.radio("Task", list(TASK_LABELS), format_func=TASK_LABELS.get, horizontal=True)
name = st.selectbox("Model", ["linear", "knn", "tree", "forest", "boosting"])

params = {}
if name == "linear":
    label = "alpha (Ridge penalty)" if task == "regression" else "C (inverse penalty)"
    key = "model__alpha" if task == "regression" else "model__C"
    params[key] = st.select_slider(label, [0.001, 0.01, 0.1, 1.0, 10.0, 100.0], value=1.0)
elif name == "knn":
    params["model__n_neighbors"] = st.slider("n_neighbors", 1, 100, 15)
    params["model__weights"] = st.radio("weights", ["uniform", "distance"], horizontal=True)
elif name == "tree":
    params["model__max_depth"] = st.slider("max_depth", 2, 20, 8)
    params["model__min_samples_leaf"] = st.slider("min_samples_leaf", 1, 200, 50)
elif name == "forest":
    params["model__n_estimators"] = st.slider("n_estimators", 10, 200, 50, step=10)
    params["model__max_depth"] = st.slider("max_depth", 2, 20, 12)
else:
    params["model__learning_rate"] = st.select_slider("learning_rate", [0.01, 0.05, 0.1, 0.2, 0.5], value=0.1)
    params["model__max_depth"] = st.slider("max_depth", 2, 10, 3)

if st.button("Train"):
    train, test = train_test()
    sample = train.sample(SUBSAMPLE, random_state=RANDOM_STATE)
    columns = model_columns(task)
    if task == "classification":
        # salary_residual from the saved boosting model; in-sample for these rows (the notebook uses out-of-fold),
        # which is good enough for a quick demo
        boosting = model("regression", "boosting")
        sample = sample.assign(salary_residual=sample["log_salary"] - boosting.predict(sample[model_columns("regression")]))
    pipeline = clone(make_models(task)[name][0]).set_params(**params)
    fit_params = {} if name == "knn" else {"model__sample_weight": sample["weight"] / sample["weight"].mean()}
    start = time.time()
    pipeline.fit(sample[columns], sample[TARGET[task]], **fit_params)
    seconds = time.time() - start
    if task == "regression":
        result = regression_metrics(test["log_salary"], pipeline.predict(test[columns]))
    else:
        result = classification_metrics(test["very_satisfied"], pipeline.predict(test[columns]),
                                        scores_of(pipeline, test[columns]))
    st.success(f"Trained in {seconds:.1f} s on {len(sample):,} rows")
    st.dataframe({k: round(float(v), 4) for k, v in result.items()})
