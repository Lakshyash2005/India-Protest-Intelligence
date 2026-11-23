from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "raw" / "GLOBAL" / "number_of_demonstration_events_by_country-year_as-of-06Nov2026.xlsx"
if not file_path.exists():
    file_path = Path("data/raw/GLOBAL/number_of_demonstration_events_by_country-year_as-of-06Nov2026.xlsx")

df = pd.read_excel(file_path)

# Filter project period
df = df[df["YEAR"].between(2015, 2025)].copy()

# Global totals by year
world_yearly = df.groupby("YEAR")["EVENTS"].sum().sort_index()

# India totals by year
india_df = df[df["COUNTRY"].str.strip().str.lower() == "india"]
india_yearly = india_df.groupby("YEAR")["EVENTS"].sum().reindex(world_yearly.index, fill_value=0)

# Rest of the world
rest_yearly = world_yearly - india_yearly

# India's annual share of global demonstrations
india_share = (india_yearly / world_yearly) * 100

viz_dir = base / "visualizations"
viz_dir.mkdir(parents=True, exist_ok=True)

# 2-Panel Layout: Stacked Global Volume (Top) + India Global Share (Bottom)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 9), sharex=True, gridspec_kw={"height_ratios": [2.2, 1]})

years = world_yearly.index.astype(int)

# ----------------- Panel 1: Stacked Bar Chart -----------------
p1 = ax1.bar(years, rest_yearly, label="Rest of the World", color="#3182bd", width=0.65, alpha=0.9)
p2 = ax1.bar(years, india_yearly, bottom=rest_yearly, label="India", color="#e6550d", width=0.65)

ax1.set_title("Global Demonstration Trends: India vs Rest of the World (2015–2025)", fontsize=14, fontweight="bold", pad=12)
ax1.set_ylabel("Recorded Demonstration Events", fontsize=11)
ax1.grid(axis="y", linestyle="--", alpha=0.5)
ax1.legend(loc="upper left", frameon=True, fontsize=10)

# Value labels on stacked bars
for year, total, ind in zip(years, world_yearly, india_yearly):
    ax1.text(year, total + (world_yearly.max() * 0.015), f"{int(total):,}", ha="center", va="bottom", fontsize=8.5, fontweight="bold")
    if ind > 0:
        # Show India count inside or above its segment
        ax1.text(year, total - (ind / 2), f"{int(ind):,}", ha="center", va="center", color="white", fontsize=8, fontweight="bold")

ax1.set_ylim(0, world_yearly.max() * 1.12)

# ----------------- Panel 2: India's Share of Global Protests -----------------
ax2.plot(years, india_share, marker="o", color="#e6550d", linewidth=2.5, label="India % of Global Demonstrations")
ax2.fill_between(years, india_share, color="#fee6ce", alpha=0.6)

for x, y in zip(years, india_share):
    ax2.text(x, y + 0.8, f"{y:.1f}%", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#a63603")

ax2.set_title("India's Proportion of Global Demonstration Volume", fontsize=12, fontweight="bold", pad=8)
ax2.set_xlabel("Year", fontsize=11)
ax2.set_ylabel("Share (%)", fontsize=10)
ax2.set_xticks(years)
ax2.set_ylim(0, max(india_share.max() * 1.25, 30))
ax2.grid(True, linestyle="--", alpha=0.5)
ax2.legend(loc="upper left", frameon=True, fontsize=9)

plt.tight_layout()

output_path = viz_dir / "global_yearly_trend.png"
plt.savefig(output_path, dpi=300)
print(f"Graph saved: {output_path}")

# Print formatted summary table to console BEFORE plt.show()
summary_df = pd.DataFrame({
    "World Total": world_yearly,
    "Rest of World": rest_yearly,
    "India": india_yearly,
    "India Share (%)": india_share.round(2)
})
summary_df["YoY World Growth (%)"] = summary_df["World Total"].pct_change().mul(100).round(1)

print("\n" + "=" * 70)
print("ANNUAL GLOBAL & INDIA DEMONSTRATION INTELLIGENCE (2015–2025)")
print("=" * 70)
print(summary_df.to_string())
print("=" * 70 + "\n")

plt.show()
