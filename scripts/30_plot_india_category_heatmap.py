from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "processed" / "india_protests_2015_2025.csv"
if not file_path.exists():
    file_path = Path("data/processed/india_protests_2015_2025.csv")

df = pd.read_csv(file_path)

# Ensure year is numeric
df["year"] = pd.to_numeric(df["year"], errors="coerce")
df = df[df["year"].between(2015, 2025)].copy()

# Clean category labels
label_map = {
    "communal": "Communal",
    "students-jobs-exams": "Students / Jobs / Exams",
    "caste": "Caste Mobilization",
    "labour": "Labour & Workers",
    "other": "Other Specific Issues",
    "farmers": "Farmers & Agrarian",
    "regional-separatist": "Regional / Separatist",
    "environment-land": "Environment & Land",
    "women-safety": "Women's Safety & Rights",
    "political-party": "Party / Political",
    "prices-economic": "Prices & Economic",
    "anti-corruption": "Anti-Corruption"
}

df["clean_type"] = df["type"].fillna("Other Specific Issues").apply(
    lambda x: label_map.get(str(x).strip().lower(), str(x).title())
)

# Create year-category frequency table
heatmap_data = pd.crosstab(df["clean_type"], df["year"])

# Reindex all years (2015–2025)
years = list(range(2015, 2026))
heatmap_data = heatmap_data.reindex(columns=years, fill_value=0)

# Sort rows by total protest volume descending
heatmap_data["Total"] = heatmap_data.sum(axis=1)
heatmap_data = heatmap_data.sort_values("Total", ascending=False)
heatmap_matrix = heatmap_data.drop(columns=["Total"])

viz_dir = base / "visualizations"
viz_dir.mkdir(parents=True, exist_ok=True)

# Plot Heatmap (Pure Matplotlib - No Seaborn Dependency Required)
fig, ax = plt.subplots(figsize=(15, 8.5))

im = ax.imshow(heatmap_matrix.values, cmap="YlGnBu", aspect="auto")

# Configure axes
ax.set_xticks(np.arange(len(years)))
ax.set_yticks(np.arange(len(heatmap_matrix.index)))
ax.set_xticklabels(years, fontsize=10, fontweight="bold")

# Y-labels with Total Counts for complete context
row_labels = [f"{cat}  [{total}]" for cat, total in zip(heatmap_matrix.index, heatmap_data["Total"])]
ax.set_yticklabels(row_labels, fontsize=10)

# Cell annotations with dynamic color contrast
max_val = heatmap_matrix.values.max()
for i in range(len(heatmap_matrix.index)):
    for j in range(len(years)):
        val = int(heatmap_matrix.values[i, j])
        # White text for dark cells, dark text for light/zero cells
        color = "white" if val > (max_val * 0.55) else ("#081d58" if val > 0 else "#9ecae1")
        fontweight = "bold" if val > 0 else "normal"
        ax.text(j, i, str(val), ha="center", va="center", color=color, fontsize=10, fontweight=fontweight)

# Colorbar
cbar = fig.colorbar(im, ax=ax, fraction=0.03, pad=0.03)
cbar.set_label("Catalogue Records per Year", fontsize=10, labelpad=10)

ax.set_title("India Protest Category Chronology Heatmap (2015–2025)\n[Annual Incidence Across 12 Categories | Category Totals in Brackets]", fontsize=14, fontweight="bold", pad=14)
ax.set_xlabel("Year", fontsize=11, labelpad=8)
ax.set_ylabel("Protest Category [Total Records]", fontsize=11, labelpad=8)

plt.tight_layout()

output_path = viz_dir / "india_category_year_heatmap.png"
plt.savefig(output_path, dpi=300, bbox_inches="tight")
print(f"Graph saved: {output_path}")

# Print formatted summary table to console BEFORE plt.show()
print("\n" + "=" * 78)
print("ANNUAL PROTEST FREQUENCY MATRIX (12 CATEGORIES × 2015–2025)")
print("=" * 78)
print(heatmap_data.to_string())
print(f"\nTotal Documented Records: {int(heatmap_data['Total'].sum())}")
print("=" * 78 + "\n")

plt.show()
