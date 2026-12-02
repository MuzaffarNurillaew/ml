# C. Dataset Preparation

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
