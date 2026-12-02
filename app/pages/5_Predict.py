import numpy as np
import streamlit as st

from common import clean_data, labels, metrics, model
from src.pipeline import model_columns

st.title("Predict salary and satisfaction")
st.caption("Fill in a profile. Columns not on the form take the most common value in the data.")

df = clean_data()
m = metrics()


def choose(label, column):
    """A selectbox over the survey codes of a column, shown with their labels; default = most common code."""
    names = labels(column)
    codes = sorted(df[column].astype(str).unique(), key=lambda code: (len(code), code))
    default = str(df[column].mode()[0])
    return st.selectbox(label, codes, index=codes.index(default), format_func=lambda code: names.get(code, code))


col1, col2 = st.columns(2)
with col1:
    groups = sorted(df["occupation_group"].unique())
    occupation_group = st.selectbox("Occupation group", groups, index=groups.index(df["occupation_group"].mode()[0]))
    degree_level = choose("Highest degree", "degree_level")
    degree_field = choose("Field of highest degree", "degree_field")
    degree_job_match = choose("Job related to degree", "degree_job_match")
    age = st.slider("Age", 20, 75, 35)
with col2:
    hours_per_week = st.slider("Hours per week", 5, 80, 40)
    weeks_per_year = st.slider("Weeks paid per year", 10, 52, 52)
    employer_sector = choose("Employer sector", "employer_sector")
    employer_size = choose("Employer size", "employer_size")
    remote_work = choose("Remote work", "remote_work")

# start from the most common value of every column, then overwrite the form inputs
row = df.mode().iloc[[0]].copy()
row["occupation_group"] = occupation_group
row["career"] = df.loc[df["occupation_group"] == occupation_group, "career"].mode()[0]
row["degree_level"] = degree_level
row["degree_field"] = degree_field
row["degree_job_match"] = int(degree_job_match)
row["employer_sector"] = employer_sector
row["employer_size"] = int(employer_size)
row["remote_work"] = remote_work
row["age"] = age
row["hours_per_week"] = hours_per_week
row["weeks_per_year"] = weeks_per_year
row["hours_per_year"] = hours_per_week * weeks_per_year
row["years_since_degree"] = max(age - 23, 0)  # assumes the degree at about 23
row["years_in_job"] = min(row["years_in_job"].iloc[0], row["years_since_degree"].iloc[0])

salary_model = model("regression", m["final_model"]["regression"])
satisfaction_model = model("classification", m["final_model"]["classification"])
log_salary = salary_model.predict(row[model_columns("regression")])[0]
# the satisfaction model receives the predicted salary, so the salary residual is 0 (paid as expected)
row["log_salary"] = log_salary
row["salary_residual"] = 0.0
probability = satisfaction_model.predict_proba(row[model_columns("classification")])[0, 1]

st.divider()
col1, col2, col3 = st.columns(3)
col1.metric("Career", row["career"].iloc[0])
col2.metric("Predicted annual salary", f"${np.exp(log_salary):,.0f}")
col3.metric("Probability of being very satisfied", f"{probability:.1%}")
st.caption(f"Salary model: {m['final_model']['regression']}; satisfaction model: {m['final_model']['classification']}. "
           "Typical salary error (MAE) on the test set: "
           f"${m['test']['regression'][m['final_model']['regression']]['MAE ($)']:,.0f}. "
           "These are associations in survey data, not career advice.")
