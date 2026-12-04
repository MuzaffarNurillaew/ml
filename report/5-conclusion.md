# Conclusion

Back to our three classmates. Across all US graduates (weighted), the developer earns most (median \$120,000), the business graduate is the most likely to be very satisfied (50.4%), and the teacher comes last on both (\$56,000 and 36.4%). Salary is fairly predictable (R² 0.613); satisfaction is not (ROC-AUC 0.656).

The best-paid path is therefore not the happiest one. In computing, doing work that matches your degree matters more for satisfaction than pay; in business and teaching, pay matters most. The weak satisfaction signal is a finding too: what makes work enjoyable, such as a good manager or meaningful tasks, is not in the survey.

**Limitations.** This is a one-year, self-reported snapshot, so results show associations, not causes. Top-coding hides the highest salaries, uneven survey weights shrink the effective sample to 9,006 of 63,440 training workers, and KNN and SVM saw only 10,000 rows.

**Future work.** Earlier NSCG waves would test whether drivers stay stable, an ordinal model could use all four satisfaction levels, and SHAP values would show each driver's *direction*.

**Ethics.** Sex, race and citizenship help describe existing pay gaps, but using them for hiring or pay decisions would turn those gaps into discrimination. Predictions are group averages, not personal advice, and the anonymised data and app identify no one.

Repository: <https://github.com/muzaffarnurillaew/ml>. Streamlit app: <https://00017920.streamlit.app/>.
