from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "processed" / "india_shutdown_cleaning_demo.csv"
if not file_path.exists():
    file_path = Path("data/processed/india_shutdown_cleaning_demo.csv")

df = pd.read_csv(file_path)

keywords = [
    "bulk SMS",
    "exam day",
    "tripura incidents"
]

keyword_counts = {}

for keyword in keywords:
    print(f"\n{'='*60}")
    print("SEARCH:", keyword)

    result = df[
        df["internet_shutdown_original"]
        .astype("string")
        .str.contains(keyword, case=False, na=False)
    ]
    keyword_counts[keyword] = len(result)

    print(
        result[
            ["id", "name", "start_date",
            "internet_shutdown_original"]
        ].to_string(index=False)
    )

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    bars = ax.bar(keyword_counts.keys(), keyword_counts.values(), color="#8856a7", width=0.5)
    ax.set_title("Frequency of Special Non-Protest Communication Bans", fontsize=12, fontweight="bold")
    ax.set_ylabel("Records Matched")
    ax.grid(axis="y", linestyle="--", alpha=0.5)

    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 0.1, str(int(h)), ha="center", fontsize=9, fontweight="bold")

    ax.set_ylim(0, max(keyword_counts.values()) + 1.5)
    plt.tight_layout()
    out_path = viz_dir / "special_shutdown_occurrences.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"\n[Chart Saved] {out_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
