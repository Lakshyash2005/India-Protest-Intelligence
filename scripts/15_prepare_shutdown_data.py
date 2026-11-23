from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
input_path = base / "data" / "processed" / "india_shutdown_cleaning_demo.csv"
if not input_path.exists():
    input_path = Path("data/processed/india_shutdown_cleaning_demo.csv")

df = pd.read_csv(input_path)

df["start_date"] = pd.to_datetime(
    df["start_date"], errors="coerce"
)
filtered = df[
    (df["start_date"] >= '2015-01-01') &
    (df["start_date"] <= "2025-12-31")
].copy()

# save it
output_path = base / "data" / "processed" / "india_shutdown_clean_2015_2025.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
filtered.to_csv(output_path, index=False)

print("Original records:", len(df))
print("Records in project period:", len(filtered))
print("Excluded records:", len(df) - len(filtered))

print("\nCLASSIFICATION COUNTS:")
class_counts = filtered["internet_shutdown_clean"].value_counts()
print(class_counts)

print("\nYEAR-WISE RECORDS:")
year_counts = filtered["start_date"].dt.year.value_counts().sort_index()
print(year_counts)

print("\nSaved to:", output_path)

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 5))
    bars = ax.bar(year_counts.index.astype(str), year_counts.values, color="#756bb1")
    ax.set_title("Protests with Documented Internet Shutdown Status (2015–2025)")
    ax.set_xlabel("Year")
    ax.set_ylabel("Records")
    ax.grid(axis="y", linestyle="--", alpha=0.6)

    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.3, str(int(h)), ha="center")

    plt.tight_layout()
    chart_path = viz_dir / "shutdowns_2015_2025_trends.png"
    plt.savefig(chart_path, dpi=300)
    plt.close()
    print(f"\n[Chart Saved] {chart_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
