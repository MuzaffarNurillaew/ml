"""Test-set evaluation of the saved models (notebooks/Evaluation.ipynb and the app).

The models are loaded from models/*.joblib and never refitted here.
"""

import joblib
import numpy as np
import pandas as pd
from sklearn.inspection import permutation_importance
from sklearn.metrics import (accuracy_score, confusion_matrix, f1_score, mean_absolute_error, precision_score,
                             r2_score, recall_score, roc_auc_score, root_mean_squared_error)

from src.pipeline import CATEGORICAL_FEATURES, RANDOM_STATE, ROOT, model_columns, split_data

MODEL_NAMES = ["baseline", "linear", "knn", "svm", "tree", "forest", "boosting"]
MODELS_DIR = ROOT / "models"


def load_clean() -> pd.DataFrame:
    """The modelling table saved by `make clean-data`. Categories are read as text so codes like '09' stay exact."""
    dtypes = {column: str for column in CATEGORICAL_FEATURES}
    return pd.read_csv(ROOT / "data" / "clean.csv", dtype=dtypes)


def load_model(task: str, name: str):
    return joblib.load(MODELS_DIR / f"{task}_{name}.joblib")


def add_salary_residual(test: pd.DataFrame) -> pd.DataFrame:
    """salary_residual of the test rows: log salary minus the prediction of the saved boosting model,
    which was fitted on all of train (the same rule as in notebooks/Models.ipynb)."""
    boosting = load_model("regression", "boosting")
    test = test.copy()
    test["salary_residual"] = test["log_salary"] - boosting.predict(test[model_columns("regression")])
    return test


def test_set() -> pd.DataFrame:
    """The held-out test rows (the same 80 / 20 split as in training), with salary_residual."""
    _, test = split_data(load_clean())
    return add_salary_residual(test)


def regression_metrics(y_log, predicted_log, weight=None) -> dict:
    """MAE and RMSE in dollars (after exp), RMSE and R² on log_salary. weight=None gives the unweighted version."""
    dollars, predicted_dollars = np.exp(y_log), np.exp(predicted_log)
    return {
        "MAE ($)": mean_absolute_error(dollars, predicted_dollars, sample_weight=weight),
        "RMSE ($)": root_mean_squared_error(dollars, predicted_dollars, sample_weight=weight),
        "RMSE (log)": root_mean_squared_error(y_log, predicted_log, sample_weight=weight),
        "R² (log)": r2_score(y_log, predicted_log, sample_weight=weight),
    }


def scores_of(model, X) -> np.ndarray:
    """A score that ranks the rows by how likely they are 'very satisfied': the probability,
    or the distance to the boundary for SVC, which has no predict_proba here."""
    if hasattr(model, "predict_proba"):
        return model.predict_proba(X)[:, 1]
    return model.decision_function(X)


def classification_metrics(y, predicted, scores, weight=None) -> dict:
    """The coursework's example table: TPR (= recall), TNR, AUC, precision, plus accuracy and F1."""
    tn, fp, fn, tp = confusion_matrix(y, predicted, sample_weight=weight).ravel()
    return {
        "Accuracy": accuracy_score(y, predicted, sample_weight=weight),
        "Precision": precision_score(y, predicted, sample_weight=weight, zero_division=0),
        "Recall (TPR)": recall_score(y, predicted, sample_weight=weight),
        "TNR": float(tn / (tn + fp)),
        "F1": f1_score(y, predicted, sample_weight=weight, zero_division=0),
        "ROC-AUC": roc_auc_score(y, scores, sample_weight=weight),
    }


def weighted_median(values: pd.Series, weights: pd.Series) -> float:
    """The value below which half of the total weight lies (the median of the represented graduates)."""
    order = values.sort_values().index
    cumulative = weights[order].cumsum()
    return values[order][cumulative >= weights.sum() / 2].iloc[0]


def importance_by_career(model, task: str, test: pd.DataFrame, careers: list[str]) -> pd.DataFrame:
    """Permutation importance on the raw input columns, computed separately on the test rows of each career.
    Importance = how much the score gets worse when one column is shuffled (RMSE of log_salary; ROC-AUC)."""
    columns = model_columns(task)
    target = "log_salary" if task == "regression" else "very_satisfied"
    scoring = "neg_root_mean_squared_error" if task == "regression" else "roc_auc"
    table = {}
    for career in careers:
        rows = test[test["career"] == career]
        result = permutation_importance(model, rows[columns], rows[target], scoring=scoring,
                                        n_repeats=5, random_state=RANDOM_STATE, n_jobs=-1)
        table[career] = pd.Series(result.importances_mean, index=columns)
    return pd.DataFrame(table)
