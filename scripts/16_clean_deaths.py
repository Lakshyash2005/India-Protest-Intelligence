from pathlib import Path
import re
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "raw" / "INDIA" / "catalogue.csv"
if not file_path.exists():
    file_path = Path("data/raw/INDIA/catalogue.csv")
if not file_path.exists():
    file_path = Path("data/raw/catalogue.csv")

df = pd.read_csv(file_path)

df["deaths_original"] = df["deaths"]

def extract_numeric(value):
    if pd.isna(value):
        return pd.NA

    value = str(value).strip()

    if re.fullmatch(r"\d+", value):
        return int(value)

    return pd.NA

df["deaths_numeric"] = (
    df["deaths_original"].apply(extract_numeric)
).astype("Int64")

def classify_deaths(value):
    if pd.isna(value):
        return "Unknown"

    value = str(value).strip().lower()

    if value in ["n/a", "na", "not available", "unknown"]:
        return "Unknown"

    if re.fullmatch(r"\d+", value):
        if int(value) == 0:
            return "Explicit zero"
        return "Numeric value"

    if value.startswith("0"):
        return "Zero stated with context"

    if re.match(r"^\d+\s*[-–]\s*\d+", value):
        return "Range or disputed figure"

    if any(word in value for word in [
        "some reports", "other reports", "sources differ",
        "estimates", "tally", "official", "unofficial"
    ]):
        return "Qualified or conflicting claim"

    return "Contextual claim - review"

df["deaths_status"] = df["deaths_original"].apply(classify_deaths)

# Display results
print("\nDEATHS CLEANING SUMMARY")
print("Total records:", len(df))
print("\nClassification counts:")
status_counts = df["deaths_status"].value_counts(dropna=False)
print(status_counts.to_string())

print("\nNumeric values extracted:")
print(df["deaths_numeric"].notna().sum())

print("\nRecords requiring contextual review:")
print(
    df.loc[
        df["deaths_status"].isin([
            "Range or disputed figure",
            "Qualified or conflicting claim",
            "Contextual claim - review"
        ]),
        ["id", "name", "deaths_original", "deaths_status"]
    ].to_string(index=False)
)

output_path = base / "data" / "processed" / "india_deaths_cleaning_demo.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)

print("\nSaved to:", output_path)

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.barh(status_counts.index[::-1], status_counts.values[::-1], color="#31a354")
    ax.set_title("Categorization of Deaths Reporting in Indian Protests", fontsize=13)
    ax.set_xlabel("Number of Records")
    ax.grid(axis="x", linestyle="--", alpha=0.6)

    for bar in bars:
        width = bar.get_width()
        ax.text(width + 0.5, bar.get_y() + bar.get_height() / 2, str(int(width)), va="center")

    plt.tight_layout()
    chart_path = viz_dir / "deaths_classification.png"
    plt.savefig(chart_path, dpi=300)
    plt.close()
    print(f"\n[Chart Saved] {chart_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
