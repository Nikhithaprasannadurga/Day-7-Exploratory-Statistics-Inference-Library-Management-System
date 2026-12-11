# Day 7 – Exploratory Statistics Inference: Library Management System

## Objective
Analyze library loan records using scatter plots, boxplots to inspect skewness/outliers, and one-way ANOVA to compare mean loan duration across book categories. Settings are stored in `config/settings.json`, not hard-coded in the analysis logic.

## Project structure
- `main.py` – config loading, validation, cleaning, charts, ANOVA
- `config/settings.json` – input/output paths, columns, alpha, row limit
- `data/library_loans_dirty.csv` – synthetic practice dataset with missing values
- `tests/test_analysis.py` – edge-case and output tests
- `outputs/` – generated charts, cleaned data, and report
- `DESIGN_NOTES.md` – analysis and assumptions

## Windows PowerShell setup
```powershell
python -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run
```powershell
python main.py
```

## Run tests
```powershell
python -m unittest discover -s tests -v
```

## Generated outputs
- `scatter_trend.png` – scatter plot for numeric columns
- `loan_days_boxplot.png` – loan duration distribution by book category; inspect median, IQR, whiskers and outliers
- `analysis_report.txt` – ANOVA F-statistic, p-value and conclusion
- `library_loans_cleaned.csv` – cleaned dataset

## Statistical interpretation
One-way ANOVA tests whether the mean loan duration is equal across categories. If p-value < alpha, reject the equal-means null hypothesis. This does not prove causation. Check independence, approximate normality within groups, and homogeneity of variances. For unequal variances, consider Welch's ANOVA; for strongly non-normal data, consider a suitable non-parametric alternative.

## Data note
The included dataset is synthetic and intended for practice, not real library operational reporting.
