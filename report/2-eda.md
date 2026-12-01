# B. Exploratory Data Analysis

## B1. Shape of the data

The file `epcg23.csv` has **94,606 rows and 548 columns**. Each row is one survey respondent and each column is one survey question or derived value. This is far more columns than we need, so we must select the relevant ones.

## B2. Column descriptions

The column names are survey codes (the occupation, for example, is `N3OCPR`), so we need documentation to use them. `scripts/fetch_metadata.py` reads the NCSES Excel data dictionary and saves a readable description, the exact question and the group asked for every column to `data/metadata.csv`.

## B3. Column selection: domain filter

The survey asks different questions of different groups: some of everyone, some only of workers, some only of non-workers, some only of people with two or more degrees. Each column holds the answers to one question. Our targets exist only for working people, so we keep the questions asked of everyone (181), of workers (73) and of everyone who has ever worked (13), which includes all workers. This reduces the columns from 548 to **267 candidates**.

## B4. Column selection: targets and leaks

We remove the two targets (annual salary and job satisfaction), the nine items asking how satisfied the person is with one aspect of the job such as pay or benefits (`SAT*`; they are parts of overall satisfaction), the nine items asking how important each aspect is (`FAC*`) and the reported occupation code (`N3OCPRX`; a duplicate that the dictionary says not to use), leaving **246 candidate features**.

## B5. Column selection: relevance by topic

The 246 candidates fall into 14 topics, from which we keep **30** that describe the job, the employer and the person's education and background. We drop three kinds of column:

- **Repeats of one fact:** coarser occupation codes, the first-bachelor's and most-recent-degree blocks (50 columns, mostly equal to the highest degree), and eight of the ten work-activity "10% indicators" (only the main activity and its summary are kept).
- **History, not the current job:** how degrees were paid for, high school and community college.
- **Indicators that split one question:** 24 single-group race columns (we keep the combined race / ethnicity) and the disability items.

Labour force status (`LFSTAT`) and working for pay (`WRKG`) are also dropped: both are constant for working people. Sex, race and citizenship are kept as legitimate predictors of pay, and are discussed again under ethics.

## B6. Loading the selected data

We keep 32 columns (2 targets, 30 features), listed in `data/column_names.csv`. `scripts/rename_columns.py` selects them and gives each a short snake_case name once (the occupation `N3OCPR` becomes `occupation`, the weeks covered by the salary `WKSWK` becomes `weeks_per_year`), saving `data/nscg.csv`. The notebook, the pipeline and the app use only these names. Columns are read as text, because survey codes such as `09` or `L` must not be altered, giving **94,606 rows × 32 columns**.

## B7. Missing values

The survey stores "no answer" as a code (`L` for a question that did not apply, `9999998` in `salary`, `98` in `hours_per_week` and `weeks_per_year`), which would pass for real values, so we replace these with missing values. Nineteen columns, including both targets, are missing for the same **14,806 respondents (15.7%)**: exactly the unemployed and those outside the labour force, to whom no job question applied. The modelling population is therefore the **79,800 employed graduates**, and among them only `industry` (499 refused or uncodeable) and `federal_funding` (99) have gaps.

## B8. From occupations to careers

The 129 detailed occupations (`occupation`) are too many to compare, and the 39 official groups the survey provides are still many. We roll them up into six careers. The official codes and labels are extracted from the codebook by `scripts/extract_occupations.py` into `data/occupations.csv`, and our assignment of each code to a career is a separate table, `data/career_rules.csv`; the code checks that every code exists and is assigned once:

- **Computing:** computer and information scientists, plus computer programmers, whom the survey files under technicians.
- **Business:** non-S&E managers and management-related occupations.
- **Teaching:** pre-college and postsecondary teachers.
- **Medicine:** health-related occupations.
- **Science:** mathematical, life, physical and social scientists, and engineers.
- **Other:** everything else, such as sales, social services, arts, technicians and S&E managers.

The careers are compared in B11.

## B9. Summary statistics

From here on we describe the 79,800 employed graduates. The 7 numeric columns differ widely in centre and spread:

| Column | Mean | Median | Std | Skew | Min | Max |
|---|---|---|---|---|---|---|
| `salary` (\$) | 109,414 | 94,500 | 88,989 | 4.7 | 0 | 976,934 |
| `hours_per_week` | 40.9 | 40 | 11.0 | -0.3 | 1 | 96 |
| `weeks_per_year` | 50.4 | 52 | 5.7 | -4.6 | 1 | 52 |
| `age` | 41.9 | 39 | 13.0 | 0.5 | 19 | 75 |
| `weight` | 702.5 | 188.4 | 1,724.2 | 10.0 | 1 | 72,566 |

Salary is strongly right-skewed (mean \$15,000 above the median, a few earners near \$1M), which suggests a log transform. Hours cluster around the full-time week (67% work 35 to 45 hours) and 89% are paid for a full 52 weeks. The survey weights vary by a factor of 385 between the median and the maximum, so some respondents stand for far more graduates than others. The scales also differ by orders of magnitude, so scaling will be needed for distance-based models.

