import matplotlib.pyplot as plt
import seaborn as sns
import streamlit as st

from common import clean_data, labels

st.title("Data exploration")

df = clean_data()
careers = st.multiselect("Careers", sorted(df["career"].unique()), default=sorted(df["career"].unique()))
data = df[df["career"].isin(careers)]
st.write(f"{len(data):,} workers selected")

numeric = ["salary", "log_salary", "age", "hours_per_week", "weeks_per_year", "hours_per_year",
           "years_since_degree", "years_in_job"]

st.header("Summary statistics")
st.dataframe(data[numeric].describe().T.round(2))

st.header("Distribution of a numeric column")
column = st.selectbox("Column", numeric)
fig, ax = plt.subplots(figsize=(8, 3.5))
ax.hist(data[column], bins=60)
ax.set_xlabel(column)
ax.set_ylabel("workers")
st.pyplot(fig)

st.header("Correlation heatmap (Spearman)")
st.caption("Rank correlation, because salary is skewed and employer size and degree-job match are ordered codes.")
corr_columns = numeric + ["employer_size", "degree_job_match", "very_satisfied"]
fig, ax = plt.subplots(figsize=(9, 7))
sns.heatmap(data[corr_columns].corr(method="spearman"), annot=True, fmt=".2f", cmap="coolwarm", vmin=-1, vmax=1, ax=ax)
st.pyplot(fig)

st.header("Share of very satisfied workers by category")
category = st.selectbox("Category", ["career", "degree_level", "employer_sector", "remote_work", "degree_job_match",
                                     "employer_size", "degree_field"])
share = data.groupby(data[category].astype(str))["very_satisfied"].agg(["mean", "count"])
if category != "career":
    share.index = [labels(category).get(code, code) for code in share.index]
share = share.sort_values("mean")
fig, ax = plt.subplots(figsize=(8, 0.4 * len(share) + 1))
ax.barh(share.index, share["mean"])
ax.axvline(data["very_satisfied"].mean(), color="black", linewidth=1, label="all selected workers")
ax.set_xlabel("share very satisfied")
ax.legend()
st.pyplot(fig)
st.dataframe(share.rename(columns={"mean": "share very satisfied", "count": "workers"}).round(3))
