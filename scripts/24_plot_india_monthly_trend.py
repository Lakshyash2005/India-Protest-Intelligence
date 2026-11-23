from pathlib import Path
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "raw" / "INDIA" / "acled_india_monthly_demonstrations.csv"
if not file_path.exists():
    file_path = Path("data/raw/INDIA/acled_india_monthly_demonstrations.csv")

df = pd.read_csv(file_path)

# Convert dates and sort
df["month"] = pd.to_datetime(df["month"])
df = df.sort_values("month").reset_index(drop=True)

# Calculate 6-month rolling trend
df["rolling_trend"] = df["demonstrations"].rolling(window=6, min_periods=1).mean()

# Peak months
peak_demo = df.loc[df["demonstrations"].idxmax()]
peak_fatal = df.loc[df["fatalities"].idxmax()]

viz_dir = base / "visualizations"
viz_dir.mkdir(parents=True, exist_ok=True)

# 2-Panel Plot: Demonstrations (top) + Fatalities (bottom)
fig, (ax1, ax2) = plt.subplots(
    2, 1, figsize=(14, 8), sharex=True, gridspec_kw={"height_ratios": [2.5, 1]}
)

# ---------------- Panel 1: Demonstrations ----------------
ax1.plot(
    df["month"],
    df["demonstrations"],
    color="#9ecae1",
    linewidth=1.2,
    alpha=0.8,
    label="Monthly Raw Count"
)
ax1.fill_between(
    df["month"],
    df["demonstrations"],
    color="#deebf7",
    alpha=0.5
)
ax1.plot(
    df["month"],
    df["rolling_trend"],
    color="#08519c",
    linewidth=2.5,
    label="6-Month Moving Average"
)

# Annotate Peak Demonstrations
ax1.scatter([peak_demo["month"]], [peak_demo["demonstrations"]], color="#08519c", s=60, zorder=5)
ax1.annotate(
    f"Peak: {int(peak_demo['demonstrations']):,} events\n({peak_demo['month'].strftime('%b %Y')})",
    xy=(peak_demo["month"], peak_demo["demonstrations"]),
    xytext=(15, 10),
    textcoords="offset points",
    fontweight="bold",
    fontsize=9,
    arrowprops=dict(arrowstyle="->", color="#08519c", lw=1.2)
)

# Annotate COVID Lockdown Drop (March-May 2020)
covid_date = pd.Timestamp("2020-04-01")
covid_row = df[df["month"] == covid_date]
if not covid_row.empty:
    covid_val = covid_row["demonstrations"].values[0]
    ax1.scatter([covid_date], [covid_val], color="#e6550d", s=50, zorder=5)
    ax1.annotate(
        f"COVID Lockdown Drop\n({int(covid_val):,} events, Apr 2020)",
        xy=(covid_date, covid_val),
        xytext=(-40, 25),
        textcoords="offset points",
        fontsize=8.5,
        color="#a63603",
        fontweight="bold",
        arrowprops=dict(arrowstyle="->", color="#e6550d", lw=1.2)
    )

ax1.set_title("India Monthly Demonstration & Fatality Trends (ACLED Data)", fontsize=14, fontweight="bold", pad=12)
ax1.set_ylabel("Demonstrations", fontsize=11)
ax1.grid(True, linestyle="--", alpha=0.5)
ax1.legend(loc="upper left", frameon=True, fontsize=9)

# ---------------- Panel 2: Fatalities ----------------
ax2.bar(
    df["month"],
    df["fatalities"],
    width=20,
    color="#cb181d",
    alpha=0.75,
    label="Reported Fatalities"
)

# Annotate Peak Fatalities
if peak_fatal["fatalities"] > 0:
    ax2.annotate(
        f"Peak Fatalities: {int(peak_fatal['fatalities'])} ({peak_fatal['month'].strftime('%b %Y')})",
        xy=(peak_fatal["month"], peak_fatal["fatalities"]),
        xytext=(15, 5),
        textcoords="offset points",
        fontsize=8.5,
        fontweight="bold",
        color="#a50f15",
        arrowprops=dict(arrowstyle="->", color="#cb181d", lw=1)
    )

ax2.set_ylabel("Fatalities", fontsize=11)
ax2.set_xlabel("Year", fontsize=11)
ax2.grid(True, linestyle="--", alpha=0.5)
ax2.legend(loc="upper right", frameon=True, fontsize=9)

# Format X-axis Dates
ax2.xaxis.set_major_locator(mdates.YearLocator())
ax2.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
ax2.xaxis.set_minor_locator(mdates.MonthLocator(bymonth=[4, 7, 10]))
plt.xticks(rotation=0)

plt.tight_layout()

output_path = viz_dir / "india_monthly_trend.png"
plt.savefig(output_path, dpi=300)
print(f"Graph saved: {output_path}")

plt.show()
