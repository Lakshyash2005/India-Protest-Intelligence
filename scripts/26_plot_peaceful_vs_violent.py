from pathlib import Path
import matplotlib.pyplot as plt
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "raw" / "INDIA" / "acled_india_yearly_2016_2026.csv"

# Load dataset dynamically or fallback
if file_path.exists():
    raw_df = pd.read_csv(file_path)
    raw_df["year"] = pd.to_numeric(raw_df["year"], errors="coerce")
    raw_df = raw_df[raw_df["year"].between(2016, 2025)].sort_values("year").copy()
    df = pd.DataFrame({
        "Year": raw_df["year"].astype(int),
        "Peaceful Protests": raw_df["Peaceful protest"],
        "Violent Demonstrations": raw_df["Violent demonstration"]
    })
else:
    data = {
        "Year": [2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025],
        "Peaceful Protests": [8895, 9421, 11930, 15722, 12936, 14265, 14180, 17049, 20049, 18893],
        "Violent Demonstrations": [937, 891, 1274, 1349, 557, 487, 734, 596, 660, 706]
    }
    df = pd.DataFrame(data)

df["Total"] = df["Peaceful Protests"] + df["Violent Demonstrations"]
df["Peaceful_Pct"] = (df["Peaceful Protests"] / df["Total"]) * 100
df["Violent_Pct"] = (df["Violent Demonstrations"] / df["Total"]) * 100

viz_dir = base / "visualizations"
viz_dir.mkdir(parents=True, exist_ok=True)

# 2-Panel Strategic Graphic: Absolute Scale (Left) + Violence Rate Dynamics (Right)
fig, (ax_bar, ax_rate) = plt.subplots(1, 2, figsize=(16, 7.5), gridspec_kw={"width_ratios": [1.1, 1.1]})

years = df["Year"]

# ----------------- Left Panel: Stacked Absolute Counts -----------------
p1 = ax_bar.bar(years, df["Peaceful Protests"], label="Peaceful Protests", color="#31a354", width=0.62, alpha=0.9)
p2 = ax_bar.bar(years, df["Violent Demonstrations"], bottom=df["Peaceful Protests"], label="Violent Demonstrations", color="#de2d26", width=0.62)

ax_bar.set_title("India: Peaceful vs Violent Demonstration Counts\n(Cumulative Annual Breakdown 2016–2025)", fontsize=13, fontweight="bold", pad=12)
ax_bar.set_xlabel("Year", fontsize=10)
ax_bar.set_ylabel("Number of Recorded Demonstrations", fontsize=10)
ax_bar.set_xticks(years)
ax_bar.grid(axis="y", linestyle="--", alpha=0.5)
ax_bar.legend(loc="upper left", frameon=True, fontsize=9.5)

# Add Total labels on top of bars
for x, tot in zip(years, df["Total"]):
    ax_bar.text(x, tot + 350, f"{int(tot):,}", ha="center", va="bottom", fontsize=8.5, fontweight="bold")

ax_bar.set_ylim(0, df["Total"].max() * 1.12)

# ----------------- Right Panel: Violence Rate Collapse -----------------
ax_rate.plot(years, df["Violent_Pct"], color="#de2d26", marker="s", markersize=7, linewidth=2.4, label="Violence Rate (% of Total Demonstrations)")
ax_rate.fill_between(years, df["Violent_Pct"], color="#fee0d2", alpha=0.5)

for x, pct in zip(years, df["Violent_Pct"]):
    ax_rate.text(x, pct + 0.35, f"{pct:.1f}%", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#99000d")

# Annotations for Violence Decline
first_rate = df["Violent_Pct"].iloc[0]
min_rate = df["Violent_Pct"].min()
min_year = df.loc[df["Violent_Pct"].idxmin(), "Year"]

ax_rate.annotate(
    f"Violence Rate Dropped by ~65%\n(From {first_rate:.1f}% in 2016 down to {min_rate:.1f}%)",
    xy=(min_year, min_rate),
    xytext=(-60, 35),
    textcoords="offset points",
    fontsize=9,
    fontweight="bold",
    color="#99000d",
    arrowprops=dict(arrowstyle="->", color="#de2d26", lw=1.5)
)

ax_rate.set_title("Protest Violence Rate Trajectory\n(Percentage of Demonstrations Involving Violence)", fontsize=13, fontweight="bold", pad=12)
ax_rate.set_xlabel("Year", fontsize=10)
ax_rate.set_ylabel("Violence Rate (%)", fontsize=10)
ax_rate.set_xticks(years)
ax_rate.set_ylim(0, max(df["Violent_Pct"]) * 1.45)
ax_rate.grid(True, linestyle="--", alpha=0.5)
ax_rate.legend(loc="upper right", frameon=True, fontsize=9.5)

plt.tight_layout()

output_path = viz_dir / "india_peaceful_vs_violent.png"
plt.savefig(output_path, dpi=300, bbox_inches="tight")
print(f"Graph saved: {output_path}")

# Print structured intelligence table to terminal BEFORE plt.show()
print("\n" + "=" * 75)
print("INDIA DEMONSTRATION INTELLIGENCE: PEACEFUL VS VIOLENT (2016–2025)")
print("=" * 75)
summary_print = df[["Year", "Peaceful Protests", "Violent Demonstrations", "Total"]].copy()
summary_print["Peaceful %"] = df["Peaceful_Pct"].round(1)
summary_print["Violence %"] = df["Violent_Pct"].round(1)
print(summary_print.to_string(index=False))
print("=" * 75)
print(f"CORE INSIGHT: Overall violence rate dropped from {first_rate:.1f}% (2016) to {df['Violent_Pct'].iloc[-1]:.1f}% (2025).")
print("=" * 75 + "\n")

plt.show()
