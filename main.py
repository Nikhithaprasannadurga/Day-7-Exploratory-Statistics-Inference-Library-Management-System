from pathlib import Path
import json
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent
CONFIG_PATH = BASE_DIR / "config" / "settings.json"

def load_config(config_path=CONFIG_PATH):
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {path}")
    with path.open(encoding="utf-8") as f:
        config = json.load(f)
    required = {"input_file", "output_dir", "category_column", "numeric_columns",
                "group_column", "anova_metric", "alpha", "max_rows"}
    missing = required.difference(config)
    if missing:
        raise ValueError(f"Missing config keys: {sorted(missing)}")
    if not isinstance(config["alpha"], (int, float)) or not 0 < config["alpha"] < 1:
        raise ValueError("alpha must be between 0 and 1.")
    if not isinstance(config["max_rows"], int) or isinstance(config["max_rows"], bool) or config["max_rows"] <= 0:
        raise ValueError("max_rows must be a positive integer.")
    if not isinstance(config["numeric_columns"], list) or not config["numeric_columns"]:
        raise ValueError("numeric_columns must be a non-empty list.")
    return config

def validate_dataframe(df, config):
    if not isinstance(df, pd.DataFrame):
        raise TypeError("Input must be a pandas DataFrame.")
    if df.empty:
        raise ValueError("Input dataset is empty.")
    if len(df) > config["max_rows"]:
        raise ValueError(f"Dataset exceeds max_rows={config['max_rows']}.")
    required = {config["category_column"], config["group_column"], *config["numeric_columns"]}
    missing = required.difference(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    return True

def prepare_data(df, config):
    validate_dataframe(df, config)
    data = df.copy()
    for col in config["numeric_columns"]:
        data[col] = pd.to_numeric(data[col], errors="coerce")
        median = data[col].median()
        data[col] = data[col].fillna(0 if pd.isna(median) else median)
    data[config["group_column"]] = data[config["group_column"]].fillna("Unknown").astype(str)
    return data

def run_analysis(df, config, output_dir):
    data = prepare_data(df, config)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    x_col = config["numeric_columns"][0]
    y_col = config["numeric_columns"][1] if len(config["numeric_columns"]) > 1 else x_col
    plt.figure(figsize=(8, 5))
    plt.scatter(data[x_col], data[y_col], alpha=0.65)
    plt.xlabel(x_col)
    plt.ylabel(y_col)
    plt.title(f"{x_col} vs {y_col} – Library Loan Records")
    plt.tight_layout()
    plt.savefig(output_dir / "scatter_trend.png", dpi=150)
    plt.close()

    group_col = config["group_column"]
    metric = config["anova_metric"]
    groups = [g[metric].dropna().values for _, g in data.groupby(group_col) if len(g[metric].dropna()) > 0]
    group_names = [name for name, g in data.groupby(group_col) if len(g[metric].dropna()) > 0]
    plt.figure(figsize=(8, 5))
    box_data = [data.loc[data[group_col] == name, metric].dropna().values for name in group_names]
    plt.boxplot(box_data, tick_labels=group_names, showfliers=True)
    plt.xlabel(group_col)
    plt.ylabel(metric)
    plt.title(f"{metric} distribution by {group_col}")
    plt.tight_layout()
    plt.savefig(output_dir / "loan_days_boxplot.png", dpi=150)
    plt.close()

    if len(groups) < 2 or any(len(g) < 2 for g in groups):
        raise ValueError("ANOVA requires at least two groups with at least two observations each.")
    f_stat, p_value = stats.f_oneway(*groups)
    report = (
        "LIBRARY MANAGEMENT SYSTEM – EXPLORATORY STATISTICS\n"
        "===================================================\n"
        f"Rows analyzed: {len(data)}\n"
        f"Metric: {metric}\n"
        f"Groups: {', '.join(group_names)}\n"
        f"ANOVA F-statistic: {f_stat:.4f}\n"
        f"ANOVA p-value: {p_value:.6g}\n"
        f"Alpha: {config['alpha']}\n"
        f"Conclusion: {'Statistically significant difference among group means' if p_value < config['alpha'] else 'No statistically significant difference detected'}\n\n"
        "Interpretation note: one-way ANOVA compares group means; check assumptions (independence, approximate normality, and variance homogeneity) before making a formal conclusion.\n"
    )
    (output_dir / "analysis_report.txt").write_text(report, encoding="utf-8")
    data.to_csv(output_dir / "library_loans_cleaned.csv", index=False)
    return {"f_statistic": float(f_stat), "p_value": float(p_value), "rows": len(data)}

def main():
    config = load_config()
    input_path = BASE_DIR / config["input_file"]
    df = pd.read_csv(input_path)
    result = run_analysis(df, config, BASE_DIR / config["output_dir"])
    print("Exploratory statistics analysis completed.")
    print(f"Rows analyzed: {result['rows']}")
    print(f"ANOVA F-statistic: {result['f_statistic']:.4f}")
    print(f"ANOVA p-value: {result['p_value']:.6g}")
    print(f"Outputs saved to: {BASE_DIR / config['output_dir']}")

if __name__ == "__main__":
    main()
