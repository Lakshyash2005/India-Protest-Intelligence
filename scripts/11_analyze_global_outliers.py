from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "raw" / "GLOBAL" / "number_of_demonstration_events_by_country-year_as-of-06Nov2026.xlsx"
if not file_path.exists():
    file_path = Path("data/raw/GLOBAL/number_of_demonstration_events_by_country-year_as-of-06Nov2026.xlsx")

df = pd.read_excel(file_path)

df = df[
    (df["YEAR"] >= 2015) & 
    (df["YEAR"] <= 2025)
].copy()

Q1 = df["EVENTS"].quantile(0.25)
Q3 = df["EVENTS"].quantile(0.75)
IQR = Q3 - Q1

lower = Q1 - 1.5 * IQR
upper = Q3 + 1.5 * IQR

df["outlier_status"] = df["EVENTS"].apply(
    lambda x: "Potential outlier"
    if x < lower or x > upper
    else "Within IQR bounds"
)

outliers = df[
    df["outlier_status"] == "Potential outlier"
].copy()

print("\nGLOBAL ACLED OUTLIER ANALYSIS")
print("=" * 55)
print("Project period: 2015-2025")
print("Total records:", len(df))
print("Q1 (25th percentile):", round(Q1, 2))
print("Median (50th percentile):", round(df["EVENTS"].median(), 2))
print("Q3 (75th percentile):", round(Q3, 2))
print("IQR:", round(IQR, 2))
print("Lower bound:", round(lower, 2))
print("Upper bound (Outlier cutoff):", round(upper, 2))
print("Potential outlier records:", len(outliers))

print("\nTOP 15 POTENTIAL OUTLIERS:")
print(
    outliers.sort_values("EVENTS", ascending=False)
    [["COUNTRY", "YEAR", "EVENTS"]]
    .head(15)
    .to_string(index=False)
)

out_dir = base / "data" / "processed"
out_dir.mkdir(parents=True, exist_ok=True)

df.to_csv(out_dir / "global_acled_outlier_analysis_2015_2025.csv", index=False)
outliers.to_csv(out_dir / "global_acled_potential_outliers_2015_2025.csv", index=False)
print("\nReports saved successfully.")

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(10, 5))
    events_within = df[df["EVENTS"] <= upper]["EVENTS"]
    ax.hist(events_within, bins=40, color="#6baed6", edgecolor="#3182bd", alpha=0.85, label="Within IQR Bounds")
    ax.axvline(Q1, color="#238b45", linestyle=":", linewidth=2, label=f"Q1 ({int(Q1)})")
    ax.axvline(df["EVENTS"].median(), color="#08519c", linestyle="-", linewidth=2, label=f"Median ({int(df['EVENTS'].median())})")
    ax.axvline(Q3, color="#756bb1", linestyle="--", linewidth=2, label=f"Q3 ({int(Q3)})")
    ax.axvline(upper, color="#de2d26", linestyle="-.", linewidth=2.2, label=f"1.5×IQR Cutoff ({int(upper)})")

    ax.set_title("Global ACLED Demonstration Events: Distribution & IQR Cutoff", fontsize=13, fontweight="bold")
    ax.set_xlabel("Annual Demonstration Events")
    ax.set_ylabel("Frequency (Country-Years)")
    ax.grid(True, linestyle="--", alpha=0.5)
    ax.legend(loc="upper right", frameon=True, fontsize=9.5)

    plt.tight_layout()
    out_path = viz_dir / "global_acled_iqr_distribution.png"
    plt.savefig(out_path, dpi=300)
    plt.close()
    print(f"\n[Chart Saved] {out_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
