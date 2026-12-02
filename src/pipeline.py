"""Shared code for the notebook and the Streamlit app.

load_data() returns the 32 selected survey columns under their snake_case names
(data/column_names.csv -> data/nscg.csv, made once by scripts/rename_columns.py).
Everything after loading uses these names only.
"""

import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier, DummyRegressor
from sklearn.ensemble import (HistGradientBoostingClassifier, HistGradientBoostingRegressor,
                              RandomForestClassifier, RandomForestRegressor)
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.model_selection import GridSearchCV, KFold, StratifiedKFold, train_test_split
from sklearn.neighbors import KNeighborsClassifier, KNeighborsRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC, SVR
from sklearn.tree import DecisionTreeClassifier, DecisionTreeRegressor

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
DATA_URL = "https://ncses.nsf.gov/822/assets/0/files/college_grads_2023.zip"
ZIP_PATH = DATA_DIR / "college_grads_2023.zip"
RAW_CSV_PATH = DATA_DIR / "pcg23Public" / "epcg23.csv"
DATA_PATH = DATA_DIR / "nscg.csv"

RANDOM_STATE = 42
SURVEY_YEAR = 2023  # reference week: 1 February 2023

# Our names for the selected columns, by topic. What each survey column means: data/metadata.csv.
_NAMES = pd.read_csv(DATA_DIR / "column_names.csv", dtype=str)
TARGETS = ["salary", "job_satisfaction"]
FEATURES = [n for n in _NAMES["name"] if n not in TARGETS]
TOPICS = _NAMES.groupby("topic", sort=False)["name"].agg(list).to_dict()

NUMERIC = ["salary", "hours_per_week", "weeks_per_year", "job_start_year", "degree_year", "age", "weight"]

# Codes that mean "no answer" rather than a real value (codebook: "Logical Skip", "Refused", ...).
# "L" is the skip code of every coded column; the ones below are the exceptions.
SKIP_CODES = {
    "salary": ["9999998"], "hours_per_week": ["98"], "weeks_per_year": ["98"], "job_start_year": ["9998"],  # numeric columns
    "occupation": ["999989"], "industry": ["9998", "9990"],
}


def skip_to_nan(df: pd.DataFrame) -> pd.DataFrame:
    """Replace every skip code by NaN."""
    df = df.replace("L", pd.NA)
    for col, codes in SKIP_CODES.items():
        df[col] = df[col].replace(codes, pd.NA)
    return df


def to_numeric(df: pd.DataFrame) -> pd.DataFrame:
    """Convert the numeric columns from text to numbers."""
    df = df.copy()
    for col in NUMERIC:
        df[col] = pd.to_numeric(df[col])
    return df


def drop_zero_salary(df: pd.DataFrame) -> pd.DataFrame:
    """Remove respondents with a salary of 0: not possible for a year of paid work, and log(0) is undefined."""
    return df[df["salary"] != 0]


def value_labels(name: str) -> dict[str, str]:
    """Code -> official label of one of our columns (e.g. job_satisfaction: '1' -> 'Very satisfied'), from the codebook."""
    from src.codebook import load_value_labels  # parses data/pcg23Public/Ldpcg23.sps

    survey_column = _NAMES.set_index("name").at[name, "column"]
    return load_value_labels()[survey_column]


def keep_employed(df: pd.DataFrame) -> pd.DataFrame:
    """Keep respondents with a job: only they have a salary and a satisfaction answer."""
    return df[df["salary"].notna()]


MIN_SALARY = 1000  # below this a year of paid work is implausible (step 2.5 of notebooks/Preparation.ipynb)
MISSING_AS_UNKNOWN = ["industry", "federal_funding"]  # the only columns with gaps among employed graduates


def drop_low_salary(df: pd.DataFrame) -> pd.DataFrame:
    """Remove salaries below MIN_SALARY (this includes the zeros)."""
    return df[df["salary"] >= MIN_SALARY]


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """Employed graduates only, no duplicates, no implausible salaries, no gaps, plus log_salary
    (steps 2.2 to 2.7 of notebooks/Preparation.ipynb)."""
    df = keep_employed(df)
    df = df.drop_duplicates()
    df = drop_low_salary(df)
    df = df.copy()
    for column in MISSING_AS_UNKNOWN:
        df[column] = df[column].fillna("unknown")  # a constant, so nothing is learned from the data
    assert not df.isna().any().any(), "gaps left after cleaning"
    df["log_salary"] = np.log(df["salary"])
    return df


def occupation_labels() -> dict[str, str]:
    """Minor-group code -> official label (e.g. '11' -> 'Computer and information scientists'), from data/occupations.csv."""
    occupations = pd.read_csv(ROOT / "data" / "occupations.csv", dtype=str)
    return occupations[occupations["level"] == "group"].set_index("code")["label"].to_dict()


def add_occupation_group(df: pd.DataFrame) -> pd.DataFrame:
    """Add occupation_group: the official minor occupation group, i.e. the first two digits of occupation.

    Checked on the data: this equals the survey's own N3OCPRNG column in every row.
    """
    df = df.copy()
    df["occupation_group"] = df["occupation"].str[:2].map(occupation_labels())
    return df


