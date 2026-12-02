# E. Conclusion

## E1. Findings

Pay and satisfaction rank the three careers differently. Among all US graduates (survey-weighted), computing pays the most (median \$120,000), business has the most very satisfied workers (50.4%), and teaching is last on both (\$56,000 and 36.4%). Salary is predictable: the final boosting model explains 61% of the variation in log salary on the test set (R² 0.613, typical error \$33,349). Satisfaction is not: the best model, a random forest, reaches a ROC-AUC of only 0.656.

## E2. Interpretation

Hours worked drive pay in every career, most of all in teaching, where 61% are paid for a contract year under 52 weeks; after hours, computing pay depends on the employer (region, sector, size) and teaching pay on benefits and degree level. Satisfaction has different drivers: whether the job matches the degree matters most in computing, and salary itself in business and teaching. For the graduate choosing between the three paths, the highest-paid option is not the one people are most satisfied with, and in computing doing work related to one's degree matters more than the salary. The weak satisfaction signal is itself a finding: most of what makes people very satisfied is not in the survey (manager, colleagues, meaning of the work), and the flexible models gain only 0.008 AUC over logistic regression.

## E3. Limitations

The data is one cross-sectional survey, so every result is an association, not a cause: we cannot say that changing jobs would change a person's pay or satisfaction. The answers are self-reported, salaries above \$500,000 are top-coded, and teacher pay covers contract years of different lengths. The survey weights reduce the effective sample to 9,006 of 63,440 training workers, and the public file has no design variables, so the weighted estimates carry no valid standard errors. KNN and SVM were trained on a 10,000-row subsample.

## E4. Future work

Repeating the analysis on earlier NSCG waves would show whether the drivers are stable over time, and the four-level satisfaction answer could be modelled as ordinal instead of binary. SHAP values or partial-dependence plots would show the direction of each driver, which permutation importance does not.

## E5. Ethics

The models use sex, race and citizenship, which are legitimate predictors of pay in survey data but would be discriminatory as inputs to a hiring or pay decision, so the models must not be used that way, and the pay gaps they encode reflect inequality rather than merit. The predictions describe averages for groups and must not be presented as personal career advice. The data is anonymised public-use data (locations only as broad regions) and the app shows only aggregates and predictions, so no respondent can be identified.

## E6. Links

- Streamlit app and repository: links added after deployment
