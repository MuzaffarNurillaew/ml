# Data Preparation

Cleaning left **79,301** workers, and every learned step sits in a scikit-learn `Pipeline` fitted on training rows only, so test data never leaks in. The Preparation notebook (steps 2.2 to 2.13) shows row counts before and after each step.

**Errors and outliers.** There were no duplicate rows (step 2.3). Then 287 workers reported a salary of \$0, impossible for paid work, so they went (step 2.4). Stranger were 212 workers earning under \$1,000 a year: salary divided by hours worked gave them a median of **\$0.38 an hour**, clearly an error, so they went too (step 2.5). Top-coded salaries and 96-hour weeks stayed, because they describe real people.

**Missing values** (step 2.6). The two gappy columns, `industry` and `federal_funding` (under 0.7%), were filled with "unknown": a refusal may carry meaning, and a constant cannot leak test information.

**Feature engineering** (step 2.9). We added `years_since_degree` and `years_in_job` (clearer than calendar years) and `hours_per_year` (hours × weeks), which handles teachers' short contract years and has the strongest rank correlation with log salary (0.40). For satisfaction we added a **salary residual**: how far a person's pay sits above or below what the salary model predicts for someone like them. Are underpaid people less happy? It is computed out-of-fold, so no worker's own salary leaks in (Models notebook, step 3.4).

**Encoding and scaling** (step 2.12). The 23 categorical columns are one-hot encoded, with categories under 200 training rows merged into one. Numeric columns are standardised, because KNN, SVM and linear models are thrown off when hours per year (up to 4,992) dwarfs age (19–75), giving 197 model columns.

**Split** (step 2.11). An 80/20 split, stratified on career and satisfaction together, gives **63,440 training and 15,861 test** workers.
