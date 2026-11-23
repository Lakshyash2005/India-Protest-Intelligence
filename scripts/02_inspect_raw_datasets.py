from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
data_folder = base / "data" / "raw"
if not data_folder.exists():
    data_folder = Path("data/raw")

csv_files = sorted(list(data_folder.rglob("*.csv")))
print("TOTAL CSV FILES FOUND:", len(csv_files))

summary_data = []

# Inspect each dataset
for file in csv_files:
    print("\n" + "=" * 60)
    print("FILE:", file.name)

    try:
        df = pd.read_csv(file)
        rows, cols = df.shape
        missing = int(df.isnull().sum().sum())
        duplicates = int(df.duplicated().sum())

        print("Rows and Columns:", df.shape)
        print("Column Names:", df.columns.tolist()[:8], ("..." if cols > 8 else ""))
        print("Missing Cells:", missing)
        print("Duplicate Rows:", duplicates)

        summary_data.append({
            "File": file.name.replace(".csv", "")[:25],
            "Rows": rows,
            "Columns": cols,
            "Missing": missing,
            "Duplicates": duplicates
        })

    except Exception as e:
        print("ERROR:", e)

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    sum_df = pd.DataFrame(summary_data).sort_values("Rows", ascending=True)
    if not sum_df.empty:
        fig, ax = plt.subplots(figsize=(12, 6))
        bars = ax.barh(sum_df["File"], sum_df["Rows"], color="#3182bd", height=0.6)
        ax.set_title("Raw CSV Datasets: Record Volumes Overview", fontsize=13, fontweight="bold")
        ax.set_xlabel("Number of Rows (Log Scale)")
        ax.set_xscale("log")
        ax.grid(axis="x", linestyle="--", alpha=0.5)

        for bar in bars:
            w = bar.get_width()
            ax.text(w * 1.15, bar.get_y() + bar.get_height() / 2, f"{int(w):,}", va="center", fontsize=8.5)

        plt.tight_layout()
        out_path = viz_dir / "raw_datasets_summary.png"
        plt.savefig(out_path, dpi=300)
        plt.close()
        print(f"\n[Chart Saved] {out_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
