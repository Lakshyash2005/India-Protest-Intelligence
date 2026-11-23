from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "processed" / "india_protests_2015_2025.csv"

# Load dynamically from dataset if available, fallback to dictionary
if file_path.exists():
    df_raw = pd.read_csv(file_path)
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
    cleaned_series = df_raw["type"].fillna("Other Specific Issues").apply(lambda x: label_map.get(str(x).strip().lower(), str(x).title()))
    counts = cleaned_series.value_counts().reset_index()
    counts.columns = ["Category", "Events"]
    df = counts
else:
    data = {
        "Category": [
            "Communal",
            "Students / Jobs / Exams",
            "Caste Mobilization",
            "Labour & Workers",
            "Other Specific Issues",
            "Regional / Separatist",
            "Farmers & Agrarian",
            "Environment & Land",
            "Women's Safety & Rights",
            "Party / Political",
            "Prices & Economic",
            "Anti-Corruption"
        ],
        "Events": [20, 18, 16, 16, 13, 11, 11, 10, 9, 7, 3, 1]
    }
    df = pd.DataFrame(data)

# Macro-theme mapping for strategic insight
theme_map = {
    "Communal": "Identity & Social Conflict",
    "Caste Mobilization": "Identity & Social Conflict",
    "Regional / Separatist": "Identity & Social Conflict",
    "Labour & Workers": "Economy & Livelihood",
    "Farmers & Agrarian": "Economy & Livelihood",
    "Prices & Economic": "Economy & Livelihood",
    "Students / Jobs / Exams": "Governance & Civic Rights",
    "Environment & Land": "Governance & Civic Rights",
    "Women's Safety & Rights": "Governance & Civic Rights",
    "Party / Political": "Governance & Civic Rights",
    "Anti-Corruption": "Governance & Civic Rights",
    "Other Specific Issues": "Other Specific Issues"
}

df["Macro_Theme"] = df["Category"].map(theme_map).fillna("Other Specific Issues")
total = df["Events"].sum()
df["Percentage"] = (df["Events"] / total) * 100

# Theme palette
theme_colors = {
    "Identity & Social Conflict": "#de2d26",
    "Governance & Civic Rights": "#3182bd",
    "Economy & Livelihood": "#31a354",
    "Other Specific Issues": "#756bb1"
}

df["Color"] = df["Macro_Theme"].map(theme_colors)

# Sort ascending for horizontal bar chart
df_sorted = df.sort_values("Events", ascending=True).reset_index(drop=True)

# Macro theme totals for Donut Chart
theme_totals = df.groupby("Macro_Theme")["Events"].sum().loc[[
    "Identity & Social Conflict",
    "Governance & Civic Rights",
    "Economy & Livelihood",
    "Other Specific Issues"
]]

viz_dir = base / "visualizations"
viz_dir.mkdir(parents=True, exist_ok=True)

# 2-Panel Layout: Granular Categories (Left) + Macro Thematic Share (Right)
fig, (ax_bar, ax_donut) = plt.subplots(1, 2, figsize=(16, 8), gridspec_kw={"width_ratios": [1.3, 0.9]})

# ----------------- Left Panel: Horizontal Bar Chart -----------------
bars = ax_bar.barh(df_sorted["Category"], df_sorted["Events"], color=df_sorted["Color"], height=0.68, edgecolor="none", alpha=0.9)

ax_bar.set_title("India Protest Category Breakdown (2015–2025)\nColor-Coded by Macro Thematic Domain", fontsize=13, fontweight="bold", pad=12)
ax_bar.set_xlabel("Number of Catalogue Records (N=135)", fontsize=10)
ax_bar.grid(axis="x", linestyle="--", alpha=0.5)

for bar, pct in zip(bars, df_sorted["Percentage"]):
    width = bar.get_width()
    ax_bar.text(
        width + 0.35,
        bar.get_y() + bar.get_height() / 2,
        f"{int(width)} ({pct:.1f}%)",
        va="center",
        fontsize=8.5,
        fontweight="bold"
    )

ax_bar.set_xlim(0, df["Events"].max() * 1.25)

# Custom legend for Left Panel themes
from matplotlib.patches import Patch
theme_legend = [
    Patch(facecolor=color, label=theme)
    for theme, color in theme_colors.items()
]
ax_bar.legend(handles=theme_legend, loc="lower right", fontsize=9, frameon=True)

# ----------------- Right Panel: Macro Theme Donut Chart -----------------
donut_colors = [theme_colors[t] for t in theme_totals.index]
wedges, texts, autotexts = ax_donut.pie(
    theme_totals.values,
    labels=theme_totals.index,
    colors=donut_colors,
    autopct="%1.1f%%",
    pctdistance=0.75,
    startangle=140,
    wedgeprops=dict(width=0.45, edgecolor="white", linewidth=2)
)

for autotext in autotexts:
    autotext.set_color("white")
    autotext.set_fontweight("bold")
    autotext.set_fontsize(9.5)

for text in texts:
    text.set_fontsize(9)

ax_donut.set_title("Macro Thematic Distribution\n(4 Core Motivations)", fontsize=13, fontweight="bold", pad=12)

plt.tight_layout()

output_path = viz_dir / "india_protest_category_distribution.png"
plt.savefig(output_path, dpi=300, bbox_inches="tight")
print(f"Graph saved: {output_path}")

# Print formatted summary table to console BEFORE plt.show()
print("\n" + "=" * 70)
print(f"INDIA PROTEST INTELLIGENCE: CATEGORY & THEMATIC AUDIT (TOTAL N={total})")
print("=" * 70)
print("1. MACRO THEME CONCENTRATION:")
for theme, evts in theme_totals.items():
    print(f"   - {theme:<30} {evts:>3d} records ({evts/total*100:>5.1f}%)")

print("\n2. DETAILED 12-CATEGORY LEADERBOARD:")
for rank, row in df.sort_values("Events", ascending=False).reset_index(drop=True).iterrows():
    print(f"   {rank+1:2d}. {row['Category']:<28} [{row['Macro_Theme']:<26}] {row['Events']:>3d} ({row['Percentage']:>4.1f}%)")
print("=" * 70 + "\n")

plt.show()
