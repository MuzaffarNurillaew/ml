# Exploratory Data Analysis

**Understanding the columns.** Column names are cryptic survey codes (`N3OCPR`, `JOBSATIS`) and answers are codes too (`1` to `4`, `L`). We decoded them with the survey's Excel data dictionary (`data/metadata.csv`) and codebook (`data/codebook.csv`), then renamed each kept column once, such as `N3OCPR` → `occupation`.

**Choosing columns** (steps 1.2 to 1.5). Three filters, in order:

1. *Who was asked.* Both targets exist only for people in work, so we kept the 267 questions the dictionary marks as asked of everyone or of workers, dropping those asked only of, say, students.
2. *Leaks.* We removed the two targets, one occupation code the dictionary says not to use, and 18 questions rating single parts of the job (satisfaction with salary, benefits and so on): they are pieces of the target and would let a model cheat. That left 246.
3. *Relevance.* Grouped by topic, we kept the 30 columns describing the job, the employer, the highest degree and the person's background. We dropped copies of the same fact (coarser occupation codes), history from before the current job (how degrees were paid for), and 24 single-group race flags, keeping the combined race column instead.

Of these, 7 are numeric and 25 categorical, all read as text so codes like `09` keep their leading zero.

**Missing values** (step 1.7). Skip codes (`L`, `9999998`) mark questions that did not apply. Nineteen columns, both targets included, are empty for the same 14,806 unemployed people (15.7%), so we study the **79,800 employed graduates**.

**Summary statistics** (step 1.9) show the centre and spread of each number:

| Column | Mean | Median | Std | Variance | Skew |
|---|---|---|---|---|---|
| `salary` (\$) | 109,414 | 94,500 | 88,990 | 7.9 × 10⁹ | 4.7 |
| `hours_per_week` | 40.9 | 40 | 11.0 | 120.0 | -0.3 |
| `weeks_per_year` | 50.4 | 52 | 5.7 | 32.8 | -4.6 |
| `age` | 41.9 | 39 | 13.0 | 169.0 | 0.5 |

A few very high earners pull salary's mean \$15,000 above its median, and the scales differ widely, so distance-based models need scaling.

![Annual salary, raw and on a log scale](figures/salary_distribution.png)

**Target distributions** (step 1.10). The salary histogram has a long right tail and two odd spikes near \$0.83M and \$0.98M: the survey replaces salaries above \$500,000 with their group mean (top-coding). The log scale is far more balanced, so we model log salary. For satisfaction, 43.9% are very satisfied and 46.2% somewhat; the dissatisfied groups are too small to model alone, so the target is *very satisfied or not* (44/56, needing no resampling).

**Careers** (steps 1.8 and 1.11). We grouped the 129 occupation codes into six careers along the codebook's own occupation groups:

![Median salary and share very satisfied by career](figures/career_comparison.png)

| Career | Workers | Median salary | Very satisfied |
|---|---|---|---|
| Computing | 9,398 | \$125,000 | 43.3% |
| Business | 12,353 | \$115,600 | 48.8% |
| Teaching | 7,749 | \$67,525 | 40.3% |

Computing pays most, business satisfies most, teaching trails on both. One surprise: 61% of teachers report pay for a contract year shorter than 52 weeks (1% in computing), so weeks worked must be part of the model.

![Spearman correlation heatmap](figures/correlation_heatmap.png)

**Correlations** (step 1.12). Spearman (rank) correlation suits skewed salary and ordered codes. Salary moves most with weekly hours (0.37), employer size (0.28) and weeks per year (0.26). Satisfaction barely correlates with any single column (|ρ| ≤ 0.13), an early sign it will be hard to predict.

![Salary against age and weekly hours](figures/scatter_age_hours.png)

**Scatter plots** (step 1.13) show pay rising with age until about 50, then falling, and climbing with hours: curves that suggest tree-based models.

![Boxplots of the numeric columns](figures/outlier_boxplots.png)

**Boxplots** (step 1.15, IQR rule) flag 3.4% of salaries as outliers, but most are real high earners, so we checked them before deleting anything.