# Occupations are rolled up into six careers. Two files drive it, both in data/:
#   occupations.csv  - every official code + label, extracted from the codebook by scripts/extract_occupations.py
#   career_rules.csv - our judgement: which code belongs to which career (a 2-digit code is an official
#                      occupation group, a 6-digit code a single occupation). Anything not listed is "Other".
CAREERS = ["Computing", "Business", "Teaching", "Medicine", "Science", "Other"]


def load_career_rules() -> pd.DataFrame:
    """career_rules.csv with the official label of each code, checked against occupations.csv."""
    occupations = pd.read_csv(ROOT / "data" / "occupations.csv", dtype=str)
    rules = pd.read_csv(ROOT / "data" / "career_rules.csv", dtype=str)
    assert rules["code"].is_unique, "a code is assigned to two careers"
    assert set(rules["career"]) <= set(CAREERS), "unknown career in career_rules.csv"
    unknown = set(rules["code"]) - set(occupations["code"])
    assert not unknown, f"codes not in occupations.csv: {sorted(unknown)}"
    return rules.merge(occupations, on="code")


def add_career(df: pd.DataFrame) -> pd.DataFrame:
    """Add career (one of CAREERS), and missing for people without a job."""
    rules = load_career_rules()
    by_code = dict(zip(rules["code"], rules["career"]))

    def career_of(occupation):
        if pd.isna(occupation):
            return pd.NA
        # a single-occupation rule beats the rule of its group
        return by_code.get(occupation, by_code.get(occupation[:2], "Other"))

    df = df.copy()
    df["career"] = df["occupation"].map(career_of)
    return df


