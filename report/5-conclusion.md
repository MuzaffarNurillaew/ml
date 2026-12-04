# E. Conclusion

## E1. Findings

Pay and satisfaction rank the three careers differently. Among all US graduates (weighted), computing pays most (median \$120,000), business has the most very satisfied workers (50.4%), and teaching is last on both (\$56,000, 36.4%). Salary is predictable: the final boosting model explains 61% of the variation in log salary on test (R² 0.613, typical error \$33,349). Satisfaction is not: the best model (random forest) reaches only ROC-AUC 0.656.

## E2. Interpretation

Hours worked drive pay everywhere, most in teaching (61% paid for a contract year under 52 weeks); beyond hours, computing pay depends on the employer and teaching pay on benefits and degree level. Satisfaction depends on degree-job match in computing, and on salary itself in business and teaching. So the highest-paid path is not the most satisfying one, and in computing matching the degree matters more than pay. The weak satisfaction signal is itself a finding — most of what drives it (manager, colleagues, meaning of the work) is not in the survey, and flexible models gain only 0.008 AUC over logistic regression.

## E3. Limitations

One cross-sectional, self-reported survey: every result is an association, not a cause. Salaries above \$500,000 are top-coded, and teacher pay covers contract years of different lengths. Survey weights cut the effective sample to 9,006 of 63,440 training workers, and the public file has no design variables, so weighted estimates carry no valid standard errors. KNN and SVM used a 10,000-row subsample.

## E4. Future work

Repeating the analysis on earlier NSCG waves would test whether drivers are stable over time; the four-level satisfaction answer could be modelled as ordinal. SHAP or partial-dependence plots would show the *direction* of each driver, which permutation importance does not.

## E5. Ethics

Sex, race and citizenship are legitimate predictors in survey data but would be discriminatory as hiring or pay-decision inputs — the pay gaps they encode reflect inequality, not merit. Predictions describe group averages, not personal career advice. The data is anonymised (locations only as broad regions) and the app shows only aggregates and predictions, so no respondent is identifiable.

## E6. Links

- Streamlit app and repository: links added after deployment
