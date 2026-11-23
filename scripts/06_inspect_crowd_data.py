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
    "crowd_press"
]

print("\nCROWD DATA QUALITY REPORT")
print("=" * 60)
print("TOTAL RECORDS:", len(df))

stats = []
for col in columns:
    missing = int(df[col].isna().sum())
    available = int(df[col].notna().sum())
    stats.append({"column": col, "available": available, "missing": missing})

    print(f"\nCOLUMN: {col}")
    print("Missing:", missing)
    print("Missing percentage:", round(missing / len(df) * 100, 2))
    print("Available:", available)
    print("Available percentage:", round(available / len(df) * 100, 2))

    print("\nExamples:")
    if available > 0:
        print(
            df.loc[df[col].notna(), ["id", "name", col]]
            .head(12)
            .to_string(index=False)
        )
    else:
        print("  (No available records)")

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    stat_df = pd.DataFrame(stats)
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.bar(stat_df["column"], stat_df["available"], label="Available", color="#2b8cbe")
    ax.bar(stat_df["column"], stat_df["missing"], bottom=stat_df["available"], label="Missing", color="#e0f3f8")

    ax.set_ylabel("Number of Records")
    ax.set_title("Crowd Estimate Data Availability by Source")
    ax.legend()
    plt.xticks(rotation=15)
    plt.tight_layout()

    out_img = viz_dir / "crowd_data_availability.png"
    plt.savefig(out_img, dpi=300)
    plt.close()
    print(f"\n[Chart Saved] {out_img}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
