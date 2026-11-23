"""
Master Exploratory Data Analysis (EDA) Script: India Protest Intelligence
Synthesizes findings across ACLED, NCRB, SFLC Shutdowns, and the Curated Catalogue.
"""

from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

base = Path(__file__).resolve().parent.parent

# Output directory for charts
viz_dir = base / "visualizations"
viz_dir.mkdir(parents=True, exist_ok=True)

print("=" * 80)
print("       INDIA PROTEST INTELLIGENCE: MASTER EXPLORATORY DATA ANALYSIS (EDA)")
print("=" * 80)

# ---------------------------------------------------------
# 1. Load Data
# ---------------------------------------------------------
path_acled_yearly = base / "data" / "raw" / "INDIA" / "acled_india_yearly_2016_2026.csv"
path_acled_monthly = base / "data" / "raw" / "INDIA" / "acled_india_monthly_demonstrations.csv"
path_acled_states = base / "data" / "raw" / "INDIA" / "acled_india_states_yearly.csv"
path_catalogue = base / "data" / "processed" / "india_protests_analysis_ready_2015_2025.csv"
if not path_catalogue.exists():
    path_catalogue = base / "data" / "processed" / "india_protests_2015_2025.csv"

df_yearly = pd.read_csv(path_acled_yearly)
df_monthly = pd.read_csv(path_acled_monthly)
df_states = pd.read_csv(path_acled_states)
df_cat = pd.read_csv(path_catalogue)

# ---------------------------------------------------------
# 2. Key Statistical Summaries
# ---------------------------------------------------------
print("\n[EDA SECTION 1] DATASET VOLUMES & TEMPORAL SPAN")
print(f"• ACLED Yearly Coverage: {df_yearly['year'].min()} to {df_yearly['year'].max()} ({len(df_yearly)} annual records)")
print(f"• ACLED Monthly Coverage: {df_monthly['month'].min()} to {df_monthly['month'].max()} ({len(df_monthly)} months)")
print(f"• ACLED States Covered: {len(df_states)} states/UTs")
print(f"• Curated Catalogue: {len(df_cat)} nationally significant protests (2015-2025)")

# Filter 2016-2025 for consistent decade comparisons
df_decade = df_yearly[df_yearly["year"].between(2016, 2025)].sort_values("year")

demo_start = df_decade["demonstrations"].iloc[0]
demo_end = df_decade["demonstrations"].iloc[-1]
peace_start = df_decade["Peaceful protest"].iloc[0]
peace_end = df_decade["Peaceful protest"].iloc[-1]
fatal_start = df_decade["demonstration_fatalities"].iloc[0]
fatal_end = df_decade["demonstration_fatalities"].iloc[-1]

print("\n[EDA SECTION 2] DECADE PROTEST & FATALITY TRANSFORMATION (2016 -> 2025)")
print(f"• Total Demonstrations : {demo_start:,} -> {demo_end:,} ({(demo_end-demo_start)/demo_start*100:+.1f}%)")
print(f"• Peaceful Protests    : {peace_start:,} -> {peace_end:,} ({(peace_end-peace_start)/peace_start*100:+.1f}%)")
print(f"• Fatalities           : {fatal_start:,} -> {fatal_end:,} ({(fatal_end-fatal_start)/fatal_start*100:+.1f}%)")

