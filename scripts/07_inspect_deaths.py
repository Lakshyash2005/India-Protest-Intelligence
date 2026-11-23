from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "raw" / "INDIA" / "catalogue.csv"
if not file_path.exists():
    file_path = Path("data/raw/INDIA/catalogue.csv")
if not file_path.exists():
    file_path = Path("data/raw/catalogue.csv")

df = pd.read_csv(file_path)

print("\nDEATHS COLUMN OVERVIEW")
print("Total records:", len(df))
print("Missing values:", df["deaths"].isna().sum())
print("Available values:", df["deaths"].notna().sum())

print("\nMOST COMMON ORIGINAL VALUES")
print(df["deaths"].value_counts(dropna=False).head(25).to_string())

deaths_text = df["deaths"].astype("string").str.strip()

simple_numeric = deaths_text.str.fullmatch(
    r"\d+(?:\.\d+)?",
    na=False
)

complex_records = df[
    df["deaths"].notna() & ~simple_numeric
]

print("\nCOMPLEX RECORDS REQUIRING CAREFUL REVIEW")
print("count:", len(complex_records))

print(
    complex_records[
        ["id", "name", "start_date", "deaths"]
    ].to_string(index=False)
)

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    counts = {
        "Missing (Unreported)": int(df["deaths"].isna().sum()),
        "Simple Numeric": int(simple_numeric.sum()),
        "Complex/Disputed": len(complex_records)
    }

    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(counts.keys(), counts.values(), color=["#bdbdbd", "#6baed6", "#e6550d"])
    ax.set_title("Deaths Column Reporting Complexity", fontsize=13)
    ax.set_ylabel("Records")
    ax.grid(axis="y", linestyle="--", alpha=0.6)

    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 1, str(h), ha="center", fontweight="bold")

    plt.tight_layout()
    chart_path = viz_dir / "deaths_data_complexity.png"
    plt.savefig(chart_path, dpi=300)
    plt.close()
    print(f"\n[Chart Saved] {chart_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
