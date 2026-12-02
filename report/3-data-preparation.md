# C. Dataset Preparation

We clean the survey to **79,301** employed graduates, add four derived columns, and turn 31 features into 197 scaled and one-hot columns, using a pipeline fitted on the training set only. A stratified 80 / 20 split leaves 63,440 workers for training and 15,861 for testing.

## C1. Employed graduates only

Both targets exist only for people with a job, and the other 14,806 respondents (unemployed or outside the labour force) have no value to predict or impute, so we keep the **79,800 employed graduates**. The skip codes and column types were handled during the EDA (B7).

## C2. Duplicates and impossible values

No row is duplicated. A salary of 0 is impossible for a year of paid work and has no logarithm, so we remove the 287 such workers, leaving **79,513**. We keep the 212 salaries of 1 to 999 dollars for now: small positive amounts can be real, and there is no clear line between error and low pay.

## C3. Outliers

The salaries above \$500,000 are top-coded by the survey (the mean of all salaries above that value), so they are real high earners and we keep them. Hours above 80 a week are real too, since the survey codes 96 as "96 hours or more", so we cap nothing. Dividing salary by the hours worked in a year shows that the 212 workers earning under \$1,000 receive a median of \$0.38 an hour and 86% of them are below the minimum wage, so we remove them, leaving **79,301**. The next band (\$1,000 to \$4,999) is also low (median \$6.92 an hour, 52% below the minimum wage), but self-employed and family workers are not covered by a minimum wage and the answers could be correct, so we keep it. The \$1,000 line is a judgement call.

## C4. Missing values

Two columns still have gaps among the employed: `industry` (486 workers, refused or uncodeable) and `federal_funding` (91, a question about 2020 that they skipped). The gaps are under 0.7% and not random, so we fill both with the category "unknown", a constant that cannot leak information from the test set.

## C5. Log transform of salary

Salary is strongly right-skewed (skew 4.75), so a few very high salaries would dominate the squared error. We model its logarithm (skew -1.33) and convert predictions back with the exponential when we report dollars. The whole sequence is the function `clean()` in `src/pipeline.py`, used by both the notebook and the app.

## C6. Scaling and encoding

The numeric columns have very different ranges (`age` 19 to 75, `hours_per_year` 1 to 4,992), so we standardise them (mean 0, standard deviation 1), which KNN, SVM, Ridge and logistic regression need. The 23 categorical columns are one-hot encoded, one 0/1 column per category with no assumed order, and categories with fewer than 200 training rows (`min_frequency=200`) share one "infrequent" column, which affects 5 columns and keeps `industry` (265 values) manageable. Median and most-frequent imputers protect the pipeline against a missing value in the app: a test row with two blanked values was transformed without error. The 31 feature columns become **197** model columns (8 numeric, 189 one-hot).

## C7. Feature engineering

We add four columns. `years_since_degree` and `years_in_job` (2023 minus the degree year and the job start year) replace calendar years with durations that are easier to explain, but `years_since_degree` stays correlated with `age` at 0.84, so we keep both and let the models decide. `hours_per_year` (hours per week times weeks per year) has the strongest rank correlation with log salary (0.40), more than `age` (0.16). `very_satisfied` (1 if "Very satisfied") is the classification target, with 43.9% positives, so the classes need no resampling.

## C8. Train / test split

We split the 79,301 workers 80 / 20 into **63,440 training and 15,861 test** workers (`random_state=42`), stratified on career and satisfaction together, so each career has the same share of very satisfied workers in both parts (for example Teaching 40.3% in both). The test set stays unseen until the final evaluation, and every step that learns from data (the imputers, the scaler, the encoder) sits in a pipeline fitted on the training rows only, so no test information leaks into training.
