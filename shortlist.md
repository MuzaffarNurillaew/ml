# Dataset Shortlist — MLDA CW1

These are the first-round candidates. All are non-Kaggle and none matches a dataset already posted in the module forum. File names and URLs are still unverified, so check them before posting.

## Candidates

| # | Area | Dataset (source) | ML task | Size | Fit for a 5-day sprint |
|---|---|---|---|---|---|
| **1** | **Testosterone / men's health** | **NHANES Total Testosterone lab files** `TST_H` (2013–14) + `TST_I` (2015–16), joined on `SEQN` with demographics, body measures, HbA1c, sleep, smoking, physical activity and depression (PHQ-9) files. CDC/NCHS, public domain. | Classify **low testosterone (<300 ng/dL)** in men from lifestyle and body data. Optional extra: predict T level (regression). | ~4–5k adult men | ⭐ Best. Small, clean, and fast to train. The multi-file join and the class imbalance each earn marks, and leakage (SHBG/estradiol sit in the same lab file) gives you a good critical discussion. |
| 2 | Programming jobs | **Stack Overflow Developer Survey**, latest year (survey.stackoverflow.co, ODbL licence) | Predict developer **salary band** or **remote vs office**, from experience, languages, role and country. | ~50k rows | Strong interest fit, but salary prediction on this survey is all over the internet, so the originality risk is higher. Only use the newest year and an unusual target. |
| 3 | Programming jobs | **US DOL H-1B / LCA disclosure data**, latest fiscal year (dol.gov, foreign labor performance data), filtered to software developer SOC codes | Predict **offered wage** (regression) or certification outcome | Hundreds of thousands of rows; sample it | Fresh data and a distinctive topic. More cleaning is needed (job titles, wage units). |
| 4 | Education (data.gov) | **College Scorecard**, latest release (collegescorecard.ed.gov, public domain, listed on data.gov) | Predict **graduation rate** or **median earnings 10 years after entry** per institution | ~6k institutions, many columns | Good data.gov pick. Lots of missing values and feature selection give you plenty of prep work. Kaggle only has an old 2015 copy. |
| 5 | Eye health | **NHANES Vision Examination** `VIX_D`/`VIX_E` (2005–08), joined with demographics and diabetes files | Classify **visual impairment / myopia** from age, diabetes, BMI, etc. | ~10k people | Fits your interest, but the data is old (vision exams stopped after 2008), which is a weakness for the "real-world relevance" marks. |
| 6 | Marriage | **CDC National Survey of Family Growth (NSFG) 2022–23** | Predict whether a **first marriage ended in divorce/separation** from background factors | ~10k respondents | Interesting topic, but the raw files are fixed-width `.dat` with SAS setup scripts, so parsing costs time. Ethics would be a strong section. |

**Avoid:** UCI "Divorce Predictors" (170 rows and solved everywhere online) and UCI "Student Performance" / "Student Dropout" (very common, high plagiarism-similarity risk).

## Current recommendation: #1, NHANES low testosterone

- **Interest:** it's squarely in men's health.
- **Marks:**
  - The join of 5–7 files on `SEQN` covers the multi-source "data load" marks.
  - Low T is about 20–25% of men, which justifies a Week 9 imbalanced-data treatment (class weights/SMOTE, recall and PR-AUC).
  - Leakage and confounders (age, obesity) give you real critical analysis for LO4/LO5.
- **Speed:** you load the `.xpt` files directly with `pd.read_sas`, there are only a few thousand rows, and every model trains in seconds. That makes the Streamlit app easy too.
- **One risk:** another student (00018590) already uses NHANES, but it's a different cycle (2021–23), different files and a different target (diabetes). Say so explicitly in the post.

### Draft forum post (fill in the ID)

> **Student ID:** <ID>
> **Topic:** Predicting low testosterone (total T < 300 ng/dL) in US adult men from body measurements, metabolic markers and lifestyle factors (sleep, physical activity, smoking, depression), with analysis of label leakage from related hormone measures.
> **Dataset:** National Health and Nutrition Examination Survey (NHANES) 2013–2014 and 2015–2016 cycles. Total Testosterone lab files (TST_H, TST_I) joined on participant ID (SEQN) with the Demographics, Body Measures, Glycohemoglobin, Sleep, Physical Activity, Smoking and Depression Screener files. Filtered to men aged 20+ with testosterone results.
> **Source:** CDC / National Center for Health Statistics, https://wwwn.cdc.gov/nchs/nhanes/ (public domain US government data).
> *(Another student uses the NHANES 2021–2023 cycle for diabetes. Mine uses different cycles, different lab files and a different target.)*

## Datasets already taken in the forum (don't pick these)

GFW AIS fishing effort · VIIRS night lights · UCI Online Shoppers · Blended cement concrete (Zenodo) · CMS Nursing Home Compare · ACS PUMS Texas wages · NEISS injuries 65+ · FDIC bank financials · SF spending & revenue · HMDA (NY 2025; national 2023–24) · NYC property sales 2025 · BTS flight delays 2025 · Inside Airbnb London · STATS19 road safety 2024 · NHANES 2021–23 diabetes · Tanzania maternal health (Zenodo) · UCI PhiUSIIL phishing · MSHA mine accidents · European bike-sharing (Zenodo) · UCI Bank Marketing

