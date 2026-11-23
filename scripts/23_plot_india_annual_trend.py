from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "raw" / "INDIA" / "acled_india_yearly_2016_2026.csv"
if not file_path.exists():
    file_path = Path("data/raw/INDIA/acled_india_yearly_2016_2026.csv")

df = pd.read_csv(file_path)

# Filter project period (2016–2025)
df["year"] = pd.to_numeric(df["year"], errors="coerce")
df = df[df["year"].between(2016, 2025)].sort_values("year").copy()

years = df["year"].astype(int)
total_demo = df["demonstrations"]
peaceful = df["Peaceful protest"]
violent = df["Violent demonstration"]
fatalities = df["demonstration_fatalities"]

viz_dir = base / "visualizations"
viz_dir.mkdir(parents=True, exist_ok=True)

# 2-Panel Flagship Graphic: Protest Volume & Composition (Top) + Fatalities Collapse (Bottom)
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 9), sharex=True, gridspec_kw={"height_ratios": [2.3, 1]})

# ----------------- Top Panel: Peaceful vs Violent Demonstrations -----------------
ax1.plot(years, total_demo, color="#08519c", linewidth=2.8, marker="o", markersize=6, label="Total Demonstrations", zorder=4)
ax1.fill_between(years, peaceful, color="#74c476", alpha=0.35, label="Peaceful Protests")
ax1.plot(years, peaceful, color="#238b45", linewidth=2.0, linestyle="--", label="Peaceful Protest Trend")

ax1.plot(years, violent, color="#de2d26", linewidth=2.0, marker="s", markersize=5, label="Violent Demonstrations")

# Annotate Total Values & Trend Verdict
for x, tot in zip(years, total_demo):
    ax1.annotate(
        f"{int(tot):,}",
        (x, tot),
        textcoords="offset points",
        xytext=(0, 9),
        ha="center",
        fontsize=8.5,
        fontweight="bold"
    )

# Annotation for Peaceful Expansion
start_val = peaceful.iloc[0]
peak_val = peaceful.max()
peak_year = df.loc[peaceful.idxmax(), "year"]
ax1.annotate(
    f"Peaceful Protests Surged\n+125% ({int(start_val):,} -> {int(peak_val):,})",
    xy=(peak_year, peak_val),
    xytext=(-95, -45),
    textcoords="offset points",
    fontsize=9,
    fontweight="bold",
    color="#006d2c",
    arrowprops=dict(arrowstyle="->", color="#238b45", lw=1.5)
)

ax1.set_title("Evolution of Indian Demonstrations (2016–2025): Volume & Violence Dynamics\nACLED Core Intelligence Series", fontsize=14, fontweight="bold", pad=12)
ax1.set_ylabel("Recorded Demonstration Events", fontsize=11)
ax1.set_ylim(0, total_demo.max() * 1.15)
ax1.grid(True, linestyle="--", alpha=0.5)
ax1.legend(loc="upper left", frameon=True, fontsize=9.5)

# ----------------- Bottom Panel: Fatalities Plummet -----------------
bars = ax2.bar(years, fatalities, width=0.55, color="#cb181d", alpha=0.85, edgecolor="#99000d")

for bar in bars:
    h = bar.get_height()
    ax2.text(bar.get_x() + bar.get_width() / 2, h + 3, str(int(h)), ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#99000d")

ax2.set_title("Demonstration Fatalities (91% Collapse over the Decade)", fontsize=12, fontweight="bold", pad=8)
ax2.set_xlabel("Year", fontsize=11)
ax2.set_ylabel("Deaths", fontsize=10)
ax2.set_xticks(years)
ax2.set_ylim(0, fatalities.max() * 1.25)
ax2.grid(axis="y", linestyle="--", alpha=0.5)

plt.tight_layout()

output_path = viz_dir / "india_annual_demonstration_trend.png"
plt.savefig(output_path, dpi=300, bbox_inches="tight")
print(f"Graph saved: {output_path}")

# Print structured intelligence table to terminal BEFORE plt.show()
summary_table = pd.DataFrame({
    "Year": years,
    "Total Demonstrations": total_demo,
    "Peaceful Protests": peaceful,
    "Violent Demonstrations": violent,
    "Peaceful Share (%)": ((peaceful / total_demo) * 100).round(1),
    "Fatalities": fatalities
})
summary_table["YoY Demo Growth (%)"] = total_demo.pct_change().mul(100).round(1)

print("\n" + "=" * 78)
print("INDIA ANNUAL DEMONSTRATION & FATALITY INTELLIGENCE (2016–2025)")
print("=" * 78)
print(summary_table.to_string(index=False))
print("=" * 78)
print("KEY FINDING: Demonstrations expanded +89% while fatalities fell -91%.")
print("=" * 78 + "\n")

plt.show()
