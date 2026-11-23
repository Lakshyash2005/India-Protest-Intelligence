from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "raw" / "INDIA" / "catalogue.csv"
if not file_path.exists():
    file_path = Path("data/raw/INDIA/catalogue.csv")
if not file_path.exists():
    file_path = Path("data/raw/catalogue.csv")

df = pd.read_csv(file_path)

print("DATASET SHAPE:", df.shape)

missing = df.isnull().sum()
missing_percentage = (missing / len(df) * 100).round(2)

missing_report = pd.DataFrame({
    "Missing_Count": missing,
    "Missing_Percentage": missing_percentage
})
missing_report = missing_report.sort_values(
    "Missing_Count",
    ascending=False
)

print("\nMISSING VALUE REPORT")
print(missing_report.to_string())

print("\nTOTAL MISSING CELLS:", missing.sum())

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    non_zero = missing_report[missing_report["Missing_Count"] > 0]
    if len(non_zero) > 0:
        fig, ax = plt.subplots(figsize=(10, 6))
        bars = ax.barh(non_zero.index[::-1], non_zero["Missing_Percentage"][::-1], color="#e6550d")
        ax.set_xlabel("Missing Percentage (%)")
        ax.set_title("Missing Values by Column (Catalogue Dataset)")
        ax.set_xlim(0, 105)
        ax.grid(axis="x", linestyle="--", alpha=0.6)

        for bar in bars:
            width = bar.get_width()
            ax.text(width + 1, bar.get_y() + bar.get_height() / 2, f"{width:.1f}%", va="center", fontsize=9)

        plt.tight_layout()
        chart_path = viz_dir / "missing_values_report.png"
        plt.savefig(chart_path, dpi=300)
        plt.close()
        print(f"\n[Chart Saved] {chart_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
