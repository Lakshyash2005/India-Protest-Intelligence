# India Protest Intelligence

Research and data repository tracking protests, rioting cases, internet shutdowns, labour disputes, communal incidents, and election cycles across India (2000–2026).

---

## Directory Structure

```text
India-Protest-Intelligence/
│
├── data/
│   ├── raw/
│   │   ├── GLOBAL/               # ACLED global comparative demonstration data
│   │   │   └── number_of_demonstration_events_by_country-year_as-of-06Nov2026.xlsx
│   │   │
│   │   └── INDIA/                # Primary India records across official & academic trackers
│   │       ├── catalogue.csv
│   │       ├── acled_india_yearly_2016_2026.csv
│   │       ├── acled_india_monthly_demonstrations.csv
│   │       ├── acled_india_states_yearly.csv
│   │       ├── ncrb_riots_india_1953_2024.csv
│   │       ├── ncrb_riot_types_2014_2024.csv
│   │       ├── ncrb_riots_states_2001_2024.csv
│   │       ├── shutdowns_yearly_2012_2025.csv
│   │       ├── labour_bureau_disputes_2000_2024.csv
│   │       ├── mha_communal_incidents_2004_2017.csv
│   │       └── elections_2000_2026.csv
│   │
│   ├── processed/                # Harmonized, cleaned, and analysis-ready datasets
│   │   ├── india_protests_2015_2025.csv
│   │   ├── india_protests_analysis_ready_2015_2025.csv
│   │   ├── india_shutdown_clean_2015_2025.csv
│   │   ├── india_deaths_cleaning_demo.csv
│   │   ├── global_demonstrations_2015_2025.csv
│   │   ├── global_acled_outlier_analysis_2015_2025.csv
│   │   └── missing_value_report_2015_2025.csv
│   │
│   └── documentation/            # Methodology notes, counting units, and citations
│       ├── METHOD.md
│       └── README.txt
│
├── scripts/                      # Data auditing, ETL cleaning, and visualization scripts
├── visualizations/               # Generated publication-quality figures (300 DPI)
├── reports/                      # Synthesized briefs and research findings
└── README.md                     # Project overview and pipeline documentation
```

---

## Sequenced Script Pipeline (01 → 30)

All scripts are numbered in execution order and run relative to the project root:

### Stage 1: Data Audit & Exploration (01–11)
| # | Script | Purpose |
|---|---|---|
| `01` | [`01_dataset_inventory.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/01_dataset_inventory.py) | Full dataset inventory: shape, file sizes, missing counts, 1.5×IQR outlier detection |
| `02` | [`02_inspect_raw_datasets.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/02_inspect_raw_datasets.py) | Scans and prints schema/previews for every raw CSV |
| `03` | [`03_validate_global_data.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/03_validate_global_data.py) | Validates ACLED global country-year dataset and India subset |
| `04` | [`04_check_missing_values.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/04_check_missing_values.py) | Quantifies missing rates across catalogue fields |
| `05` | [`05_missing_value_report.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/05_missing_value_report.py) | Generates CSV missing-value audit report for 2015–2025 |
| `05b` | [`05b_inspect_missing_records.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/05b_inspect_missing_records.py) | Qualitative inspection of missing records across specific columns |
| `06` | [`06_inspect_crowd_data.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/06_inspect_crowd_data.py) | Evaluates crowd size coverage across police, organizer, and press figures |
| `07` | [`07_inspect_deaths.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/07_inspect_deaths.py) | Audits death documentation complexity (numeric vs disputed claims) |
| `08` | [`08_inspect_missing_demands.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/08_inspect_missing_demands.py) | Inspects records missing explicit demands |
| `09` | [`09_inspect_shutdown_review.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/09_inspect_shutdown_review.py) | Reviews internet shutdown edge cases |
| `10` | [`10_inspect_special_shutdowns.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/10_inspect_special_shutdowns.py) | Keyword search for SMS bans and non-protest restrictions |
| `11` | [`11_analyze_global_outliers.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/11_analyze_global_outliers.py) | Calculates worldwide IQR thresholds and isolates statistical outliers |

