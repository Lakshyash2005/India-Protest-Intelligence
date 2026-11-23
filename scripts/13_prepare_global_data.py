from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent

# Load original ACLED workbook
file_path = base / "data" / "raw" / "GLOBAL" / "number_of_demonstration_events_by_country-year_as-of-06Nov2026.xlsx"
if not file_path.exists():
    file_path = Path("data/raw/GLOBAL/number_of_demonstration_events_by_country-year_as-of-06Nov2026.xlsx")

df = pd.read_excel(file_path)

# Keep only our project's years
global_df = df[
    (df["YEAR"] >= 2015) &
    (df["YEAR"] <= 2025)
].copy()

# Sort by country and year
global_df = global_df.sort_values(
    ["COUNTRY", "YEAR"]
).reset_index(drop=True)

# Save processed dataset
output_path = base / "data" / "processed" / "global_demonstrations_2015_2025.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
global_df.to_csv(output_path, index=False)

# Verify the result
print("GLOBAL DATASET PREPARATION")
print("Total records:", len(global_df))
print("Unique countries:", global_df["COUNTRY"].nunique())
print("First year:", global_df["YEAR"].min())
print("Last year:", global_df["YEAR"].max())

print("\nINDIA CHECK")
print(
    global_df[global_df["COUNTRY"] == "India"]
    .to_string(index=False)
)

print("\nSaved successfully:", output_path)

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    top_countries = (
        global_df.groupby("COUNTRY")["EVENTS"]
        .sum()
        .sort_values(ascending=False)
        .head(10)
    )

    fig, ax = plt.subplots(figsize=(10, 5))
    colors = ["#d95f02" if c == "India" else "#2b8cbe" for c in top_countries.index[::-1]]
    bars = ax.barh(top_countries.index[::-1], top_countries.values[::-1], color=colors)
    ax.set_title("Top 10 Countries by Total Demonstration Events (2015–2025)", fontsize=13)
    ax.set_xlabel("Total Demonstration Events")
    ax.grid(axis="x", linestyle="--", alpha=0.6)

    for bar in bars:
        width = bar.get_width()
        ax.text(width + 500, bar.get_y() + bar.get_height() / 2, f"{int(width):,}", va="center", fontsize=8)

    plt.tight_layout()
    chart_path = viz_dir / "top_global_demonstration_countries.png"
    plt.savefig(chart_path, dpi=300)
    plt.close()
    print(f"\n[Chart Saved] {chart_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
