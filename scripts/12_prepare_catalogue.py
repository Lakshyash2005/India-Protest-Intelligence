from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "raw" / "INDIA" / "catalogue.csv"
if not file_path.exists():
    file_path = Path("data/raw/INDIA/catalogue.csv")
if not file_path.exists():
    file_path = Path("data/raw/catalogue.csv")

df = pd.read_csv(file_path)

print("Original records:", len(df))

# CONVERTING PROPER FORMAT 
df["start_date"] = pd.to_datetime(
    df["start_date"],
    errors="coerce"
)

missing_dates = df["start_date"].isna().sum()
print("MISSING OR INVALID START DATES:", missing_dates)

start = pd.Timestamp("2015-01-01")
end = pd.Timestamp("2025-12-31")
filtered_df = df[
    (df["start_date"] >= start) &
    (df["start_date"] <= end)
].copy()

filtered_df["year"] = filtered_df["start_date"].dt.year

# create processed folder
output_folder = base / "data" / "processed"
output_folder.mkdir(parents=True, exist_ok=True)

# save filtered data 
output_path = output_folder / "india_protests_2015_2025.csv"
filtered_df.to_csv(output_path, index=False)

# result
print("FILTERED RESULT")
print("Original records:", len(df))
print("Records in 2015-2025:", len(filtered_df))
print("Records excluded by date:", len(df) - len(filtered_df))
print("\nYEAR-WISE RECORD COUNTS:")
year_counts = filtered_df["year"].value_counts().sort_index()
print(year_counts)

print("\nSaved File:", output_path)

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.bar(year_counts.index.astype(str), year_counts.values, color="#2b8cbe", edgecolor="#08589e")
    ax.set_title("Protests in India per Year (2015–2025)", fontsize=14, pad=12)
    ax.set_xlabel("Year", fontsize=11)
    ax.set_ylabel("Number of Protests", fontsize=11)
    ax.grid(axis="y", linestyle="--", alpha=0.6)

    for i, v in enumerate(year_counts.values):
        ax.text(i, v + 0.3, str(v), ha="center", va="bottom", fontweight="bold")

    plt.tight_layout()
    chart_path = viz_dir / "protests_by_year_2015_2025.png"
    plt.savefig(chart_path, dpi=300)
    plt.close()
    print(f"\n[Chart Saved] {chart_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
