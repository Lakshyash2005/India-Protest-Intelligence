from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "raw" / "GLOBAL" / "number_of_demonstration_events_by_country-year_as-of-06Nov2026.xlsx"
if not file_path.exists():
    file_path = Path("data/raw/GLOBAL/number_of_demonstration_events_by_country-year_as-of-06Nov2026.xlsx")

df = pd.read_excel(file_path)

# basics
print("\n1. DATASET OVERVIEW")
print("Total records:", len(df))
print("Total columns:", len(df.columns))
print("Column names:", df.columns.tolist())

# MISSING
print("\n2. MISSING VALUES")
print(df.isnull().sum())

# check duplicates
print("\n3. DUPLICATES CHECKS")
print("Duplicate rows:", df.duplicated().sum())

print(
    "Duplicate country-year pairs:",
    df.duplicated(subset=["COUNTRY", "YEAR"]).sum()
)

# check coverage
print("\n4. YEAR COVERAGE")
print("First year:", df["YEAR"].min())
print("Last year:", df["YEAR"].max())
print("Unique years:", sorted(df["YEAR"].unique()))

# no of countries
print("\n5. COUNTRIES PER YEAR")
print(
    df.groupby("YEAR")["COUNTRY"]
    .nunique()
    .to_string()
)

print("\n6. INDIA DATA")
india_df = df[df["COUNTRY"].str.strip().str.lower() == "india"].sort_values("YEAR")
print(india_df.to_string(index=False))

# Check the project period
project_df = df[
    (df["YEAR"] >= 2015) &
    (df["YEAR"] <= 2025)
].copy()

print("\n7. PROJECT PERIOD: 2015–2025")
print("Total records:", len(project_df))
print("Countries represented:", project_df["COUNTRY"].nunique())
print("Years represented:", project_df["YEAR"].nunique())

# Check invalid event counts
print("\n8. EVENT COUNT VALIDATION")
print("Negative event counts:", (df["EVENTS"] < 0).sum())
print("Missing event counts:", df["EVENTS"].isnull().sum())

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(india_df["YEAR"].astype(str), india_df["EVENTS"], marker="o", color="#d95f02", linewidth=2.5, label="India Events")
    ax.set_title("Demonstration Events in India (ACLED Country-Year)", fontsize=13)
    ax.set_xlabel("Year")
    ax.set_ylabel("Number of Demonstration Events")
    ax.grid(True, linestyle="--", alpha=0.6)

    for x, y in zip(india_df["YEAR"].astype(str), india_df["EVENTS"]):
        ax.annotate(f"{int(y):,}", (x, y), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8)

    plt.tight_layout()
    chart_path = viz_dir / "india_demonstrations_over_time.png"
    plt.savefig(chart_path, dpi=300)
    plt.close()
    print(f"\n[Chart Saved] {chart_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
