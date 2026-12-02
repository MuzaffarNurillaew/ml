# Stage 3: features, scaling, split (tasks T11 to T13)

Shared rules and decisions: `specs/README.md` (read it first).

Notebook `notebooks/Preparation.ipynb`, new steps 2.9 onward. Report `report/3-data-preparation.md`: a 2-sentence summary at the top, then C6 onward.

**`src/pipeline.py`**
1. `add_features(df)` adds `years_since_degree = SURVEY_YEAR - degree_year`, `years_in_job = SURVEY_YEAR - job_start_year`, `hours_per_year = hours_per_week * weeks_per_year`, and `very_satisfied` (1 if `job_satisfaction == "1"`). It converts `employer_size` and `degree_job_match` to numbers (ordered codes).
2. `prepare()` returns the modelling table: load, `skip_to_nan`, `to_numeric`, `add_occupation_group`, `add_career`, `clean`, `add_features`. Expected: 79,301 rows, no gaps.
3. Column lists, defined once:
   - `NUMERIC_FEATURES` (8): `age`, `hours_per_week`, `weeks_per_year`, `hours_per_year`, `years_since_degree`, `years_in_job`, `employer_size`, `degree_job_match`.
   - `CATEGORICAL_FEATURES` (23): `career`, `occupation_group`, `industry`, `employer_sector`, `employer_region`, `new_business`, `federal_funding`, `supervises_others`, `remote_work`, `health_insurance`, `pension_plan`, `profit_sharing`, `paid_leave`, `main_activity`, `main_activity_group`, `degree_level`, `degree_field`, `sex`, `marital_status`, `children_at_home`, `race_ethnicity`, `born_in_us`, `us_citizen`.
   - Not features: the targets (`salary`, `log_salary`, `job_satisfaction`, `very_satisfied`), `weight`, `occupation` (replaced by `occupation_group` and `career`), `degree_year` and `job_start_year` (replaced by the derived years).
   - `features_for(task)`: the 31 columns for `"regression"`; the same plus `log_salary` for `"classification"`.
4. `build_preprocessor(numeric, categorical)`: a `ColumnTransformer` with `SimpleImputer(median)` + `StandardScaler` for numbers, and `SimpleImputer(most_frequent)` + `OneHotEncoder(handle_unknown="ignore", min_frequency=200, sparse_output=False)` for categories (`HistGradientBoosting` does not accept sparse input). No gaps remain after `clean()`; the imputers make the pipeline safe for the app.
5. `split_data(df)`: 80 / 20 with `random_state=RANDOM_STATE`, stratified on `career` combined with `very_satisfied`. Returns `train, test`, both still carrying the `weight` column (not a feature; Stages 4 and 5 use it as `sample_weight`).

**Notebook** (a markdown "why" and "what it shows" for each): show the new columns and why each helps (`age` and `degree_year` are correlated at -0.84 in the EDA); the final lists of numeric and categorical columns; the split sizes and the share of `very_satisfied` per career in train and test; fit the preprocessor on `train` only and print the number of encoded columns; a leakage check that `salary`, `log_salary` and the survey codes are not in the regression features.

**Report** (compact): C6 scaling and encoding (why standardise, why one-hot, why `min_frequency`), C7 feature engineering (the four columns above and why), C8 train/test split (80 / 20, stratified on career and satisfaction, preprocessing fitted on train only to avoid leakage).

**Also**
- `scripts/save_clean.py` + `make clean-data`: write `data/clean.csv` (the `prepare()` table, committed) and `data/prep_summary.json` (row counts after each cleaning step, used by the app).
- Tick T11, T12, T13 in `tasks.md`.

**Accept when:** `make notebook` runs `EDA` and `Preparation` without errors; `prepare()` returns 79,301 rows with no gaps; train and test sizes are 63,440 and 15,861; the preprocessor transforms a test row containing a missing value without error; `make report` builds.
