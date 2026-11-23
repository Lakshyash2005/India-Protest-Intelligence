from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "processed" / "india_shutdown_cleaning_demo.csv"
if not file_path.exists():
    file_path = Path("data/processed/india_shutdown_cleaning_demo.csv")

df = pd.read_csv(file_path)

review_values = df.loc[
    df["internet_shutdown_clean"] == "Needs review",
    "internet_shutdown_original"
]

print("\nVALUES MARKED AS NEEDS REVIEW:\n")
print(review_values.value_counts(dropna=False).to_string())

print("\nTOTAL RECORDS NEEDING REVIEW:", len(review_values))

# Overall classification distribution
class_counts = df["internet_shutdown_clean"].value_counts()

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    colors = ["#de2d26" if k == "Needs review" else "#3182bd" for k in class_counts.index]
    bars = ax.bar(class_counts.index, class_counts.values, color=colors, width=0.55)
    ax.set_title("Internet Shutdown Quality Audit: Review Verification", fontsize=12, fontweight="bold")
    ax.set_ylabel("Records")
    plt.xticks(rotation=20, ha="right")
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 2, str(int(h)), ha="center", fontsize=9, fontweight="bold")

    plt.tight_layout()
    out_path = viz_dir / "shutdown_review_status.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"\n[Chart Saved] {out_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
