from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "processed" / "india_protests_2015_2025.csv"

# Category-to-theme mapping
theme_mapping = {
    "communal": ("Identity & Social Conflict", "Communal"),
    "caste": ("Identity & Social Conflict", "Caste Mobilization"),
    "regional-separatist": ("Identity & Social Conflict", "Regional / Separatist"),
    "students-jobs-exams": ("Governance & Civic Rights", "Students / Jobs / Exams"),
    "environment-land": ("Governance & Civic Rights", "Environment & Land"),
    "women-safety": ("Governance & Civic Rights", "Women's Safety & Rights"),
    "political-party": ("Governance & Civic Rights", "Party / Political"),
    "anti-corruption": ("Governance & Civic Rights", "Anti-Corruption"),
    "labour": ("Economy & Livelihood", "Labour & Workers"),
    "farmers": ("Economy & Livelihood", "Farmers & Agrarian"),
    "prices-economic": ("Economy & Livelihood", "Prices & Economic"),
    "other": ("Other Specific Issues", "Other Issues")
}

# Load dataset dynamically or fallback
if file_path.exists():
    df = pd.read_csv(file_path)
    df["Macro_Theme"] = df["type"].map(lambda t: theme_mapping.get(str(t).strip().lower(), ("Other Specific Issues", "Other"))[0])
    df["Category_Clean"] = df["type"].map(lambda t: theme_mapping.get(str(t).strip().lower(), ("Other Specific Issues", "Other"))[1])
    years = sorted(df["year"].dropna().unique().astype(int))
else:
    # Fallback to curated summary
    data = [
        {"year": 2015, "Macro_Theme": "Identity & Social Conflict"},
        {"year": 2020, "Macro_Theme": "Economy & Livelihood"}
    ]
    df = pd.DataFrame(data)
    years = list(range(2015, 2026))

# Theme colors and display order
theme_colors = {
    "Identity & Social Conflict": "#de2d26",
    "Governance & Civic Rights": "#3182bd",
    "Economy & Livelihood": "#31a354",
    "Other Specific Issues": "#756bb1"
}

order = [
    "Other Specific Issues",
    "Economy & Livelihood",
    "Governance & Civic Rights",
    "Identity & Social Conflict"
]

# Calculate totals
theme_counts = df["Macro_Theme"].value_counts().reindex(order).fillna(0)
total_records = len(df)
theme_percentages = (theme_counts / total_records) * 100

# Sub-category details for annotations
subcat_details = {}
for theme in order:
    sub = df[df["Macro_Theme"] == theme]["Category_Clean"].value_counts()
    items = [f"{k} ({v})" for k, v in sub.items()]
    subcat_details[theme] = ", ".join(items)

viz_dir = base / "visualizations"
viz_dir.mkdir(parents=True, exist_ok=True)

# 2-Panel Layout: Structural Distribution (Left) + Yearly Evolution (Right)
fig, (ax_bar, ax_line) = plt.subplots(1, 2, figsize=(16, 7.5), gridspec_kw={"width_ratios": [1.1, 1.2]})

# ----------------- Left Panel: Horizontal Theme Bars -----------------
bar_colors = [theme_colors[t] for t in order]
bars = ax_bar.barh(order, theme_counts.values, color=bar_colors, height=0.6, alpha=0.9, edgecolor="none")

ax_bar.set_title("Protest Distribution by Macro Theme\n(Curated Indian Catalogue 2015–2025, N=135)", fontsize=13, fontweight="bold", pad=12)
ax_bar.set_xlabel("Number of Catalogue Records", fontsize=10)
ax_bar.grid(axis="x", linestyle="--", alpha=0.5)

for bar, pct, theme in zip(bars, theme_percentages, order):
    width = bar.get_width()
    ax_bar.text(
        width + 0.8,
        bar.get_y() + bar.get_height() / 2,
        f"{int(width)} ({pct:.1f}%)",
        va="center",
        fontsize=9,
        fontweight="bold"
    )

ax_bar.set_xlim(0, max(theme_counts.values) * 1.25)

# Annotate constituent categories below each bar
for idx, theme in enumerate(order):
    subs = subcat_details[theme]
    ax_bar.text(
        0.5,
        idx - 0.28,
        f"Includes: {subs}",
        fontsize=7.5,
        color="#4a4a4a",
        style="italic"
    )

# ----------------- Right Panel: Multi-Year Trajectory (2015–2025) -----------------
theme_yearly = df.groupby(["year", "Macro_Theme"]).size().unstack(fill_value=0).reindex(columns=order, fill_value=0)
theme_yearly = theme_yearly.reindex(years, fill_value=0)

markers = {"Identity & Social Conflict": "o", "Governance & Civic Rights": "s", "Economy & Livelihood": "^", "Other Specific Issues": "D"}

for theme in reversed(order):
    ax_line.plot(
        theme_yearly.index,
        theme_yearly[theme],
        label=theme,
        color=theme_colors[theme],
        marker=markers[theme],
        linewidth=2.2,
        markersize=6.5
    )

ax_line.set_title("Macro Theme Trajectory Over Time\n(Annual Shift in Protest Focus 2015–2025)", fontsize=13, fontweight="bold", pad=12)
ax_line.set_xlabel("Year", fontsize=10)
ax_line.set_ylabel("Protests Documented per Year", fontsize=10)
ax_line.set_xticks(years)
ax_line.grid(True, linestyle="--", alpha=0.5)
ax_line.legend(loc="upper left", frameon=True, fontsize=9)

plt.tight_layout()

output_path = viz_dir / "india_macro_theme_distribution.png"
plt.savefig(output_path, dpi=300, bbox_inches="tight")
print(f"Graph saved: {output_path}")

# Print structured summary to terminal BEFORE plt.show()
print("\n" + "=" * 70)
print(f"INDIA PROTEST MACRO THEME INTELLIGENCE (TOTAL N={total_records})")
print("=" * 70)
for theme in reversed(order):
    cnt = int(theme_counts[theme])
    pct = theme_percentages[theme]
    subs = subcat_details[theme]
    print(f"• {theme:<28} : {cnt:>2d} records ({pct:>5.1f}%)")
    print(f"  Constituents: {subs}\n")
print("=" * 70 + "\n")

plt.show()
