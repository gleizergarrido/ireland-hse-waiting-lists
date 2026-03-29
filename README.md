# 🏥 Ireland HSE Waiting Lists — NTPF Analysis

A portfolio-ready data analytics project analysing Irish public hospital waiting lists
using data from the **National Treatment Purchase Fund (NTPF)**.

## Project structure

```
ntpf_ireland/
├── data/
│   ├── generate_data.py     # Generates synthetic data mirroring real NTPF CSVs
│   ├── raw/                 # Raw CSV files (generated or downloaded from NTPF)
│   └── processed/           # Feature-engineered files (output of eda.py)
├── analysis.py              # Reusable analysis functions (ETL + metrics)
├── eda.py                   # Exploratory data analysis report
├── dashboard.py             # Streamlit interactive dashboard
├── requirements.txt
└── README.md
```

## Quick start

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Generate data (or replace with real NTPF CSVs — see below)
python data/generate_data.py

# 3. Run EDA to validate the data
python eda.py

# 4. Launch the dashboard
streamlit run dashboard.py
```

## Using real NTPF data

Download the official CSVs from https://www.ntpf.ie/waiting-list-data/open-data/
and place them in `data/raw/`. Then update the filenames in `analysis.py → load_all()`.

Available real datasets:
- `OP Waiting List by Speciality 2024/2025`
- `IPDC Waiting List by Speciality 2024/2025`
- `IPDC GI Endoscopy by Hospital 2024/2025`

## Dashboard features

| Tab | Contents |
|-----|----------|
| National Trend | Monthly area chart with COVID annotation |
| Hospital Ranking | Ranked bar chart + long-wait share |
| Speciality Breakdown | Top specialities + multi-line trend |
| Wait Duration | Stacked bar by time band + scatter plot |
| Year-on-Year | % change waterfall by speciality |

## Analytics framework (reusable template)

This project follows a repeatable pattern you can apply to any Irish open dataset:

1. **Data acquisition** — NTPF, CSO, data.gov.ie, HSE
2. **Data generation/loading** — `generate_data.py` / `load_all()`
3. **Feature engineering** — `add_features()` adds time dimensions and KPIs
4. **EDA** — `eda.py` validates quality and surfaces key findings
5. **Visualisation** — Plotly charts, Streamlit layout
6. **Storytelling** — narrative annotations on charts, written observations

## Key findings (from synthetic data — structure mirrors real NTPF patterns)

- Orthopaedics, Ophthalmology, and ENT consistently have the highest volumes
- Post-COVID backlog visible as a step-change from mid-2021
- Large Dublin hospitals (St. James's, Beaumont, Mater) carry the highest absolute burden
- 35–40% of OP patients wait longer than 12 months — the "18+ Months" band is growing

## Data dictionary

| Column | Description |
|--------|-------------|
| `Archive_Date` | Month-end snapshot date (YYYY-MM-DD) |
| `Hospital_Name` | Public hospital name |
| `Speciality` | Clinical speciality |
| `Total` | Total patients on waiting list |
| `0-3 Months` … `18+ Months` | Count waiting within each time band |
| `Long_Wait` | Derived: sum of 12-18m + 18m+ |
| `Long_Wait_Pct` | Derived: long wait as % of total |
