from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "raw" / "INDIA" / "catalogue.csv"
if not file_path.exists():
    file_path = Path("data/raw/INDIA/catalogue.csv")
if not file_path.exists():
    file_path = Path("data/raw/catalogue.csv")

df = pd.read_csv(file_path)

columns = [
    "crowd_police",
    "crowd_organiser",
    "nearest_election",
    "days_to_poll",
    "foreign_funding_or_amplification_claims",
    "crowd_press",
    "deaths",
    "internet_shutdown",
    "demands"
]

print("\n1. DATA TYPES")
print(df[columns].dtypes.to_string())

print("\n2. SAMPLE MISSING RECORDS:")

stats = []
for column in columns:
    missing_rows = df[df[column].isna()]
    missing_count = len(missing_rows)
    missing_pct = (missing_count / len(df)) * 100
    stats.append({"column": column, "missing_count": missing_count, "missing_pct": missing_pct})

    print("\n COLUMN:", column)
    print("MISSING RECORDS:", missing_count)

    if missing_count > 0:
        print(
            missing_rows[
                ["id", "name", "start_date", column]
            ].head(5).to_string(index=False)
        )

print("\n3. AVAILABLE VALUES")
for column in columns:
    print("\n", column)
    print(df[column].value_counts(dropna=False).head(10))

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    stat_df = pd.DataFrame(stats).sort_values("missing_pct", ascending=True)
    fig, ax = plt.subplots(figsize=(10, 5.5))
    bars = ax.barh(stat_df["column"], stat_df["missing_pct"], color="#e6550d", height=0.62)
    ax.set_title("Qualitative & Event Attributes: Missingness Rates (%)", fontsize=13, fontweight="bold")
    ax.set_xlabel("Missing Percentage (%)")
    ax.set_xlim(0, 115)
    ax.grid(axis="x", linestyle="--", alpha=0.5)

    for bar, count in zip(bars, stat_df["missing_count"]):
        w = bar.get_width()
        ax.text(w + 1.5, bar.get_y() + bar.get_height() / 2, f"{w:.1f}% ({count}/{len(df)})", va="center", fontsize=8.5)

    plt.tight_layout()
    out_path = viz_dir / "qualitative_missing_rates.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"\n[Chart Saved] {out_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
