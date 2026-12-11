# Design Notes – Day 7

## Configuration
Analysis settings live in `config/settings.json`: source file, output folder, category/group columns, numeric columns, ANOVA metric, significance level (alpha), and maximum allowed rows.

## Validation and cleaning
- Reject non-DataFrame and empty input.
- Reject datasets above configured row limit.
- Validate required columns.
- Convert numeric columns safely; invalid/missing values are imputed with the column median (or zero if all values are missing).
- Missing group labels become `Unknown`.

## Analysis
- Scatter plot visualizes the relationship between the first two configured numeric columns.
- Boxplot compares the configured metric across categories; median, interquartile range, whiskers and outliers help inspect skewness and spread.
- One-way ANOVA compares mean metric values across category groups.

## Tests
Covers empty input, wrong type, missing columns, a 6,000-row dataset, missing values, and generated output artifacts.

## Statistical caution
ANOVA assumes independent observations, approximately normal residuals within groups, and similar group variances. Review these assumptions before reporting a formal conclusion. Statistical significance is not the same as practical importance.