# ---------------------------------------------------------
# 3. Master 4-Panel Executive Dashboard Plot
# ---------------------------------------------------------
try:
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    plt.suptitle("India Protest Intelligence: Master Exploratory Data Analysis (EDA)", fontsize=16, fontweight="bold", y=0.98)

    # Panel A: Peaceful vs Violent Demonstrations (Stacked Trend)
    years = df_decade["year"].astype(int)
    axes[0, 0].bar(years, df_decade["Peaceful protest"], label="Peaceful", color="#31a354", width=0.6, alpha=0.9)
    axes[0, 0].bar(years, df_decade["Violent demonstration"], bottom=df_decade["Peaceful protest"], label="Violent", color="#de2d26", width=0.6)
    axes[0, 0].plot(years, df_decade["demonstrations"], color="#08519c", marker="o", linewidth=2.2, label="Total Demonstrations")
    axes[0, 0].set_title("A. Annual Demonstration Volume & Peacefulness (2016–2025)", fontsize=12, fontweight="bold")
    axes[0, 0].set_ylabel("Demonstrations")
    axes[0, 0].grid(axis="y", linestyle="--", alpha=0.5)
    axes[0, 0].legend(loc="upper left", fontsize=9)

    for x, y in zip(years, df_decade["demonstrations"]):
        axes[0, 0].text(x, y + 400, f"{int(y):,}", ha="center", fontsize=8, fontweight="bold")

    # Panel B: Fatalities Collapse
    axes[0, 1].bar(years, df_decade["demonstration_fatalities"], color="#cb181d", width=0.55, alpha=0.85, edgecolor="#99000d")
    axes[0, 1].set_title("B. Demonstration Fatalities (91% Collapse over Decade)", fontsize=12, fontweight="bold")
    axes[0, 1].set_ylabel("Reported Deaths")
    axes[0, 1].grid(axis="y", linestyle="--", alpha=0.5)

    for x, y in zip(years, df_decade["demonstration_fatalities"]):
        axes[0, 1].text(x, y + 3, str(int(y)), ha="center", fontsize=8.5, fontweight="bold", color="#99000d")

    # Panel C: Top 10 States Cumulative Activity
    year_cols = [c for c in df_states.columns if c.isdigit() and 2016 <= int(c) <= 2025]
    df_states["Total"] = df_states[year_cols].sum(axis=1)
    top10_states = df_states.sort_values("Total", ascending=True).tail(10)
    state_col = "admin1"

    colors_state = ["#e6550d" if s == "Delhi" else "#2b8cbe" for s in top10_states[state_col]]
    axes[1, 0].barh(top10_states[state_col], top10_states["Total"], color=colors_state, height=0.65)
    axes[1, 0].set_title("C. Top 10 States by Demonstrations (2016–2025)", fontsize=12, fontweight="bold")
    axes[1, 0].set_xlabel("Recorded Demonstrations")
    axes[1, 0].grid(axis="x", linestyle="--", alpha=0.5)

    for idx, (val, name) in enumerate(zip(top10_states["Total"], top10_states[state_col])):
        axes[1, 0].text(val + 300, idx, f"{int(val):,}", va="center", fontsize=8.5, fontweight="bold" if name == "Delhi" else "normal")

    # Panel D: Curated Protest Categories
    cat_counts = df_cat["type"].value_counts().head(8).sort_values(ascending=True)
    axes[1, 1].barh(cat_counts.index, cat_counts.values, color="#756bb1", height=0.65)
    axes[1, 1].set_title("D. Curated Catalogue: Top 8 Protest Issues (N=135)", fontsize=12, fontweight="bold")
    axes[1, 1].set_xlabel("Major Protest Events")
    axes[1, 1].grid(axis="x", linestyle="--", alpha=0.5)

    for idx, val in enumerate(cat_counts.values):
        pct = (val / len(df_cat)) * 100
        axes[1, 1].text(val + 0.3, idx, f"{val} ({pct:.1f}%)", va="center", fontsize=8.5, fontweight="bold")

    plt.tight_layout(rect=[0, 0, 1, 0.96])
    out_master = viz_dir / "master_eda_dashboard.png"
    plt.savefig(out_master, dpi=300)
    plt.close()
    print(f"\n[Master EDA Chart Saved] {out_master}")
except ImportError:
    print("\n[Notice] Install matplotlib: pip install matplotlib")

print("\n" + "=" * 80)
print("MASTER EDA COMPLETE")
print("=" * 80)
