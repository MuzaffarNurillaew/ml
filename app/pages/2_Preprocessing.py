import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st
from sklearn.preprocessing import StandardScaler

from common import clean_data, prep_summary

st.title("Preprocessing")

st.header("Cleaning steps")
st.caption("Rows left after each step (from data/prep_summary.json, written by `make clean-data`).")
summary = pd.Series(prep_summary(), name="rows").to_frame()
summary["removed"] = (-summary["rows"].diff()).fillna(0).astype(int)
st.dataframe(summary)
st.markdown("""
- **Employed only:** both targets exist only for people with a job.
- **Salary 0 and under $1,000 removed:** impossible or implausible for a year of paid work (log(0) is undefined).
- **Kept on purpose:** top-coded salaries (real high earners) and hours up to 96 a week.
- **Missing values:** `industry` and `federal_funding` gaps become the category "unknown"; the pipeline also has
  median / most-frequent imputers so a blank input never breaks a prediction.
""")

df = clean_data()

st.header("Log transform of salary")
log = st.toggle("Apply the log transform", value=True)
values = df["log_salary"] if log else df["salary"]
fig, ax = plt.subplots(figsize=(8, 3.5))
ax.hist(values / 1000 if not log else values, bins=80)
ax.set_xlabel("log salary" if log else "salary ($ thousands)")
st.pyplot(fig)
st.write({"skew": round(values.skew(), 2), "mean": round(values.mean(), 2), "median": round(values.median(), 2)})

st.header("Standardisation")
st.caption("KNN, SVM and the linear models need columns on one scale; the pipeline uses StandardScaler (mean 0, std 1).")
column = st.selectbox("Numeric column", ["age", "hours_per_week", "weeks_per_year", "hours_per_year",
                                         "years_since_degree", "years_in_job"])
scale = st.toggle("Standardise", value=False)
values = df[[column]].to_numpy()
if scale:
    values = StandardScaler().fit_transform(values)
fig, ax = plt.subplots(figsize=(8, 3.5))
ax.hist(values.ravel(), bins=60)
ax.set_xlabel(f"{column} (standardised)" if scale else column)
st.pyplot(fig)
st.write({"mean": round(float(np.mean(values)), 3), "std": round(float(np.std(values)), 3)})

st.header("Outliers (IQR rule)")
column = st.selectbox("Column to check", ["salary", "hours_per_week", "age"])
q1, q3 = df[column].quantile([0.25, 0.75])
low, high = q1 - 1.5 * (q3 - q1), q3 + 1.5 * (q3 - q1)
outside = ((df[column] < low) | (df[column] > high)).mean()
st.write({"lower fence": round(low, 1), "upper fence": round(high, 1), "share outside": round(outside, 3)})
st.markdown("We keep these rows: by the survey documentation they are real values (top-coded salaries, long hours).")
