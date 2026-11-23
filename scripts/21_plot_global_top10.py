from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "raw" / "GLOBAL" / "number_of_demonstration_events_by_country-year_as-of-06Nov2026.xlsx"
if not file_path.exists():
    file_path = Path("data/raw/GLOBAL/number_of_demonstration_events_by_country-year_as-of-06Nov2026.xlsx")

df = pd.read_excel(file_path)

# Project period
df = df[df["YEAR"].between(2015, 2025)].copy()

# Country totals & global shares
country_totals = df.groupby("COUNTRY")["EVENTS"].sum().reset_index()
global_total = country_totals["EVENTS"].sum()
country_totals["global_share"] = (country_totals["EVENTS"] / global_total) * 100

# Top 10 countries ranked
top10 = country_totals.sort_values("EVENTS", ascending=False).head(10).reset_index(drop=True)
top10_plot = top10.sort_values("EVENTS", ascending=True)

# Top 5 countries for yearly trajectories
top5_names = top10.head(5)["COUNTRY"].tolist()
top5_yearly = df[df["COUNTRY"].isin(top5_names)].copy()

viz_dir = base / "visualizations"
viz_dir.mkdir(parents=True, exist_ok=True)

# 2-Panel Layout: Ranking (Left) + Multi-Year Evolution (Right)
fig, (ax_bar, ax_line) = plt.subplots(1, 2, figsize=(16, 8), gridspec_kw={"width_ratios": [1.1, 1.2]})

# ----------------- Left Panel: Top 10 Countries Bar Chart -----------------
colors = ["#e6550d" if c == "India" else "#2b8cbe" for c in top10_plot["COUNTRY"]]
bars = ax_bar.barh(top10_plot["COUNTRY"], top10_plot["EVENTS"], color=colors, height=0.68)

ax_bar.set_title("Top 10 Countries by Total Demonstration Events\n(2015–2025 Cumulative)", fontsize=13, fontweight="bold", pad=12)
ax_bar.set_xlabel("Recorded Demonstration Events", fontsize=10)
ax_bar.grid(axis="x", linestyle="--", alpha=0.5)

# Value labels on bars
for bar, share in zip(bars, top10_plot["global_share"]):
    width = bar.get_width()
    ax_bar.text(
        width + (global_total * 0.003),
        bar.get_y() + bar.get_height() / 2,
        f"{int(width):,} ({share:.1f}%)",
        va="center",
        fontsize=8.5,
        fontweight="bold" if width == top10_plot["EVENTS"].max() else "normal"
    )

ax_bar.set_xlim(0, top10_plot["EVENTS"].max() * 1.25)

# ----------------- Right Panel: Annual Trajectory (Top 5 Countries) -----------------
palette = ["#e6550d", "#08519c", "#31a354", "#756bb1", "#636363"]
markers = ["*", "o", "s", "^", "D"]

for i, country in enumerate(top5_names):
    c_data = top5_yearly[top5_yearly["COUNTRY"] == country].sort_values("YEAR")
    is_india = (country == "India")

    ax_line.plot(
        c_data["YEAR"],
        c_data["EVENTS"],
        label=f"{country} (Leader)" if is_india else country,
        color="#e6550d" if is_india else palette[i % len(palette)],
        linestyle="--" if is_india else "-",
        marker="*" if is_india else markers[i % len(markers)],
        linewidth=3.0 if is_india else 2.0,
        markersize=10 if is_india else 6,
        zorder=5 if is_india else 3
    )

ax_line.set_title("Annual Demonstration Trajectory: Top 5 Global Hotspots\n(Year-by-Year Trend 2015–2025)", fontsize=13, fontweight="bold", pad=12)
ax_line.set_xlabel("Year", fontsize=10)
ax_line.set_ylabel("Annual Demonstration Events", fontsize=10)
ax_line.set_xticks(sorted(df["YEAR"].unique()))
ax_line.grid(True, linestyle="--", alpha=0.5)
ax_line.legend(loc="upper left", frameon=True, fontsize=9)

plt.tight_layout()

output_path = viz_dir / "global_top10_countries.png"
plt.savefig(output_path, dpi=300)
print(f"Graph saved: {output_path}")

# Print formatted leaderboard to console BEFORE plt.show()
print("\n" + "=" * 65)
print("GLOBAL TOP 10 COUNTRIES BY DEMONSTRATION EVENTS (2015–2025)")
print(f"Global Recorded Total: {int(global_total):,} events")
print("=" * 65)
for rank, row in top10.iterrows():
    marker = ">>> " if row["COUNTRY"] == "India" else "    "
    print(f"{marker}{rank + 1:2d}. {row['COUNTRY']:<25} {int(row['EVENTS']):>9,} events ({row['global_share']:>5.1f}% of world)")
print("=" * 65 + "\n")

plt.show()