def add_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add the derived columns and turn the two ordered answers into numbers (steps 2.9 to 2.11 of the Preparation notebook)."""
    df = df.copy()
    df["years_since_degree"] = SURVEY_YEAR - df["degree_year"]
    df["years_in_job"] = SURVEY_YEAR - df["job_start_year"]
    df["hours_per_year"] = df["hours_per_week"] * df["weeks_per_year"]
    df["very_satisfied"] = (df["job_satisfaction"] == "1").astype(int)
    # Ordered codes: employer_size 1 (10 or fewer employees) to 8 (25000+), degree_job_match 1 (closely related) to 3 (not related)
    df["employer_size"] = df["employer_size"].astype(int)
    df["degree_job_match"] = df["degree_job_match"].astype(int)
    return df


def prepare() -> pd.DataFrame:
    """The modelling table: load, convert, add occupation group and career, clean, add features."""
    df = skip_to_nan(load_data())
    df = to_numeric(df)
    df = add_occupation_group(df)
    df = add_career(df)
    df = clean(df)
    return add_features(df)


NUMERIC_FEATURES = ["age", "hours_per_week", "weeks_per_year", "hours_per_year",
                    "years_since_degree", "years_in_job", "employer_size", "degree_job_match"]
CATEGORICAL_FEATURES = ["career", "occupation_group", "industry", "employer_sector", "employer_region",
                        "new_business", "federal_funding", "supervises_others", "remote_work",
                        "health_insurance", "pension_plan", "profit_sharing", "paid_leave",
                        "main_activity", "main_activity_group", "degree_level", "degree_field",
                        "sex", "marital_status", "children_at_home", "race_ethnicity",
                        "born_in_us", "us_citizen"]


def features_for(task: str) -> list[str]:
    """Feature columns of a task: "regression" (predict log_salary) or "classification" (predict very_satisfied).
    The satisfaction model may also use the salary; the salary model of course may not."""
    if task == "regression":
        return NUMERIC_FEATURES + CATEGORICAL_FEATURES
    return NUMERIC_FEATURES + CATEGORICAL_FEATURES + ["log_salary"]


def build_preprocessor(numeric: list[str], categorical: list[str]) -> ColumnTransformer:
    """Impute and scale the numbers, impute and one-hot encode the categories.
    Put it inside a Pipeline with the model, so it is fitted on training rows only."""
    numeric_steps = Pipeline([
        ("impute", SimpleImputer(strategy="median")),
        ("scale", StandardScaler()),
    ])
    categorical_steps = Pipeline([
        ("impute", SimpleImputer(strategy="most_frequent")),
        # min_frequency: rare categories share one "infrequent" column; sparse_output=False because
        # HistGradientBoosting does not accept sparse input
        ("onehot", OneHotEncoder(handle_unknown="ignore", min_frequency=200, sparse_output=False)),
    ])
    return ColumnTransformer([("numeric", numeric_steps, numeric), ("categorical", categorical_steps, categorical)])


def split_data(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """80 / 20 split into train and test, stratified on career and very_satisfied together.
    Both parts keep the weight column (not a feature: used as sample_weight in the next stages)."""
    strata = df["career"] + "_" + df["very_satisfied"].astype(str)
    return train_test_split(df, test_size=0.2, random_state=RANDOM_STATE, stratify=strata)


TARGET = {"regression": "log_salary", "classification": "very_satisfied"}
SCORING = {"regression": "neg_root_mean_squared_error", "classification": "roc_auc"}
SUBSAMPLE = 10_000  # KNN and SVM are slow on 63,000 rows, so they use this many training rows


def model_columns(task: str) -> list[str]:
    """Columns the models of a task read: features_for(task), plus salary_residual for classification
    (the residual is added to train and test by notebooks/Models.ipynb)."""
    if task == "regression":
        return features_for(task)
    return features_for(task) + ["salary_residual"]


def make_models(task: str) -> dict:
    """The seven models of a task as {name: (pipeline, param_grid)}. Every pipeline is the preprocessor
    plus one estimator, so the preprocessing is fitted inside each cross-validation fold."""
    if task == "regression":
        models = {
            "baseline": (DummyRegressor(strategy="median"), {}),
            "linear": (Ridge(), {"model__alpha": [0.1, 1, 10, 100]}),
            "knn": (KNeighborsRegressor(), {"model__n_neighbors": [5, 15, 40]}),
            "svm": (SVR(kernel="rbf"), {"model__C": [0.1, 1, 10]}),
            "tree": (DecisionTreeRegressor(random_state=RANDOM_STATE),
                     {"model__max_depth": [5, 8, 12], "model__min_samples_leaf": [20, 50]}),
            "forest": (RandomForestRegressor(n_estimators=100, random_state=RANDOM_STATE),
                       {"model__max_depth": [8, 12], "model__min_samples_leaf": [5, 20]}),
            "boosting": (HistGradientBoostingRegressor(random_state=RANDOM_STATE),
                         {"model__learning_rate": [0.05, 0.1], "model__max_depth": [3, 6], "model__max_iter": [100, 300]}),
        }
    else:
        models = {
            "baseline": (DummyClassifier(strategy="prior"), {}),
            "linear": (LogisticRegression(max_iter=1000), {"model__C": [0.01, 0.1, 1, 10]}),
            "knn": (KNeighborsClassifier(), {"model__n_neighbors": [5, 15, 40]}),
            "svm": (SVC(kernel="rbf"), {"model__C": [0.1, 1, 10]}),
            "tree": (DecisionTreeClassifier(random_state=RANDOM_STATE),
                     {"model__max_depth": [5, 8, 12], "model__min_samples_leaf": [20, 50]}),
            "forest": (RandomForestClassifier(n_estimators=100, random_state=RANDOM_STATE),
                       {"model__max_depth": [8, 12], "model__min_samples_leaf": [5, 20]}),
            "boosting": (HistGradientBoostingClassifier(random_state=RANDOM_STATE),
                         {"model__learning_rate": [0.05, 0.1], "model__max_depth": [3, 6], "model__max_iter": [100, 300]}),
        }
    columns = model_columns(task)
    numeric = [c for c in columns if c not in CATEGORICAL_FEATURES]
    pipelines = {}
    for name, (estimator, grid) in models.items():
        preprocessor = build_preprocessor(numeric, CATEGORICAL_FEATURES)
        pipelines[name] = (Pipeline([("prep", preprocessor), ("model", estimator)]), grid)
    return pipelines


def tune_models(task: str, train: pd.DataFrame, weights: pd.Series) -> dict:
    """GridSearchCV (3 folds) for every model of a task, on train only. Returns {name: fitted search}.
    weights are the survey weights, passed to every model that accepts sample_weight (not KNN).
    KNN and SVM use a fixed random subsample of train; the CV score is unweighted."""
    columns = model_columns(task)
    if task == "regression":
        cv = KFold(n_splits=3, shuffle=True, random_state=RANDOM_STATE)
    else:
        cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=RANDOM_STATE)
    subsample = train.sample(SUBSAMPLE, random_state=RANDOM_STATE)
    searches = {}
    for name, (pipeline, grid) in make_models(task).items():
        data = subsample if name in ["knn", "svm"] else train
        fit_params = {} if name == "knn" else {"model__sample_weight": weights[data.index]}
        search = GridSearchCV(pipeline, grid, scoring=SCORING[task], cv=cv, n_jobs=-1)  # n_jobs on this level only
        start = time.time()
        search.fit(data[columns], data[TARGET[task]], **fit_params)
        print(f"{task} {name}: {time.time() - start:.0f} s")
        searches[name] = search
    return searches


def download_data() -> None:
    """Download and unzip the dataset (64 MB) if it is not on disk yet."""
    if not ZIP_PATH.exists():
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        print(f"Downloading {DATA_URL} ...")
        urllib.request.urlretrieve(DATA_URL, ZIP_PATH)
    if not RAW_CSV_PATH.exists():
        with zipfile.ZipFile(ZIP_PATH) as z:
            z.extractall(DATA_DIR)


def load_data() -> pd.DataFrame:
    """The selected columns under our names, as text so codes like 'L' and '09' are kept exactly."""
    if not DATA_PATH.exists():
        download_data()
        subprocess.run([sys.executable, str(ROOT / "scripts" / "rename_columns.py")], check=True)
    return pd.read_csv(DATA_PATH, dtype=str)
