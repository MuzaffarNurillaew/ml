# A. Introduction

## A1. Three offers, one choice

Imagine you are 22 and have just graduated. Three offers arrive. A software company will pay you to build products. A bank wants you on its management track. A school wants you in front of a class. One decision, three futures.

Salary is easy to compare across the three. How you will *feel* about the job in five years is not, and the two need not move together: the best-paid job may not be the one people call very satisfying, and what lifts pay (hours, employer size, sector) may not be what lifts satisfaction. This report asks what the working lives of about 80,000 US graduates can tell someone standing at that crossroads.

## A2. The data: a survey of US graduates

The **National Survey of College Graduates (NSCG) 2023** follows people living in the US who hold at least a bachelor's degree. The US Census Bureau runs it for the National Science Foundation, whose National Center for Science and Engineering Statistics (NCSES) publishes the data (NCSES, 2025).

**How it was gathered.** The sample comes from four cohorts, each labelled with the American Community Survey year it was drawn from (2015, 2017, 2019 and 2021). Everyone is asked to describe their life during one reference week, **1 February 2023**, so answers are comparable. There are three questionnaire versions, for new respondents, returning respondents and returning non-respondents. Of the 94,606 people in the file, 91% answered on the web, 7% by mail and 2% by phone. The law requires the Census Bureau to keep answers confidential, so the public file is anonymised (for example, locations are only broad regions).

**What it contains.** Each respondent answered up to 548 questions about education, employer, job, family and background. Two answers drive this project. *Annual salary* is the "basic annual salary on your principal job, before deductions", excluding bonuses and overtime; the principal job is the one with the most hours. *Job satisfaction* is the "overall satisfaction with this job" on four levels, from very satisfied to very dissatisfied. Both were asked only of the **79,800 people who were working** that week.

**Weights.** Some people were more likely to be sampled than others, so each respondent carries a **survey weight**: the number of US graduates they represent. The weights add up to 71.7 million graduates.

## A3. What we investigate

1. **What drives salary?** A supervised **regression** task on annual salary.
2. **What drives job satisfaction?** A supervised **binary classification** task: is the person *very satisfied* with their job (43.9% of workers say yes, so the classes are only mildly imbalanced)?
3. **Do the drivers differ between careers?** We compare six careers (computing, business, teaching, science, medicine and other) built from the survey's official occupation codes, with computing, business and teaching as the central contrast.

Most features are categorical survey answers (occupation, degree field, employer sector) plus a few numbers (age, hours per week), which suits both a linear baseline and tree-based ensembles. We compare at least three algorithms per task, tune them with cross-validation and judge them on a held-out test set. The answers can help students, career advisers and universities set expectations for each path beyond the average salary. Earlier machine-learning work on the NSCG predicts the salary of recent graduates only (Agarwal et al., 2026); we add satisfaction as a second target and compare the drivers of both across careers.

## A4. Source and licence

- Source page: <https://ncses.nsf.gov/explore-data/microdata/national-survey-college-graduates>
- Download: <https://ncses.nsf.gov/822/assets/0/files/college_grads_2023.zip> (64 MB: the CSV file `epcg23.csv`, a data dictionary and a codebook)
- Licence: public-use US federal government data, free to use with citation.
