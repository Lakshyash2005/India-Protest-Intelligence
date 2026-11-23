from pathlib import Path
import pandas as pd 

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "processed" / "india_protests_2015_2025.csv"
if not file_path.exists():
    file_path = Path("data/processed/india_protests_2015_2025.csv")

df = pd.read_csv(file_path)

# calculate missing value
missing_report = pd.DataFrame({
    "column": df.columns,
    "Missing_count": df.isnull().sum().values,
    "Missing_percentage": (
        df.isnull().mean().values * 100
    ).round(2),
    "Data_type": df.dtypes.astype(str).values
})

missing_report = missing_report.sort_values(
    by="Missing_percentage",
    ascending=False
)

# Display
print("\nDATASET SUMMARY")
print("Total records:", len(df))
print("Total columns:", len(df.columns))
print("Total missing cells:", df.isnull().sum().sum())

output_path = base / "data" / "processed" / "missing_value_report_2015_2025.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
missing_report.to_csv(output_path, index=False)

print("\nREPORT SAVED TO:", output_path)

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    non_zero = missing_report[missing_report["Missing_count"] > 0]
    if len(non_zero) > 0:
        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.barh(non_zero["column"][::-1], non_zero["Missing_percentage"][::-1], color="#e6550d")
        ax.set_xlabel("Missing Percentage (%)")
        ax.set_title("Missing Values (2015–2025 Protest Dataset)")
        ax.set_xlim(0, 105)
        ax.grid(axis="x", linestyle="--", alpha=0.6)

        for bar in bars:
            width = bar.get_width()
            ax.text(width + 1, bar.get_y() + bar.get_height() / 2, f"{width:.1f}%", va="center")

        plt.tight_layout()
        chart_path = viz_dir / "missing_values_2015_2025.png"
        plt.savefig(chart_path, dpi=300)
        plt.close()
        print(f"\n[Chart Saved] {chart_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
