# A. Introduction

## A1. The business case

A new graduate choosing between programming, business and teaching faces two questions: which path pays most, and which people find most satisfying. The two need not agree, and what lifts pay (hours, employer size, sector) may not lift satisfaction. This report answers both from the working lives of about 80,000 US graduates.

## A2. The data

The **National Survey of College Graduates (NSCG) 2023** follows US residents with at least a bachelor's degree, run by the Census Bureau for NCSES, part of the National Science Foundation (NCSES, 2025). Each of the 94,606 respondents answered up to 548 questions about education, employer, job and background for one reference week (1 February 2023), and carries a **survey weight** (the number of graduates they represent; weights sum to 71.7 million). Two answers drive this project: *annual salary* (basic salary before deductions, excluding bonuses) and *job satisfaction* (four levels), both asked only of the **79,800 people working** that week. The public file is anonymised (e.g. only broad regions).

## A3. What we investigate

1. **What drives salary?** A supervised **regression** task on annual salary.
2. **What drives job satisfaction?** A supervised **binary classification** task: is the person *very satisfied* (43.9% of workers say yes, a mild imbalance)?
3. **Do the drivers differ between careers?** We compare six careers built from the survey's occupation codes, with computing, business and teaching as the central contrast.

Most features are categorical (occupation, degree field, employer sector) plus a few numbers (age, hours), suiting both linear and tree-based models. We compare at least three algorithms per task, tune with cross-validation, and judge on a held-out test set. Earlier NSCG machine-learning work predicts only the salary of recent graduates (Agarwal et al., 2026); we add satisfaction and compare drivers across careers.

## A4. Source and licence

- Source page: <https://ncses.nsf.gov/explore-data/microdata/national-survey-college-graduates>
- Download: <https://ncses.nsf.gov/822/assets/0/files/college_grads_2023.zip> (64 MB: the CSV file `epcg23.csv`, a data dictionary and a codebook)
- Licence: public-use US federal government data, free to use with citation.
