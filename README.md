# Ireland HSE Outpatient Waiting Lists — NTPF 2025

An end-to-end data analytics portfolio project analysing Irish public hospital
outpatient waiting lists using **real open data** from the National Treatment
Purchase Fund (NTPF).

Built with Python, Pandas, Plotly and Streamlit. Designed as a reusable
framework for Irish public sector data analysis.

---

## Live dashboard

> **[Launch the dashboard →](https://share.streamlit.io)**  
> *(replace this link after deploying to Streamlit Community Cloud)*

---

## Key findings — 2025 data

- **611,989 patients** were on the outpatient waiting list in December 2025
- Lists grew **7.5%** over the year (569k in January → 612k in December), peaking at **626,955 in October**
- **Orthopaedics** is the most burdened speciality at 72,483 patients, followed by Dermatology (60,411) and ENT (42,006)
- **16.4% of all patients** (100,228 people) have been waiting longer than 12 months
- **Clinical Genetics** has the worst long-wait rate at 48.3% — nearly half of patients waiting over a year
- **Endocrinology** combines high volume (21,958) with a severe long-wait rate of 37.3%
- Children represent **11.3%** of the total waiting list (69,432 patients)

---

## Project structure

```
ntpf_ireland/
├── data/
│   └── raw/
│       └── OpenData_OPNational02_2025.csv   ← real NTPF data
├── analysis.py        — data loading, cleaning, and all analysis functions
├── eda.py             — exploratory data analysis report (run in terminal)
├── dashboard.py       — Streamlit interactive dashboard
├── requirements.txt
└── README.md
```

---

## Quick start

```bash
# 1. Clone the repo
git clone https://github.com/YOUR-USERNAME/ireland-hse-waiting-lists.git
cd ireland-hse-waiting-lists

# 2. Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
source .venv/bin/activate     # Mac / Linux

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run EDA to validate the data
python eda.py

# 5. Launch the dashboard
streamlit run dashboard.py
```

---

## Dashboard tabs

| Tab | What it shows |
|-----|---------------|
| Monthly trend | National total patients waiting Jan–Dec 2025, with month-on-month delta |
| Speciality ranking | Top 20 specialities by volume + long-wait % side by side |
| Wait duration | Stacked time bands per speciality + national pie chart |
| Month-on-month | % change between the two most recent months, all specialities |
| Adult vs child | Direct comparison for specialities serving both groups |

All tabs respond to three sidebar filters: **patient type** (All / Adult / Child),
**snapshot month**, and **speciality selection**.

---

## Data source

**File:** `OpenData_OPNational02_2025.csv`  
**Publisher:** [National Treatment Purchase Fund (NTPF)](https://www.ntpf.ie/waiting-list-data/open-data/)  
**Coverage:** All public hospitals in Ireland, January–December 2025  
**Update frequency:** Monthly (second Friday of each month)  
**Licence:** Open Data — free to use with attribution  

To update with newer data, download the latest CSV from the NTPF open data page
and replace the file in `data/raw/`. The column names are stable across years.

### Data dictionary

| Column | Type | Description |
|--------|------|-------------|
| `ArchiveDate` | date (dd/mm/yyyy) | Month-end snapshot date |
| `Adult_Child` | string | Patient age group: Adult or Child |
| `Speciality` | string | Clinical speciality (61 unique values) |
| `0-6 Months` | integer | Patients waiting 0–6 months |
| `6-12 Months` | integer | Patients waiting 6–12 months |
| `12-18 Months` | integer | Patients waiting 12–18 months |
| `18 Months +` | integer | Patients waiting over 18 months |
| `Total` | integer | Total patients on waiting list |

**Derived columns** (added by `analysis.py`):

| Column | Description |
|--------|-------------|
| `Long_Wait` | Sum of 12-18 Months + 18 Months + |
| `Long_Wait_Pct` | Long wait patients as % of total |
| `YearMonth` | Period string for grouping (e.g. 2025-03) |
| `Month` | Human-readable label (e.g. Mar 2025) |

---

## Reusable analytics framework

This project follows a repeatable pattern applicable to any Irish open dataset:

1. **Acquire** — NTPF, CSO, data.gov.ie, HSE open data portals
2. **Load & clean** — `load_data()` handles date parsing and comma-formatted numbers
3. **Engineer features** — `add_features()` adds time dimensions, long-wait flags, and KPIs
4. **Validate** — `eda.py` prints a full text report: shape, nulls, KPIs, rankings
5. **Visualise** — Plotly charts embedded in a Streamlit multi-tab layout
6. **Deploy** — GitHub + Streamlit Community Cloud for a public live URL

---

## Tech stack

| Tool | Purpose |
|------|---------|
| Python 3.11+ | Core language |
| Pandas | Data loading, cleaning, aggregation |
| Plotly | Interactive charts |
| Streamlit | Dashboard framework and deployment |
| Git + GitHub | Version control and portfolio hosting |

---

## Author

Built as a portfolio project while transitioning into data analytics in Ireland.  
Data is real, open, and sourced directly from the NTPF.