## Round 2: topics based on personal interests

Profile: 21 y.o. backend programmer, single, youngest of 4 siblings, Muslim, brother runs a chicken farm, and undecided between programming, business and teaching.
**Datasets not searched yet.** The likely sources below are from memory and still need checking.

| # | Topic | ML framing | Likely source | Personal hook | Risk |
|---|---|---|---|---|---|
| A ⭐ | **What makes a marriage happy?** Religiosity, age at marriage, income, number of siblings, work | Classify "very happy" marriage | General Social Survey (NORC, free) | Single, Muslim (religiosity), youngest of 4 (`SIBS` variable) | Low effort. Some GSS extracts exist on Kaggle, so build our own extract |
| B ⭐ | **Will a small business survive?** Predict default on a small-business loan | Classify charged-off vs paid | SBA 7(a)/504 FOIA loan data (data.gov) | Business path; can include agriculture/poultry firms | Kaggle has the old 1987–2014 copy, so use the latest FOIA release |
| C | **Programming vs business vs teaching: which path pays and satisfies?** | Classify job satisfaction / regress salary by degree field and occupation | NSF National Survey of College Graduates PUF | Your exact career question | Bigger codebook, more prep time |
| D | **Bird flu risk for poultry farms** | Classify which flocks/counties get outbreaks, or regress birds affected | USDA APHIS HPAI detections (+ farm census/weather) | Brother's chicken farm | Joins and features need building, so it's slower |
| E | **Does birth order shape your future?** | Regress earnings/education from birth order, sibling count, family background | NLSY97 (NLS Investigator) | Youngest of 4 | Extract tool is fiddly; causal claims are tricky |
| F | **Why do teachers quit?** | Classify leaving the profession | NCES teacher surveys | Teaching path | Most microdata is restricted, so feasibility is doubtful |
| G | **Egg/broiler price forecasting** | Regression on a time series | USDA NASS/AMS | Chicken farm | Time series fits the module topics poorly |

Comparison with #1 (testosterone): NHANES is still the fastest and cleanest. A and B are about as fast and more personal.

## Round 3: verified research (29 Nov 2026)

Download links were checked with HTTP requests. GSS, NHANES and SBA numbers were spot-checked locally; the NSCG numbers come from a sample of about 470 rows.

