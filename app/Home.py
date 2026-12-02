import streamlit as st

from common import clean_data, metrics

st.set_page_config(page_title="Careers: pay and satisfaction", layout="wide")
st.title("Programming vs business vs teaching")
st.subheader("What drives pay and job satisfaction among US graduates?")

st.markdown("""
MLDA coursework 1 (6COSC017C-n), student ID 17920.

**Data.** National Survey of College Graduates (NSCG) 2023, public-use file, published by
NCSES (U.S. National Science Foundation):
[source page](https://ncses.nsf.gov/explore-data/microdata/national-survey-college-graduates).
After cleaning: employed graduates only, one row per worker.

**Two supervised tasks.**
1. *Regression:* predict the annual salary (modelled as `log_salary`).
2. *Classification:* predict whether a worker is *very satisfied* with the job.

Seven models per task were tuned with cross-validation and scored once on a held-out test set.
Use the pages on the left: explore the data, see the preprocessing, train a model, read the
evaluation dashboard, or predict for your own profile.
""")

df = clean_data()
m = metrics()
regression = m["test"]["regression"][m["final_model"]["regression"]]
classification = m["test"]["classification"][m["final_model"]["classification"]]
population = m["population"]

col1, col2, col3, col4 = st.columns(4)
col1.metric("Workers after cleaning", f"{len(df):,}")
col2.metric(f"Salary R² ({m['final_model']['regression']})", f"{regression['R² (log)']:.3f}")
col3.metric(f"Satisfaction ROC-AUC ({m['final_model']['classification']})", f"{classification['ROC-AUC']:.3f}")
col4.metric("Typical salary error (MAE)", f"${regression['MAE ($)']:,.0f}")

st.markdown("**Headline (survey-weighted, all US graduates):**")
for career in ["Computing", "Business", "Teaching"]:
    row = population[career]
    st.markdown(f"- **{career}:** median salary ${row['weighted median salary']:,.0f}, "
                f"{row['weighted very satisfied']:.1%} very satisfied")
st.markdown("Computing pays the most, business is the most satisfying, and teaching is last on both. "
            "Hours worked drive pay in every career; satisfaction depends on degree-job match in computing "
            "and on salary in business and teaching.")
