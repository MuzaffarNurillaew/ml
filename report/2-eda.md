# B. Exploratory Data Analysis

## B1. Shape of the data

`epcg23.csv` has **94,606 rows and 548 columns** (one row per respondent, one column per survey question), far more than we need.

## B2. Column selection

`scripts/fetch_metadata.py` reads the NCSES Excel dictionary into `data/metadata.csv` (description, question, who was asked). We keep the 267 columns asked of everyone, workers, or anyone who has worked; drop the two targets, the 18 `SAT*`/`FAC*` job-aspect items (satisfaction leaks) and a duplicate occupation code (246 left); then keep **30 features** by topic, dropping repeats of one fact (coarser occupation codes, prior-degree blocks), history columns (how degrees were paid for) and single-group indicators (24 race columns, kept combined instead). Sex, race and citizenship stay as legitimate predictors, discussed again under ethics.

## B3. Loading

The 32 columns (2 targets, 30 features) are listed in `data/column_names.csv`; `scripts/rename_columns.py` selects and renames them once to snake_case (`N3OCPR` → `occupation`), saving `data/nscg.csv`. Columns are read as text so codes like `09` or `L` are kept exact, giving **94,606 rows × 32 columns**.

## B4. Missing values

Skip codes (`L`, `9999998`, `98`) are replaced with NaN. Nineteen columns, including both targets, are missing for the same **14,806 respondents (15.7%)**: the unemployed and those outside the labour force, to whom no job question applied. The modelling population is the **79,800 employed graduates**; among them only `industry` (499 gaps) and `federal_funding` (99) have gaps.

## B5. From occupations to careers

The 129 detailed occupations are rolled into six careers via two extracted tables, `data/occupations.csv` (official codes/labels, `scripts/extract_occupations.py`) and `data/career_rules.csv` (our assignment, checked that every code exists and is assigned once): **Computing** (computer/information scientists, programmers), **Business** (non-S&E managers), **Teaching** (pre-college and postsecondary), **Medicine** (health occupations), **Science** (scientists and engineers), **Other**.

## B6. Summary statistics

From here on we describe the 79,800 employed graduates. The 7 numeric columns differ widely in centre and spread:

| Column | Mean | Median | Std | Skew | Min | Max |
|---|---|---|---|---|---|---|
| `salary` (\$) | 109,414 | 94,500 | 88,989 | 4.7 | 0 | 976,934 |
| `hours_per_week` | 40.9 | 40 | 11.0 | -0.3 | 1 | 96 |
| `weeks_per_year` | 50.4 | 52 | 5.7 | -4.6 | 1 | 52 |
| `age` | 41.9 | 39 | 13.0 | 0.5 | 19 | 75 |
| `weight` | 702.5 | 188.4 | 1,724.2 | 10.0 | 1 | 72,566 |

Salary is strongly right-skewed (mean \$15,000 above the median), suggesting a log transform. Hours cluster around full-time (67% work 35–45 hours, 89% paid 52 weeks). Weights vary 385-fold between median and max, so some respondents represent far more graduates than others; the scales differ by orders of magnitude, so distance-based models need scaling. The other 25 columns are survey codes with 2 to 264 distinct answers.

## B7. The two targets

**Salary.** We remove the 287 workers with salary 0 (impossible, no logarithm), leaving 79,513. The raw distribution is right-skewed (skew 4.7) with two isolated bars near \$0.83M and \$0.98M (the survey's top-coded values); on a log scale it is far more symmetric (skew -1.9), so we model `log_salary`.

![Annual salary, raw and on a log scale](figures/salary_distribution.png)

**Job satisfaction** is concentrated at the top: 43.9% very satisfied, 46.2% somewhat, 7.9%/2.0% dissatisfied. The two dissatisfied classes are too small to model separately, so the classification target is *very satisfied vs. not* (44%/56%, no resampling needed).

![Job satisfaction](figures/job_satisfaction.png)

## B8. Career comparison

The research question, so we compare careers on both targets (weighted = estimate for all US graduates):

| Career | Workers | Median salary | Very satisfied | Weighted | Under 52 weeks |
|---|---|---|---|---|---|
| Computing | 9,398 | \$125,000 | 43.3% | 43.6% | 1.1% |
| Business | 12,353 | \$115,600 | 48.8% | 50.5% | 3.1% |
| Teaching | 7,749 | \$67,525 | 40.3% | 36.4% | 61.0% |
| Medicine | 9,254 | \$80,000 | 44.8% | 44.0% | 10.9% |
| Science | 17,863 | \$107,000 | 45.1% | 45.9% | 2.8% |
| Other | 22,896 | \$75,000 | 41.5% | 42.4% | 7.4% |

![Salary and satisfaction by career](figures/career_comparison.png)

Pay and satisfaction rank careers differently: computing pays most, business is most satisfying (50.5% weighted), teaching trails on both. 61% of teachers report salary for a contract year under 52 weeks (vs. 1% in computing), so `weeks_per_year` must be controlled for.

## B9. Correlations

Spearman (rank) correlation, since salary is skewed and `employer_size`/`degree_job_match` are ordered codes.

![Spearman correlation heatmap](figures/correlation_heatmap.png)

Salary correlates most with `hours_per_week` (0.37), `employer_size` (0.28), `weeks_per_year` (0.26), and negatively with `degree_job_match` (-0.19). Satisfaction correlates only weakly with any single column (|ρ| ≤ 0.13, strongest salary itself), so it depends on combinations of factors. `age` and `degree_year` are redundant (-0.84).

## B10. Salary against age and hours

![Salary against age and weekly hours, by career](figures/scatter_age_hours.png)

Median salary rises from \$60,000 (18–25) to \$110,000 (45–50), then falls to \$72,000 above 65; with hours it rises from \$24,000 (<20h) to \$124,000 (50–60h). Both curves, so tree-based models are worth trying.

## B11. Satisfaction by category

![Share of very satisfied workers by category](figures/satisfaction_by_category.png)

Degree-job match matters most (48.0% very satisfied if closely related vs. 35.0% if not); self-employed (58.4%) and federal workers (52.4%) are most satisfied, school/college staff least (40–42%); remote-work choice matters (55.4% chose not to vs. 32.3% not allowed). Associations, not causes.

## B12. Outliers

![Boxplots of the numeric columns](figures/outlier_boxplots.png)

By the IQR rule, 2,699 salaries (3.4%) exceed \$257,350 (mostly real high earners, 421 are the survey's top-coded means); hours fall outside 32.5–52.5 for 20.2% (ordinary part-time/long hours). 212 workers report salary under \$1,000 — handled in preparation (section C).