| | **Testosterone (NHANES)** | **A: Marriage (GSS)** | **B: Small business (SBA)** | **C: Careers (NSCG)** |
|---|---|---|---|---|
| Dataset | NHANES 2013–16 TST_H/I + DEMO/BMX/GHB/SLQ/PAQ/SMQ/DPQ | GSS 1972–2024 cumulative, R3a (Jul 2026) | SBA 7(a) FOIA FY2010–19, as of 30 Sep 2026 | NSCG 2023 public-use file |
| URL | `wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2015/DataFiles/TST_I.xpt` (and similar) | `gss.norc.org/content/dam/gss/get-the-data/documents/stata/GSS_stata.zip` (48 MB → 598 MB .dta) | `data.sba.gov/sites/default/files/uploaded_resources/FOIA_7a_FY2010_FY2019_asof_260930.csv` (255 MB) | `ncses.nsf.gov/822/assets/0/files/college_grads_2023.zip` (64 MB, contains `epcg23.csv`) |
| Licence | Public domain | Free, cite NORC | Public domain | Public domain |
| Usable rows | 5,000 men (2,400 if morning sample only) | 35,350 married (9,926 since 2010) | ~550k loans | 79,800 workers (verified) |
| Target / balance | T < 300 ng/dL: 27% | HAPMAR "very happy" 63/37 | Charged off within 5 years: **3.9%** (verified on 479k resolved/active loans; 7.2% charged off ever) | JOBSATIS "very satisfied" **43.9%** (verified); SALARY valid for 79,513, median $95k |
| Main leakage risk | SHBG, estradiol | Low | Charge-off/paid-in-full columns; TermInMonths | The 9 SAT* sub-satisfaction items |
| Join (data-load marks) | ✅ 7+ files on SEQN | ❌ single file | Optional: USDA rural/urban codes by county | ❌ single file |
| Imbalanced-data angle (Week 9) | Mild | Mild | ✅ Strong | Mild |
| Originality risk | **High** (near-identical 2025 BMC paper + GitHub repo) | Low (0 GitHub matches) | **High**: GitHub repos already use the same FOIA file + same 5-year charge-off target + LogReg/RF/GBM (e.g. Parthuaddala/sba-banking-loan-risk-analytics, ArsPoghosyan/sba-loan-default), plus 2 papers. Only poultry focus is new (and only ~50 poultry failures) | Low (judgement; not searched) |
| Personal hook | Men's health | Marriage, religiosity, siblings (only 116 married Muslims) | Business + poultry subset (**3,901 loans, NAICS 1123xx; only 1.3% charged off within 5y**) | Your exact career question, with all 3 paths in one file |
| Prep time | 2–3 h | 1–2 h | 2–3 h (slow download) | 2–3 h (code → label mapping) |
| Data recency | 2013–16 (TST stopped after 2016) | Up to 2024 | Approvals 2010–19, status as of Sep 2026 | 2023 |
| File format | SAS `.xpt` (`pd.read_sas`) | Stata `.dta` (`pd.read_stata`, needs `columns=`) | CSV | CSV + xlsx dictionary |
| Memory / compute | Tiny, trains in seconds | 598 MB file but ~35k × 20 cols once loaded | ~550k rows: subsample to ~100k for GridSearch/SVM/KNN | ~80k × 548 cols: select ~20 |
| Usable features (est.) | ~15–20 (body, labs, sleep, activity, smoking, mood) | ~15 (religion, attendance, siblings, kids, income, education, age, hours, politics, health) | ~15 (amount, guarantee %, rate, term, NAICS, state, business age/type, jobs, collateral, franchise, lender) | ~20 (occupation, degree field/type, sector, employer type, age, hours, region, salary) |
| Missing-value work (2 marks) | ✅ Natural (questionnaire gaps, 7/9 codes) | ✅ Natural (agewed 52% missing, hrs1 39%) | Some (BusinessAge, interest rate) | ✅ Natural (L skip codes, 9999998) |
| Error-data correction (2 marks) | Coded refusals, tiny-float artefacts | IAP/DK codes | `P I F` spacing, $0 loans, bad NAICS | Skip codes, salary outliers |
| Feature engineering ideas | Waist-to-height ratio, MET-minutes, sleep bands, exam session | Years married, age gap, religiosity index, income per person | Guarantee %, NAICS sector, recession-year flag, lender size, rural flag (join) | Career group (prog / business / teaching), years since degree, degree–job match |
| Expected signal (my estimate, not tested) | Moderate–good: AUC ~0.75–0.80 (BMI/waist are strong) | **Weak**: AUC ~0.60–0.65 (happiness is noisy) | Good: AUC ~0.75–0.85 | Weak–moderate for satisfaction (AUC ~0.62); salary R² ~0.4 |
| Regression variant | ✅ Testosterone level | ❌ (ordinal only) | ✅ Charge-off amount (careful: leakage) | ✅ Salary |
| Unsupervised bonus (Week 7) | Cluster metabolic profiles | Cluster family/religious profiles | Cluster industries by risk | Cluster career profiles |
| Streamlit "Predict" demo | "Your low-T risk" from body/lifestyle | "Marriage happiness predictor" | "Loan default risk" for a new poultry farm | "Programmer vs teacher vs business: your satisfaction and salary" |
| Ethics angle (report) | Medical advice disclaimer, self-diagnosis risk | Religion/sensitive data, stereotyping | Lending fairness, regional bias | Career-advice bias, survey weights/representativeness |
| Survey weights issue | Yes (WTMEC2YR) | Yes (WTSSALL) | No (administrative data) | Yes (WTSURVY) |
| Viva explainability | Medium (need clinical background) | Easy | Easy (business logic) | Easy (personal story) |
| Biggest risk | Originality → 0 marks | Weak signal, models all look similar | Download speed; unknown online overlap | Code-mapping time; weak satisfaction signal |
| Score | 6 (originality) | 8 (weak signal) | 6 (originality) | **9** |

**Rejected:** Stack Overflow survey (2026 zip 404, programming only, heavily analysed online), Arab Barometer and WVS (no marital-happiness question, download needs a form), NSFG (404), UK Companies House (service down, thin features), Kiva and Census BDS (403).

Local copies (in /tmp, so not permanent): `/tmp/nh/`, `/tmp/gss/GSS_stata/gss7224_r3a.dta`, `/tmp/sba/` (downloading), `/tmp/nscg/n23.zip` (downloading).

## ✅ Decision (29 Nov 2026): C, NSCG 2023 careers

Verified per-career numbers (working respondents only):

| Career (N3OCPR codes) | n | Very satisfied | Median salary |
|---|---|---|---|
| Programming (1105x0/1106x0, 640530) | 7,824 | 43.6% | $130k |
| Business (71xxxx, 72xxxx, 621420) | 13,162 | 48.5% | $120k |
| Teaching (7325x0, 632530/40) | 4,313 | 37.7% | $61k |
| Other | 54,501 | 43.4% | $88k |

Originality check: **low–medium risk**. Nearest is one unfinished GitHub repo on the same file, which uses a composite "success" target with no models. Two academic works can be cited (KBS 2026 salary ML on 2003–19 recent graduates; Payseno 2018 satisfaction logit). Distinguishing twists: survey weights, per-career driver comparison, and the salary residual → satisfaction. Search coverage was partial (web search, DuckDuckGo and Kaggle notebooks were unavailable).
