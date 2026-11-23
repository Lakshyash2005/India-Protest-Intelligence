from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "processed" / "india_protests_2015_2025.csv"
if not file_path.exists():
    file_path = Path("data/processed/india_protests_2015_2025.csv")

df = pd.read_csv(file_path)

missing = df[df["demands"].isna()]

for _, row in missing.iterrows():
    print("\n" + "=" * 70)
    print("ID:", row["id"])
    print("EVENT:", row["name"])
    print("DATE:", row["start_date"])
    print("TYPE:", row["type"])
    print("TRIGGER:", row["trigger"])
    print("DEMANDS:", row["demands"])
    print("OUTCOME:", row["outcome"])
    print("=" * 70)

print(f"\nMissing Demands: {len(missing)} / {len(df)}")

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    available_count = len(df) - len(missing)
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.pie(
        [available_count, len(missing)],
        labels=["Demands Documented", "Missing Demands"],
        autopct="%1.1f%%",
        colors=["#31a354", "#e6550d"],
        startangle=90
    )
    ax.set_title("Demands Field Completeness (2015–2025)", fontsize=13)

    plt.tight_layout()
    chart_path = viz_dir / "demands_availability.png"
    plt.savefig(chart_path, dpi=300)
    plt.close()
    print(f"\n[Chart Saved] {chart_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
