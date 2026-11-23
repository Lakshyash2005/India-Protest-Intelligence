from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
file_path = base / "data" / "processed" / "india_protests_2015_2025.csv"
if not file_path.exists():
    file_path = Path("data/processed/india_protests_2015_2025.csv")

df = pd.read_csv(file_path)

print("TOTAL RECORDS:", len(df))

# STATE WISE
print("\n1. TOP 15 STATES:")
top_states = df["state"].value_counts().head(15)
print(top_states.to_string())

# PROTEST TYPE
print("\n2. PROTEST TYPES:")
protest_types = df["type"].value_counts(dropna=False)
print(protest_types.to_string())

# DELHI
state_match = df["state"].astype("string").str.contains(
    "Delhi", case=False, na=False
)
district_match = df["city_or_district"].astype("string").str.contains(
    "Delhi", case=False, na=False
)

delhi_df = df[state_match | district_match].copy()

print("\n3. DELHI RECORDS:", len(delhi_df))
print("\nDELHI YEAR WISE RECORDS:")
delhi_years = delhi_df["year"].value_counts().sort_index()
print(delhi_years.to_string())

# VIOLENCE
print("\n4. VIOLENCE FIELD:")
print(df["violence"].value_counts(dropna=False).to_string())

# MISSING VALUES
columns = [
    "start_date", "state", "city_or_district", "type", "violence"
]

print("\n5. MISSING VALUES:")
print(df[columns].isnull().sum().to_string())

# delhi related
print("\n6. DELHI RECORDS DETAILS:")
print(
    delhi_df[
        ["start_date", "name", "state", "city_or_district"]
    ].sort_values("start_date").to_string(index=False)
)

# extract the main violence
df["violence_category"] = (
    df["violence"]
    .astype("string")
    .str.extract(
        r"^\s*(lethal|none|clashes)\b",
        flags=2
    )[0]
    .str.lower()
    .fillna("other / unclassified")
)

print("\n7. CLEAN VIOLENCE CATEGORIES:")
violence_counts = df["violence_category"].value_counts()
print(violence_counts.to_string())

# records related to delhi 
state_text = df["state"].astype("string").str.lower()
location_text = df["city_or_district"].astype("string").str.lower()

delhi_in_state = state_text.str.contains("delhi", na=False)
delhi_in_location = location_text.str.contains("delhi", na=False)

df["delhi_relationship"] = "No Delhi mention"

df.loc[
    delhi_in_state,
    "delhi_relationship"
] = "Delhi listed as primary area"

mutli_state = (
    state_text.str.contains(";", na=False)
    | state_text.str.contains("nationwide|multi-state", na=False)
)

df.loc[
    delhi_in_state & mutli_state,
    "delhi_relationship"
] = "Multi-state / nationwide (delhi included)"

print("\n8. DELHI RELATIONSHIP")
print(df["delhi_relationship"].value_counts().to_string())

output_path = base / "data" / "processed" / "india_protests_analysis_ready_2015_2025.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)
print("\nAnalysis-ready dataset saved:", output_path)

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(2, 2, figsize=(14, 10))

    # Panel 1: Top 10 States
    top_10_states = df["state"].value_counts().head(10)
    axes[0, 0].barh(top_10_states.index[::-1], top_10_states.values[::-1], color="#3182bd")
    axes[0, 0].set_title("Top 10 States by Protest Count (2015–2025)")
    axes[0, 0].set_xlabel("Protest Count")

    # Panel 2: Protest Types
    ptypes = df["type"].value_counts().head(8)
    axes[0, 1].bar(range(len(ptypes)), ptypes.values, color="#e6550d")
    axes[0, 1].set_xticks(range(len(ptypes)))
    axes[0, 1].set_xticklabels(ptypes.index, rotation=35, ha="right")
    axes[0, 1].set_title("Protests by Type")
    axes[0, 1].set_ylabel("Count")

    # Panel 3: Violence Categories
    axes[1, 0].pie(violence_counts.values, labels=violence_counts.index, autopct="%1.1f%%", colors=["#74c476", "#fd8d3c", "#de2d26", "#9e9ac8"])
    axes[1, 0].set_title("Protest Violence Severity")

    # Panel 4: Delhi Yearly Trends
    delhi_counts = delhi_df["year"].value_counts().sort_index()
    axes[1, 1].plot(delhi_counts.index.astype(str), delhi_counts.values, marker="o", color="#756bb1", linewidth=2)
    axes[1, 1].set_title("Delhi-Related Protests Over Time")
    axes[1, 1].set_xlabel("Year")
    axes[1, 1].set_ylabel("Count")
    axes[1, 1].grid(True, linestyle="--", alpha=0.5)

    plt.tight_layout()
    chart_path = viz_dir / "protests_catalogue_analysis.png"
    plt.savefig(chart_path, dpi=300)
    print(f"\n[Chart Saved] {chart_path}")
    plt.show()
    plt.close()
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
