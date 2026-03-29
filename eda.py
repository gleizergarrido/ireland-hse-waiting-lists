"""
eda.py  —  EDA on real NTPF OP Waiting List 2025
Run:  python eda.py
"""
import pandas as pd
from analysis import load_data, add_features, compute_kpis, monthly_trend, \
    top_specialities, long_wait_analysis, mom_change, TIME_BANDS

print("=" * 60)
print("NTPF Ireland — Real Data EDA (OP by Speciality 2025)")
print("=" * 60)

df = add_features(load_data())

print(f"\n📦 Shape: {df.shape[0]:,} rows × {df.shape[1]} columns")
print(f"📅 Date range: {df['ArchiveDate'].min().strftime('%b %Y')} → {df['ArchiveDate'].max().strftime('%b %Y')}")
print(f"📆 Monthly snapshots: {df['ArchiveDate'].nunique()}")
print(f"🔬 Specialities: {df['Speciality'].nunique()}")
print(f"👥 Patient types: {df['Adult_Child'].unique().tolist()}")
print(f"❌ Missing values: {df.isnull().sum().sum()}")

kpis = compute_kpis(df)
print(f"\n🏥 LATEST SNAPSHOT — {kpis['snapshot_date']}")
print(f"  Total patients waiting:  {kpis['total']:>10,}")
print(f"  Adults:                  {kpis['adults']:>10,}")
print(f"  Children:                {kpis['children']:>10,}")
print(f"  Waiting 12m+ (long):     {kpis['long_wait']:>10,}  ({kpis['long_wait_pct']}%)")
print(f"  Worst speciality:        {kpis['worst_spec']}")

print("\n📈 Monthly national total:")
trend = monthly_trend(df)
for _, row in trend.iterrows():
    bar = "█" * int(row["Patients"] / trend["Patients"].max() * 28)
    print(f"  {row['YearMonth']}  {bar:<28}  {row['Patients']:>10,}")

print(f"\n💊 Top 10 specialities (latest month):")
latest_month = df["YearMonth"].max()
top = top_specialities(df, n=10, month=latest_month)
for _, row in top.iterrows():
    print(f"  {row['Speciality']:<40} {row['Total']:>8,}")

print(f"\n⏱️  Highest % waiting 12m+ (latest month):")
lw = long_wait_analysis(df, month=latest_month).head(8)
for _, row in lw.iterrows():
    print(f"  {row['Speciality']:<40} {row['Long_Wait_Pct']:>5.1f}%  ({row['Long_Wait']:,} patients)")

print(f"\n📊 Month-on-month change (last 2 months):")
mom = mom_change(df)
print("  Biggest increases:")
for _, row in mom.head(4).iterrows():
    print(f"    {row['Speciality']:<38} +{row['Change_Pct']:.1f}% ({row['Change']:+,})")
print("  Biggest decreases:")
for _, row in mom.tail(3).iterrows():
    print(f"    {row['Speciality']:<38} {row['Change_Pct']:.1f}% ({row['Change']:+,})")

print(f"\n⏳ Time band distribution (latest month, all patients):")
latest_df = df[df["YearMonth"] == latest_month]
band_totals = latest_df[TIME_BANDS].sum()
total = band_totals.sum()
for band, cnt in band_totals.items():
    pct = cnt / total * 100
    bar = "█" * int(pct / 2)
    print(f"  {band:<15} {bar:<25} {pct:>5.1f}%  ({cnt:,.0f})")

print("\n✅ EDA complete — data is clean and ready for dashboard.")
print("=" * 60)
