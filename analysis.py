"""
analysis.py  —  NTPF Outpatient Waiting List 2025
--------------------------------------------------
Built for: OpenData_OPNational02_2025.csv
Real columns: ArchiveDate, Adult_Child, Speciality,
              0-6 Months, 6-12 Months, 12-18 Months, 18 Months +, Total
"""

import pandas as pd
import numpy as np

DATA_PATH = "data/raw/OpenData_OPNational02_2025.csv"

TIME_BANDS = ["0-6 Months", "6-12 Months", "12-18 Months", "18 Months +"]


def _clean_num(series):
    """Strip commas from '37,356' style strings and cast to int."""
    return pd.to_numeric(
        series.astype(str).str.replace(",", "", regex=False),
        errors="coerce"
    ).fillna(0).astype(int)


def load_data(path=DATA_PATH):
    df = pd.read_csv(path)
    df["ArchiveDate"] = pd.to_datetime(df["ArchiveDate"], dayfirst=True)
    for col in TIME_BANDS + ["Total"]:
        df[col] = _clean_num(df[col])
    return df


def add_features(df):
    df = df.copy()
    df["Month"]     = df["ArchiveDate"].dt.strftime("%b %Y")
    df["YearMonth"] = df["ArchiveDate"].dt.to_period("M").astype(str)
    df["Long_Wait"] = df["12-18 Months"] + df["18 Months +"]
    df["Long_Wait_Pct"] = (
        df["Long_Wait"] / df["Total"].replace(0, np.nan) * 100
    ).round(1)
    return df


def compute_kpis(df):
    latest_date = df["ArchiveDate"].max()
    latest  = df[df["ArchiveDate"] == latest_date]
    adults  = latest[latest["Adult_Child"] == "Adult"]["Total"].sum()
    children= latest[latest["Adult_Child"] == "Child"]["Total"].sum()
    total   = latest["Total"].sum()
    long_w  = (latest["12-18 Months"] + latest["18 Months +"]).sum()
    worst   = latest.groupby("Speciality")["Total"].sum().idxmax()
    return {
        "snapshot_date": latest_date.strftime("%B %Y"),
        "total":         int(total),
        "adults":        int(adults),
        "children":      int(children),
        "long_wait":     int(long_w),
        "long_wait_pct": round(long_w / total * 100, 1) if total else 0,
        "worst_spec":    worst,
    }


def monthly_trend(df, adult_child="All"):
    if adult_child != "All":
        df = df[df["Adult_Child"] == adult_child]
    trend = (df.groupby("YearMonth")["Total"].sum()
               .reset_index().rename(columns={"Total": "Patients"}))
    trend["_s"] = pd.to_datetime(trend["YearMonth"])
    return trend.sort_values("_s").drop(columns="_s")


def top_specialities(df, n=15, adult_child="All", month=None):
    if adult_child != "All":
        df = df[df["Adult_Child"] == adult_child]
    if month:
        df = df[df["YearMonth"] == month]
    return (df.groupby("Speciality")["Total"].sum()
              .sort_values(ascending=False).head(n).reset_index())


def time_band_breakdown(df, adult_child="All", month=None):
    if adult_child != "All":
        df = df[df["Adult_Child"] == adult_child]
    if month:
        df = df[df["YearMonth"] == month]
    return df.groupby("Speciality")[TIME_BANDS].sum().reset_index()


def long_wait_analysis(df, adult_child="All", month=None):
    if adult_child != "All":
        df = df[df["Adult_Child"] == adult_child]
    if month:
        df = df[df["YearMonth"] == month]
    grp = df.groupby("Speciality")[["Total", "Long_Wait"]].sum().reset_index()
    grp["Long_Wait_Pct"] = (grp["Long_Wait"] / grp["Total"].replace(0, np.nan) * 100).round(1)
    return grp.sort_values("Long_Wait_Pct", ascending=False)


def mom_change(df, adult_child="All"):
    if adult_child != "All":
        df = df[df["Adult_Child"] == adult_child]
    months = sorted(df["YearMonth"].unique())
    if len(months) < 2:
        return pd.DataFrame()
    m1, m2 = months[-2], months[-1]
    a = df[df["YearMonth"] == m1].groupby("Speciality")["Total"].sum()
    b = df[df["YearMonth"] == m2].groupby("Speciality")["Total"].sum()
    out = pd.DataFrame({"Previous": a, "Latest": b}).dropna().reset_index()
    out["Change"]     = out["Latest"] - out["Previous"]
    out["Change_Pct"] = ((out["Change"] / out["Previous"]) * 100).round(1)
    return out.sort_values("Change_Pct", ascending=False)


def adult_child_comparison(df, month=None):
    if month:
        df = df[df["YearMonth"] == month]
    return (df.groupby(["Speciality", "Adult_Child"])["Total"]
              .sum().unstack(fill_value=0).reset_index())
