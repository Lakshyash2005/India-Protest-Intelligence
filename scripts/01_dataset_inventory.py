from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
folder = base / "data" / "raw"
if not folder.exists():
    folder = Path("data/raw")

print("\nGLOBAL PROTEST INTELLIGENCE")
print("DATASET INVENTORY & OUTLIER REPORT")
print("=" * 70)

inventory_records = []

for file in sorted(folder.rglob("*")):
    if file.suffix.lower() not in [".csv", ".xlsx"]:
        continue

    try:
        if file.suffix.lower() == ".csv":
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)

        rel_path = file.relative_to(base) if base in file.parents else file
        file_size_kb = round(file.stat().st_size / 1024, 1)

        print(f"\nFILE: {file.name}")
        print(f"  Path: {rel_path}")
        print(f"  Size: {file_size_kb} KB")
        print(f"  Shape: {df.shape[0]:,} rows x {df.shape[1]} columns")
        print(f"  Missing Cells: {df.isnull().sum().sum():,}")

        # Outlier Detection via IQR (1.5 * IQR Rule)
        numeric_cols = df.select_dtypes(include=["number"]).columns
        outlier_lines = []
        total_outliers = 0

        for col in numeric_cols:
            series = df[col].dropna()
            if len(series) < 4:
                continue

            q1 = series.quantile(0.25)
            q3 = series.quantile(0.75)
            iqr = q3 - q1

            if iqr == 0:
                continue

            lower_bound = q1 - 1.5 * iqr
            upper_bound = q3 + 1.5 * iqr

            outliers = series[(series < lower_bound) | (series > upper_bound)]
            if len(outliers) > 0:
                total_outliers += len(outliers)
                pct = round(len(outliers) / len(series) * 100, 1)
                extremes = [round(val, 2) for val in sorted(outliers.unique(), key=lambda x: abs(x - series.median()), reverse=True)[:3]]
                outlier_lines.append(
                    f"    - {col}: {len(outliers)} outliers ({pct}%) | Bounds: [{lower_bound:.2f}, {upper_bound:.2f}] | Extremes: {extremes}"
                )

        if outlier_lines:
            print("  Outliers (IQR 1.5x):")
            for line in outlier_lines:
                print(line)
        else:
            print("  Outliers (IQR 1.5x): None detected")

        inventory_records.append({
            "File": file.stem[:28],
            "Rows": df.shape[0],
            "Columns": df.shape[1],
            "Size_KB": file_size_kb,
            "Missing": df.isnull().sum().sum(),
            "Outliers": total_outliers
        })

    except Exception as e:
        print(f"\nFILE: {file.name}")
        print(f"  Error loading file: {e}")

print("\n" + "=" * 70)
print("INVENTORY COMPLETE")

# Visualization
try:
    import matplotlib.pyplot as plt

    viz_dir = base / "visualizations"
    viz_dir.mkdir(parents=True, exist_ok=True)

    inv_df = pd.DataFrame(inventory_records).sort_values("Rows", ascending=True)
    if not inv_df.empty:
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 7), gridspec_kw={"width_ratios": [1.2, 1]})

        # Panel 1: Record counts across datasets
        bars1 = ax1.barh(inv_df["File"], inv_df["Rows"], color="#2b8cbe", height=0.65)
        ax1.set_title("Row Counts Across Raw Datasets", fontsize=12, fontweight="bold")
        ax1.set_xlabel("Number of Rows (Log Scale)")
        ax1.set_xscale("log")
        ax1.grid(axis="x", linestyle="--", alpha=0.5)

        for bar in bars1:
            w = bar.get_width()
            ax1.text(w * 1.15, bar.get_y() + bar.get_height() / 2, f"{int(w):,}", va="center", fontsize=8)

        # Panel 2: File Size & Missingness
        bars2 = ax2.barh(inv_df["File"], inv_df["Size_KB"], color="#756bb1", height=0.65)
        ax2.set_title("Dataset Disk Size (KB)", fontsize=12, fontweight="bold")
        ax2.set_xlabel("Size (KB)")
        ax2.grid(axis="x", linestyle="--", alpha=0.5)

        for bar in bars2:
            w = bar.get_width()
            ax2.text(w + 2, bar.get_y() + bar.get_height() / 2, f"{w:.1f} KB", va="center", fontsize=8)

        plt.tight_layout()
        out_path = viz_dir / "dataset_inventory_overview.png"
        plt.savefig(out_path, dpi=300)
        plt.close()
        print(f"\n[Chart Saved] {out_path}")
except ImportError:
    print("\n[Notice] Install matplotlib to generate charts: pip install matplotlib")
