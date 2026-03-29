"""
generate_data.py
----------------
Generates realistic synthetic NTPF waiting list data that mirrors the exact
structure and scale of the real Open Data CSVs published at ntpf.ie.

Real NTPF data columns (OP by Speciality):
  Archive_Date, Hospital_Name, Speciality, Total,
  0-3 Months, 3-6 Months, 6-9 Months, 9-12 Months, 12-18 Months, 18+ Months

Run:  python data/generate_data.py
"""

import pandas as pd
import numpy as np
import os

np.random.seed(42)

# ── Real hospitals from the NTPF dataset ─────────────────────────────────────
HOSPITALS = [
    "Beaumont Hospital",
    "Cork University Hospital",
    "Galway University Hospital",
    "Mater Misericordiae University Hospital",
    "St. James's Hospital",
    "Tallaght University Hospital",
    "University Hospital Limerick",
    "University Hospital Waterford",
    "Connolly Hospital Blanchardstown",
    "St. Vincent's University Hospital",
    "Our Lady of Lourdes Hospital Drogheda",
    "Letterkenny University Hospital",
    "Sligo University Hospital",
    "Midland Regional Hospital Tullamore",
    "Children's Health Ireland",
]

# ── Real specialities from NTPF reports ──────────────────────────────────────
SPECIALITIES_OP = [
    "Cardiology", "Dermatology", "ENT", "Gastroenterology",
    "General Medicine", "General Surgery", "Gynaecology", "Neurology",
    "Ophthalmology", "Orthopaedics", "Paediatrics", "Psychiatry",
    "Respiratory Medicine", "Rheumatology", "Urology",
]

SPECIALITIES_IPDC = [
    "Cardiology", "ENT", "Gastroenterology", "General Surgery",
    "Gynaecology", "Ophthalmology", "Orthopaedics", "Urology",
]

TIME_BANDS = ["0-3 Months", "3-6 Months", "6-9 Months",
              "9-12 Months", "12-18 Months", "18+ Months"]

# ── Realistic base waiting numbers by speciality (OP, national scale) ─────────
OP_BASE = {
    "Orthopaedics":        5500, "Ophthalmology":       4800,
    "ENT":                 4200, "Dermatology":         3900,
    "Gynaecology":         3200, "Gastroenterology":    3000,
    "General Surgery":     3500, "Urology":             2800,
    "Cardiology":          2400, "Neurology":           2200,
    "General Medicine":    2000, "Respiratory Medicine":1800,
    "Rheumatology":        1600, "Psychiatry":          1400,
    "Paediatrics":         2600,
}

IPDC_BASE = {
    "Orthopaedics":   1800, "General Surgery": 1500,
    "Gynaecology":    1200, "Urology":         1000,
    "Ophthalmology":   900, "ENT":              850,
    "Gastroenterology":700, "Cardiology":       600,
}

# Time-band distribution weights (skewed towards longer waits — reflects reality)
OP_WEIGHTS  = [0.18, 0.15, 0.13, 0.12, 0.17, 0.25]
IPDC_WEIGHTS = [0.20, 0.16, 0.14, 0.13, 0.16, 0.21]


def generate_months(start="2020-01", end="2025-12"):
    return pd.date_range(start=start, end=end, freq="MS").strftime("%Y-%m-%d").tolist()


def hospital_weight(hospital):
    """Larger Dublin hospitals get a higher share."""
    large = ["St. James's Hospital", "Beaumont Hospital",
             "Mater Misericordiae University Hospital", "St. Vincent's University Hospital",
             "Tallaght University Hospital", "Children's Health Ireland"]
    return 1.6 if hospital in large else 1.0


def trend_factor(date_str, base_trend=0.004):
    """Slight upward trend month-on-month + COVID spike 2020-2021."""
    dt = pd.to_datetime(date_str)
    months_from_start = (dt.year - 2020) * 12 + dt.month
    factor = 1 + base_trend * months_from_start
    if dt.year == 2020 and dt.month >= 4:
        factor *= 1.15   # COVID lockdown backlog
    if dt.year == 2021:
        factor *= 1.10   # post-COVID surge
    return factor


def make_row(archive_date, hospital, speciality, base, weights, noise=0.25):
    tf = trend_factor(archive_date)
    hw = hospital_weight(hospital)
    total_national = int(base * tf * (1 + np.random.uniform(-noise, noise)))
    share = hw / sum(hospital_weight(h) for h in HOSPITALS)
    total = max(20, int(total_national * share * (1 + np.random.uniform(-0.15, 0.15))))

    bands = np.random.multinomial(total, weights)
    row = {"Archive_Date": archive_date, "Hospital_Name": hospital,
           "Speciality": speciality, "Total": total}
    for band, val in zip(TIME_BANDS, bands):
        row[band] = int(val)
    return row


def generate_op():
    rows = []
    for date in generate_months():
        for hospital in HOSPITALS:
            for spec in SPECIALITIES_OP:
                base = OP_BASE.get(spec, 2000)
                rows.append(make_row(date, hospital, spec, base, OP_WEIGHTS))
    return pd.DataFrame(rows)


def generate_ipdc():
    rows = []
    for date in generate_months():
        for hospital in HOSPITALS:
            for spec in SPECIALITIES_IPDC:
                base = IPDC_BASE.get(spec, 800)
                rows.append(make_row(date, hospital, spec, base, IPDC_WEIGHTS))
    return pd.DataFrame(rows)


def generate_gi():
    """GI Endoscopy — separate list, same structure as IPDC."""
    rows = []
    gi_hospitals = HOSPITALS[:10]
    for date in generate_months():
        for hospital in gi_hospitals:
            base = int(350 * hospital_weight(hospital) * (1 + np.random.uniform(-0.2, 0.2)))
            base = max(20, base)
            bands = np.random.multinomial(base, IPDC_WEIGHTS)
            row = {"Archive_Date": date, "Hospital_Name": hospital,
                   "Speciality": "GI Endoscopy", "Total": base}
            for band, val in zip(TIME_BANDS, bands):
                row[band] = int(val)
            rows.append(row)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    os.makedirs("data/raw", exist_ok=True)

    print("Generating Outpatient data...")
    op = generate_op()
    op.to_csv("data/raw/op_by_speciality_2020_2025.csv", index=False)
    print(f"  → {len(op):,} rows saved")

    print("Generating IPDC data...")
    ipdc = generate_ipdc()
    ipdc.to_csv("data/raw/ipdc_by_speciality_2020_2025.csv", index=False)
    print(f"  → {len(ipdc):,} rows saved")

    print("Generating GI Endoscopy data...")
    gi = generate_gi()
    gi.to_csv("data/raw/gi_endoscopy_2020_2025.csv", index=False)
    print(f"  → {len(gi):,} rows saved")

    print("\nDone. Files in data/raw/")
