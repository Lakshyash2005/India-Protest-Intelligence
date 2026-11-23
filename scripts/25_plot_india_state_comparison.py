from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "raw" / "INDIA" / "acled_india_states_yearly.csv"
if not file_path.exists():
    file_path = Path("data/raw/INDIA/acled_india_states_yearly.csv")

df = pd.read_csv(file_path)

# Identify state column
state_col = next(
    (col for col in df.columns if col.lower() in ["state", "admin1", "province"]),
    df.columns[0]
)

# Select yearly columns for full historical coverage (2016–2025)
year_cols = sorted([
    col for col in df.columns
    if str(col).isdigit() and 2016 <= int(col) <= 2025
], key=int)

if not year_cols:
    raise ValueError("No valid yearly columns found between 2016 and 2025.")

# Total demonstrations and shares
df["total_demonstrations"] = df[year_cols].sum(axis=1)
national_total = df["total_demonstrations"].sum()
df["national_share"] = (df["total_demonstrations"] / national_total) * 100

# Top 15 states for bar ranking
top15 = df.sort_values("total_demonstrations", ascending=True).tail(15)

# Select top 5 states + explicitly include Delhi in trendlines
top_states_trend = df.sort_values("total_demonstrations", ascending=False).head(5).copy()

if not top_states_trend[state_col].str.lower().eq("delhi").any():
    delhi_row = df[df[state_col].str.lower() == "delhi"]
    if not delhi_row.empty:
        top_states_trend = pd.concat([top_states_trend, delhi_row], ignore_index=True)

viz_dir = base / "visualizations"
viz_dir.mkdir(parents=True, exist_ok=True)

# 2-Panel Layout: Ranking (Left) + Multi-Year Trajectory (Right)
fig, (ax_bar, ax_line) = plt.subplots(1, 2, figsize=(16, 8), gridspec_kw={"width_ratios": [1.1, 1.2]})

# ----------------- Left Panel: Top 15 States Bar Chart -----------------
colors = ["#e6550d" if str(s).strip().lower() == "delhi" else "#2b8cbe" for s in top15[state_col]]
bars = ax_bar.barh(top15[state_col], top15["total_demonstrations"], color=colors, height=0.68)

ax_bar.set_title("Top 15 States by Cumulative Demonstrations\n(2016–2025)", fontsize=13, fontweight="bold", pad=12)
ax_bar.set_xlabel("Recorded Demonstrations", fontsize=10)
ax_bar.grid(axis="x", linestyle="--", alpha=0.5)

# Add exact count & national share labels on bars
for bar, share in zip(bars, top15["national_share"]):
    width = bar.get_width()
    ax_bar.text(
        width + (national_total * 0.003),
        bar.get_y() + bar.get_height() / 2,
        f"{int(width):,} ({share:.1f}%)",
        va="center",
        fontsize=8.5,
        fontweight="bold" if width == top15["total_demonstrations"].max() else "normal"
    )

ax_bar.set_xlim(0, top15["total_demonstrations"].max() * 1.22)

# ----------------- Right Panel: Annual Trajectory (Top Hotspots + Delhi) -----------------
palette = ["#08519c", "#31a354", "#756bb1", "#636363", "#a65628"]
markers = ["o", "s", "^", "D", "v"]

for i, (_, row) in enumerate(top_states_trend.iterrows()):
    years = [int(y) for y in year_cols]
    counts = [row[y] for y in year_cols]
    is_delhi = str(row[state_col]).strip().lower() == "delhi"

    if is_delhi:
        line_color = "#e6550d"
        line_style = "--"
        line_width = 3.0
        marker = "*"
        markersize = 10
        label = "Delhi (National Capital)"
    else:
        line_color = palette[i % len(palette)]
        line_style = "-"
        line_width = 2.0
        marker = markers[i % len(markers)]
        markersize = 6
        label = row[state_col]

    ax_line.plot(
        years,
        counts,
        label=label,
        color=line_color,
        linestyle=line_style,
        marker=marker,
        linewidth=line_width,
        markersize=markersize,
        zorder=5 if is_delhi else 3
    )

ax_line.set_title("Annual Trajectory: Top Hotspot States vs Delhi\n(Year-by-Year Trend 2016–2025)", fontsize=13, fontweight="bold", pad=12)
ax_line.set_xlabel("Year", fontsize=10)
ax_line.set_ylabel("Annual Demonstration Events", fontsize=10)
ax_line.set_xticks([int(y) for y in year_cols])
ax_line.grid(True, linestyle="--", alpha=0.5)
ax_line.legend(loc="upper left", frameon=True, fontsize=9)

plt.tight_layout()

output_path = viz_dir / "india_state_comparison.png"
plt.savefig(output_path, dpi=300)
print(f"Graph saved: {output_path}")

# Print summary table to console BEFORE plt.show()
ranked_df = df.sort_values("total_demonstrations", ascending=False).reset_index(drop=True)

print("\n" + "=" * 60)
print("TOP 10 REGIONS BY DEMONSTRATION EVENTS (2016–2025)")
print("=" * 60)
for rank, row in ranked_df.head(10).iterrows():
    print(f"{rank + 1:2d}. {row[state_col]:<30} {int(row['total_demonstrations']):>8,} events ({row['national_share']:>5.1f}%)")

# Find and print Delhi's exact national standing
delhi_match = ranked_df[ranked_df[state_col].str.lower() == "delhi"]
if not delhi_match.empty:
    delhi_idx = delhi_match.index[0]
    delhi_row = delhi_match.iloc[0]
    print("-" * 60)
    print(f"Rank #{delhi_idx + 1:2d}: {delhi_row[state_col]:<26} {int(delhi_row['total_demonstrations']):>8,} events ({delhi_row['national_share']:>5.1f}%)")
print("=" * 60 + "\n")

plt.show()