### Stage 2: Data Cleaning & ETL Pipeline (12–17)
| # | Script | Output Dataset |
|---|---|---|
| `12` | [`12_prepare_catalogue.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/12_prepare_catalogue.py) | `data/processed/india_protests_2015_2025.csv` |
| `13` | [`13_prepare_global_data.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/13_prepare_global_data.py) | `data/processed/global_demonstrations_2015_2025.csv` |
| `14` | [`14_clean_internet_shutdowns.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/14_clean_internet_shutdowns.py) | `data/processed/india_shutdown_cleaning_demo.csv` |
| `15` | [`15_prepare_shutdown_data.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/15_prepare_shutdown_data.py) | `data/processed/india_shutdown_clean_2015_2025.csv` |
| `16` | [`16_clean_deaths.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/16_clean_deaths.py) | `data/processed/india_deaths_cleaning_demo.csv` |
| `17` | [`17_build_analysis_catalogue.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/17_build_analysis_catalogue.py) | `data/processed/india_protests_analysis_ready_2015_2025.csv` |

### Stage 3: Analytical Visualization Suite (20–30)
| # | Script | Visual Output | Focus Area |
|---|---|---|---|
| `20` | [`20_plot_global_outliers.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/20_plot_global_outliers.py) | `global_acled_boxplot.png` | Global distribution boxplot & top outlier ranking |
| `21` | [`21_plot_global_top10.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/21_plot_global_top10.py) | `global_top10_countries.png` | Top 10 protest nations & annual trajectories |
| `22` | [`22_plot_global_yearly_trend.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/22_plot_global_yearly_trend.py) | `global_yearly_trend.png` | Stacked volume (India vs World) & India share (%) |
| `23` | [`23_plot_india_annual_trend.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/23_plot_india_annual_trend.py) | `india_annual_demonstration_trend.png` | Peaceful protest surge (+125%) & deaths collapse (-91%) |
| `24` | [`24_plot_india_monthly_trend.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/24_plot_india_monthly_trend.py) | `india_monthly_trend.png` | Monthly demonstrations (6-mo MA) & fatalities |
| `25` | [`25_plot_india_state_comparison.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/25_plot_india_state_comparison.py) | `india_state_comparison.png` | Top 15 states & Delhi trajectory highlighted |
| `26` | [`26_plot_peaceful_vs_violent.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/26_plot_peaceful_vs_violent.py) | `india_peaceful_vs_violent.png` | Proportion of peaceful vs violent protests & violence rate drop |
| `27` | [`27_plot_india_category_distribution.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/27_plot_india_category_distribution.py) | `india_protest_category_distribution.png` | 12 categories color-coded by macro theme + composition donut |
| `28` | [`28_plot_india_protest_categories.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/28_plot_india_protest_categories.py) | `india_protest_categories.png` | Category counts & violence severity breakdown |
| `29` | [`29_plot_india_macro_themes.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/29_plot_india_macro_themes.py) | `india_macro_theme_distribution.png` | 4 macro domains (Identity, Governance, Economy, Other) + trends |
| `30` | [`30_plot_india_category_heatmap.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/30_plot_india_category_heatmap.py) | `india_category_year_heatmap.png` | 12-category × 10-year annual incidence chronology heatmap |
| `31` | [`31_master_protest_eda.py`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/scripts/31_master_protest_eda.py) | `master_eda_dashboard.png` | Master 4-panel executive EDA synthesizing volume, peace, geography, and issues |

---

## Exploratory Data Analysis (EDA) Notebook

An interactive Jupyter notebook is available at [`notebooks/01_exploratory_data_analysis.ipynb`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/notebooks/01_exploratory_data_analysis.ipynb) covering:
1. Multi-source dataset ingestion & schema verification
2. Demonstration surge vs fatality collapse dynamics (2016–2025)
3. State-level geographic concentration & Delhi analysis
4. Issue typology & confrontation severity profiles

---

## Quickstart

Run any pipeline script via your local virtual environment:

```powershell
# Run the master inventory audit
.\.venv\Scripts\python.exe scripts/01_dataset_inventory.py

# Run flagship annual trend visualization
.\.venv\Scripts\python.exe scripts/23_plot_india_annual_trend.py
```

Generated charts automatically save in high resolution (300 DPI) to [`visualizations/`](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/visualizations).

---

## Attribution & Documentation

See [data/documentation/README.txt](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/data/documentation/README.txt) and [data/documentation/METHOD.md](file:///c:/Users/Honey/OneDrive/Desktop/India-Protest-Intelligence/data/documentation/METHOD.md) for data definitions, counting units, caveats, and citation guidelines.
