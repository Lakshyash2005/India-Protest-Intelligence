from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "processed" / "global_acled_outlier_analysis_2015_2025.csv"
if not file_path.exists():
    file_path = Path("data/processed/global_acled_outlier_analysis_2015_2025.csv")

df = pd.read_csv(file_path)

# Calculate IQR metrics
events = df["EVENTS"].dropna()
q1 = events.quantile(0.25)
median = events.median()
q3 = events.quantile(0.75)
iqr = q3 - q1
upper_cutoff = q3 + 1.5 * iqr

# Prepare top outliers
top_outliers = (
    df[df["EVENTS"] > upper_cutoff]
    .sort_values("EVENTS", ascending=False)
    .head(10)
    .copy()
)
top_outliers["label"] = top_outliers["COUNTRY"] + " (" + top_outliers["YEAR"].astype(str) + ")"

# Setup 2-panel figure
viz_dir = base / "visualizations"
viz_dir.mkdir(parents=True, exist_ok=True)

fig, (ax_box, ax_bar) = plt.subplots(2, 1, figsize=(12, 9), gridspec_kw={"height_ratios": [1, 1.4]})

# Panel 1: Annotated Boxplot
box = ax_box.boxplot(
    events,
    vert=False,
    patch_artist=True,
    showmeans=True,
    widths=0.45,
    boxprops=dict(facecolor="#d0e1f9", color="#1c3b57", linewidth=1.5),
    medianprops=dict(color="#d95f02", linewidth=2.5),
    meanprops=dict(marker="o", markeredgecolor="#1c3b57", markerfacecolor="#1c3b57", markersize=6),
    flierprops=dict(marker="o", color="#e41a1c", alpha=0.5, markersize=5)
)

ax_box.axvline(upper_cutoff, color="#e41a1c", linestyle="--", linewidth=1.5, label=f"Outlier Cutoff (Q3 + 1.5×IQR = {int(upper_cutoff):,})")
ax_box.axvline(median, color="#d95f02", linestyle=":", linewidth=1.5, label=f"Median = {int(median):,}")

ax_box.set_title("Global Demonstration Events Distribution (2015–2025)\nStatistical Boxplot with Outlier Threshold", fontsize=13, fontweight="bold", pad=10)
ax_box.set_xlabel("Annual Demonstration Events", fontsize=10)
ax_box.set_yticks([])
ax_box.grid(axis="x", linestyle="--", alpha=0.5)
ax_box.legend(loc="upper right", frameon=True, fontsize=9)

# Annotate India in Boxplot
india_max = df[df["COUNTRY"] == "India"]["EVENTS"].max()
if pd.notna(india_max):
    ax_box.annotate(
        f"India Peak ({int(india_max):,} events)",
        xy=(india_max, 1),
        xytext=(india_max - 5000, 1.25),
        arrowprops=dict(facecolor="#e6550d", arrowstyle="->", lw=1.5),
        fontweight="bold",
        color="#e6550d",
        fontsize=9
    )

# Panel 2: Top 10 Outlier Country-Years
colors = ["#e6550d" if "India" in label else "#3182bd" for label in top_outliers["label"][::-1]]
bars = ax_bar.barh(top_outliers["label"][::-1], top_outliers["EVENTS"][::-1], color=colors, height=0.65)

ax_bar.axvline(upper_cutoff, color="#e41a1c", linestyle="--", linewidth=1.2, label=f"Outlier Cutoff ({int(upper_cutoff):,})")
ax_bar.set_title("Top 10 Global Outlier Country-Years (Highest Protest Activity)", fontsize=13, fontweight="bold", pad=10)
ax_bar.set_xlabel("Number of Demonstration Events", fontsize=10)
ax_bar.grid(axis="x", linestyle="--", alpha=0.5)

# Add value labels on bars
for bar in bars:
    width = bar.get_width()
    ax_bar.text(
        width + 250,
        bar.get_y() + bar.get_height() / 2,
        f"{int(width):,}",
        va="center",
        fontsize=9,
        fontweight="bold"
    )

# Custom legend for panel 2
from matplotlib.patches import Patch
custom_legend = [
    Patch(facecolor="#e6550d", label="India"),
    Patch(facecolor="#3182bd", label="Other Countries"),
    plt.Line2D([0], [0], color="#e41a1c", linestyle="--", label="Outlier Threshold")
]
ax_bar.legend(handles=custom_legend, loc="lower right", fontsize=9)

plt.tight_layout()

output_img = viz_dir / "global_acled_boxplot.png"
plt.savefig(output_img, dpi=300)
print(f"Graph saved: {output_img}")

plt.show()
