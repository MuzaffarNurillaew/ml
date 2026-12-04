# C. Dataset Preparation

We clean the survey to **79,301** employed graduates, add four derived columns, and turn 31 features into 197 scaled/one-hot columns via a pipeline fitted on train only. A stratified 80/20 split leaves 63,440 training and 15,861 test workers.

## C1. Employed graduates only

Both targets exist only for people with a job, so the other 14,806 respondents (unemployed/outside the labour force) are dropped, leaving the **79,800 employed graduates**.

## C2. Duplicates and impossible values

No row is duplicated. Salary 0 is impossible for a year of paid work (no logarithm), so we remove 287 such workers, leaving **79,513**.

## C3. Outliers

Salaries above \$500,000 are survey top-coded means of real high earners, so kept; hours above 80 are real too (96 = "96+"), so capped nothing. Dividing salary by annual hours shows the 212 workers earning under \$1,000 receive a median \$0.38/hour (86% below minimum wage), so we remove them, leaving **79,301**. The \$1,000–4,999 band is also low (median \$6.92/hour) but self-employed/family workers aren't covered by minimum wage, so we keep it — a judgement call.

## C4. Missing values

Two columns still have gaps among the employed: `industry` (486, refused/uncodeable) and `federal_funding` (91). Under 0.7% and not random, so both are filled with "unknown", a constant that cannot leak test information.

## C5. Log transform of salary

Salary is strongly right-skewed (skew 4.75); we model its logarithm (skew -1.33) and exponentiate predictions back to dollars. The full sequence is `clean()` in `src/pipeline.py`, shared by the notebook and the app.

## C6. Scaling and encoding

Numeric columns (`age` 19–75, `hours_per_year` 1–4,992) are standardised (needed by KNN, SVM, Ridge, logistic regression). The 23 categorical columns are one-hot encoded; categories under 200 training rows (`min_frequency=200`) share one "infrequent" column, keeping `industry` (265 values) manageable. Median/most-frequent imputers protect the app against missing inputs. The 31 feature columns become **197** model columns.

## C7. Feature engineering

Four added columns: `years_since_degree` and `years_in_job` (2023 minus degree/job-start year) replace calendar years with interpretable durations (kept despite 0.84 correlation with `age`, letting models decide); `hours_per_year` has the strongest rank correlation with log salary (0.40, vs. 0.16 for `age`); `very_satisfied` is the classification target.

## C8. Train/test split

80/20 split into **63,440 training, 15,861 test** workers (`random_state=42`), stratified on career × satisfaction together, so each career keeps the same satisfied share in both parts. The test set stays unseen until final evaluation; every learned step (imputers, scaler, encoder) sits in a pipeline fitted on training rows only.