The other 25 columns are survey codes with 2 to 264 distinct answers; `industry` (264) and `occupation` (129) have many levels and need careful encoding.

## B10. The two targets

**Salary.** We first remove the 287 workers with a salary of 0, which is impossible for a year of paid work and has no logarithm, leaving 79,513. The distribution is right-skewed (skew 4.7) with a long tail of high earners and two isolated bars near \$0.83M and \$0.98M, the top-coded values of the survey. On a log scale the shape is much closer to symmetric (skew -1.9), with a short tail of very low salaries, so we will model the logarithm of salary.

![Annual salary, raw and on a log scale](figures/salary_distribution.png)

**Job satisfaction** is concentrated in the top two levels: 43.9% very satisfied and 46.2% somewhat satisfied, against 7.9% somewhat and 2.0% very dissatisfied. The two dissatisfied classes are too small to model separately, so the classification target is *very satisfied versus not*, a 44% / 56% split that needs no resampling.

![Job satisfaction](figures/job_satisfaction.png)

## B11. Career comparison

This is the research question, so we compare the careers on both targets. The *weighted* share of very satisfied workers counts each respondent as many times as the graduates he or she represents, so it estimates the share among all US graduates.

| Career | Workers | Median annual salary | Very satisfied | Very satisfied (weighted) | Paid for under 52 weeks |
|---|---|---|---|---|---|
| Computing | 9,398 | \$125,000 | 43.3% | 43.6% | 1.1% |
| Business | 12,353 | \$115,600 | 48.8% | 50.5% | 3.1% |
| Teaching | 7,749 | \$67,525 | 40.3% | 36.4% | 61.0% |
| Medicine | 9,254 | \$80,000 | 44.8% | 44.0% | 10.9% |
| Science | 17,863 | \$107,000 | 45.1% | 45.9% | 2.8% |
| Other | 22,896 | \$75,000 | 41.5% | 42.4% | 7.4% |

![Salary and satisfaction by career](figures/career_comparison.png)

Pay and satisfaction do not rank the careers the same way: computing pays most, but business is the most satisfying (50.5% weighted) and teaching trails on both (36.4%). Weighting widens the gap between business and teaching, so the weights matter for population estimates. The last column is a caution: 61% of teachers report salary for a contract year of fewer than 52 weeks, against 1% in computing, so teacher pay is not strictly comparable and `weeks_per_year` must be controlled for in the models.

## B12. Correlations

We use the Spearman (rank) correlation because salary is skewed and `employer_size` and `degree_job_match` are ordered codes, which we treat as numbers.

![Spearman correlation heatmap](figures/correlation_heatmap.png)

Salary correlates most with `hours_per_week` (0.37), `employer_size` (0.28) and `weeks_per_year` (0.26), and negatively with `degree_job_match` (-0.19), meaning that a job unrelated to the degree pays less. Satisfaction correlates only weakly with any single column (all |ρ| ≤ 0.13), the largest being salary itself (0.13), age (0.11) and `degree_job_match` (-0.11), so it must depend on combinations of factors. `age` and `degree_year` are strongly related (-0.84) and carry almost the same information.

## B13. Salary against age and hours

![Salary against age and weekly hours, by career](figures/scatter_age_hours.png)

The scatter plot is crowded, so we read the trend from medians. Median salary rises from \$60,000 at 18 to 25 to about \$110,000 at 45 to 50, then falls to \$72,000 above 65. With hours it rises from \$24,000 (up to 20 hours) to \$124,000 (50 to 60 hours) and drops to \$99,798 above 60. Both relationships are curved, so a straight line will fit them poorly and tree-based models are worth trying.

## B14. Satisfaction by category

Correlation does not apply to categories, so for four of them we compare the share of very satisfied workers with the overall 43.9%.

![Share of very satisfied workers by category](figures/satisfaction_by_category.png)

The job's fit with the degree matters most: 48.0% of those in a closely related job are very satisfied, against 35.0% in an unrelated one. Self-employed (58.4%) and federal workers (52.4%) are the most satisfied and staff of schools and colleges the least (40.3% to 41.7%). People allowed to work remotely are the most satisfied (55.4% if they chose not to, 46.4% if they did), those not allowed the least (32.3%). Professional degrees stand out (51.9%) while bachelor's, master's and doctorate lie within 42.3% to 45.4%. These are associations, not causes.

## B15. Outliers

![Boxplots of the numeric columns](figures/outlier_boxplots.png)

By the IQR rule, 2,699 salaries (3.4%) lie above \$257,350, and hours per week are outside 32.5 to 52.5 for 20.2% of workers, which is ordinary part-time and long-hours work. Most salary outliers are real high earners, but 421 workers sit on two repeated values (\$976,934 and \$827,838), the survey's top-coded means. At the other end, 212 workers report a salary below \$1,000 and 168 report more than 80 hours a week, which is doubtful. We decide how to treat these in the data preparation (section C).

