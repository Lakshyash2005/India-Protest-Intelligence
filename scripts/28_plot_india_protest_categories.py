from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "processed" / "india_protests_2015_2025.csv"
if not file_path.exists():
    file_path = Path("data/processed/india_protests_2015_2025.csv")

df = pd.read_csv(file_path)

# Clean and standardize category names
def clean_label(cat):
    label_map = {
        "communal": "Communal",
        "students-jobs-exams": "Students / Jobs / Exams",
        "labour": "Labour & Workers",
        "caste": "Caste Mobilization",
        "other": "Other Specific Issues",
        "farmers": "Farmers & Agrarian",
        "regional-separatist": "Regional / Separatist",
        "environment-land": "Environment & Land",
        "women-safety": "Women's Safety & Rights",
        "political-party": "Party / Political",
        "prices-economic": "Prices & Economic",
        "anti-corruption": "Anti-Corruption"
    }
    return label_map.get(str(cat).strip().lower(), str(cat).title())

df["clean_type"] = df["type"].fillna("Unknown").apply(clean_label)

# Clean violence into 3 core tiers
df["violence_tier"] = (
    df["violence"]
    .astype("string")
    .str.extract(r"^\s*(lethal|none|clashes)\b", flags=2)[0]
    .str.lower()
    .map({"none": "Peaceful (None)", "clashes": "Clashes", "lethal": "Lethal"})
    .fillna("Unclassified")
)

total_records = len(df)
cat_counts = df["clean_type"].value_counts().sort_values(ascending=True)

viz_dir = base / "visualizations"
viz_dir.mkdir(parents=True, exist_ok=True)

# 2-Panel Layout: Category Distribution (Left) + Violence Severity by Category (Right)
fig, (ax_bar, ax_stack) = plt.subplots(1, 2, figsize=(16, 8), gridspec_kw={"width_ratios": [1.1, 1.2]})

# ----------------- Left Panel: Overall Category Volume -----------------
bars = ax_bar.barh(cat_counts.index, cat_counts.values, color="#3182bd", height=0.68, edgecolor="#08519c")

ax_bar.set_title("Protest Catalogue by Category\n(India 2015–2025, N=135)", fontsize=13, fontweight="bold", pad=12)
ax_bar.set_xlabel("Number of Documented Protests", fontsize=10)
ax_bar.grid(axis="x", linestyle="--", alpha=0.5)

for bar in bars:
    width = bar.get_width()
    pct = (width / total_records) * 100
    ax_bar.text(
        width + 0.35,
        bar.get_y() + bar.get_height() / 2,
        f"{int(width)} ({pct:.1f}%)",
        va="center",
        fontsize=8.5,
        fontweight="bold"
    )

ax_bar.set_xlim(0, cat_counts.max() * 1.25)

# ----------------- Right Panel: Violence Severity Breakdown -----------------
# Filter top 8 categories for stacked analysis
top8_cats = df["clean_type"].value_counts().head(8).index[::-1]
cross_tab = pd.crosstab(df["clean_type"], df["violence_tier"])

# Ensure columns exist in order
cols_order = ["Peaceful (None)", "Clashes", "Lethal"]
for c in cols_order:
    if c not in cross_tab.columns:
        cross_tab[c] = 0
cross_tab = cross_tab.loc[top8_cats, cols_order]

palette = {"Peaceful (None)": "#74c476", "Clashes": "#fd8d3c", "Lethal": "#de2d26"}

left_vals = pd.Series(0, index=cross_tab.index)
for tier in cols_order:
    vals = cross_tab[tier]
    ax_stack.barh(
        cross_tab.index,
        vals,
        left=left_vals,
        label=tier,
        color=palette[tier],
        height=0.68,
        edgecolor="white"
    )
    # Add count labels inside bars if count > 0
    for idx, (val, left_pos) in enumerate(zip(vals, left_vals)):
        if val > 0:
            ax_stack.text(
                left_pos + val / 2,
                idx,
                str(int(val)),
                ha="center",
                va="center",
                color="white" if tier != "Peaceful (None)" else "#1b4f1b",
                fontweight="bold",
                fontsize=8.5
            )
    left_vals += vals

ax_stack.set_title("Violence Severity Across Top 8 Categories\n(Peaceful vs Clashes vs Lethal)", fontsize=13, fontweight="bold", pad=12)
ax_stack.set_xlabel("Number of Protests", fontsize=10)
ax_stack.grid(axis="x", linestyle="--", alpha=0.5)
ax_stack.legend(loc="lower right", frameon=True, fontsize=9.5)

plt.tight_layout()

output_path = viz_dir / "india_protest_categories.png"
plt.savefig(output_path, dpi=300)
print(f"Graph saved: {output_path}")

# Print formatted leaderboard to console BEFORE plt.show()
print("\n" + "=" * 65)
print("PROTEST CATEGORY DISTRIBUTION & VIOLENCE PROFILE (2015–2025)")
print(f"Total Catalogue Events: {total_records}")
print("=" * 65)
cat_table = df["clean_type"].value_counts().reset_index()
cat_table.columns = ["Category", "Events"]
cat_table["Share (%)"] = ((cat_table["Events"] / total_records) * 100).round(1)

for rank, row in cat_table.iterrows():
    print(f"{rank + 1:2d}. {row['Category']:<28} {row['Events']:>3d} events ({row['Share (%)']:>4.1f}%)")
print("=" * 65 + "\n")

plt.show()
