from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent

# Load the original, unchanged dataset
file_path = base / "data" / "raw" / "INDIA" / "catalogue.csv"
if not file_path.exists():
    file_path = Path("data/raw/INDIA/catalogue.csv")
if not file_path.exists():
    file_path = Path("data/raw/catalogue.csv")

df = pd.read_csv(file_path)

# Preserve the original values
df["internet_shutdown_original"] = df["internet_shutdown"]

def classify_shutdown(value):

    # Missing information
    if pd.isna(value):
        return "Unknown"

    value = str(value).strip().lower()

    # Confirmed protest-related shutdowns
    if value.startswith("yes"):
        return "Yes"

    # Explicitly no shutdown reported
    if value == "no":
        return "No shutdown reported"

    if "no (none reported in sources)" in value:
        return "No shutdown reported"

    if "no (not reported in sources consulted)" in value:
        return "No shutdown reported"

    # No reliable information available
    if value.startswith("no record"):
        return "Unknown"

    # SMS/MMS restriction, not an internet shutdown
    if "bulk sms/mms ban" in value:
        return "Other communication restriction"

    # Internet restriction occurred, but not because of protests
    if "not for protests" in value:
        return "Not protest-related"

    # Anything not covered by our rules needs manual inspection
    return "Needs review"


df["internet_shutdown_clean"] = (
    df["internet_shutdown_original"].apply(classify_shutdown)
)

# Display results
print("\nCLEANED CLASSIFICATION:\n")
shutdown_counts = df["internet_shutdown_clean"].value_counts(dropna=False)
print(shutdown_counts)

print("\nRECORDS STILL NEEDING REVIEW:\n")
print(
    df.loc[
        df["internet_shutdown_clean"] == "Needs review",
        ["id", "name", "internet_shutdown_original"]
    ].to_string(index=False)
)

# Save the cleaning demonstration
output_path = base / "data" / "processed" / "india_shutdown_cleaning_demo.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)

print("\nSaved to:", output_path)

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(9, 5))
    bars = ax.bar(shutdown_counts.index, shutdown_counts.values, color="#8856a7")
    ax.set_title("Protest Internet Shutdown Classification", fontsize=13)
    ax.set_ylabel("Count")
    plt.xticks(rotation=20, ha="right")
    ax.grid(axis="y", linestyle="--", alpha=0.6)

    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, height + 1, str(int(height)), ha="center", va="bottom")

    plt.tight_layout()
    chart_path = viz_dir / "internet_shutdown_classification.png"
    plt.savefig(chart_path, dpi=300)
    plt.close()
    print(f"\n[Chart Saved] {chart_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
