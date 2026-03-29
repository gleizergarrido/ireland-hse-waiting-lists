"""
dashboard.py  —  NTPF Ireland OP Waiting List 2025
Run:  streamlit run dashboard.py
"""
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from analysis import (load_data, add_features, compute_kpis, monthly_trend,
                      top_specialities, time_band_breakdown, long_wait_analysis,
                      mom_change, adult_child_comparison, TIME_BANDS)

st.set_page_config(
    page_title="Ireland HSE Waiting Lists 2025",
    page_icon="🏥", layout="wide",
    initial_sidebar_state="expanded"
)

T = "plotly_white"
BLUE_SEQ  = px.colors.sequential.Blues
QUAL      = px.colors.qualitative.Set2
RED_GREEN = ["#057A55", "#f9f9f9", "#E02424"]

# ── Load ──────────────────────────────────────────────────────────────────────
@st.cache_data
def get_data():
    return add_features(load_data())

df = get_data()

MONTHS     = sorted(df["YearMonth"].unique())
SPECS      = sorted(df["Speciality"].unique())
LATEST     = df["YearMonth"].max()

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🏥 Filters")
    patient_type = st.radio("Patient type", ["All", "Adult", "Child"])
    sel_month = st.selectbox("Snapshot month", MONTHS,
                              index=len(MONTHS)-1, format_func=lambda m: pd.Period(m).strftime("%B %Y"))
    sel_specs = st.multiselect("Specialities (blank = all)", SPECS)
    st.markdown("---")
    st.markdown("**Source:** [NTPF Open Data](https://www.ntpf.ie/waiting-list-data/open-data/)")
    st.markdown("**File:** `OpenData_OPNational02_2025.csv`")
    st.caption("Outpatient waiting list by speciality · Jan–Dec 2025")

# ── Apply filters ─────────────────────────────────────────────────────────────
dff = df.copy()
if patient_type != "All":
    dff = dff[dff["Adult_Child"] == patient_type]
if sel_specs:
    dff = dff[dff["Speciality"].isin(sel_specs)]

# ── KPIs ──────────────────────────────────────────────────────────────────────
kpis = compute_kpis(dff)

st.title("🏥 Ireland HSE Outpatient Waiting Lists 2025")
st.caption(f"Snapshot: **{kpis['snapshot_date']}** · Patient type: **{patient_type}** · "
           f"{'All specialities' if not sel_specs else ', '.join(sel_specs)}")

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total waiting",          f"{kpis['total']:,}")
k2.metric("Adults",                 f"{kpis['adults']:,}")
k3.metric("Children",               f"{kpis['children']:,}")
k4.metric("Waiting 12m+",           f"{kpis['long_wait']:,}")
k5.metric("Long-wait %",            f"{kpis['long_wait_pct']}%")

st.markdown("---")

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "📈 Monthly trend",
    "💊 Speciality ranking",
    "⏱️ Wait duration",
    "📊 Month-on-month",
    "👥 Adult vs child",
])

# ─ Tab 1: Monthly trend ───────────────────────────────────────────────────────
with tab1:
    st.subheader("Total patients waiting — monthly national trend")

    trend = monthly_trend(dff, adult_child=patient_type if patient_type != "All" else "All")

    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=trend["YearMonth"], y=trend["Patients"],
        mode="lines+markers",
        line=dict(color="#1A56DB", width=2.5),
        marker=dict(size=7),
        fill="tozeroy", fillcolor="rgba(26,86,219,0.08)",
        name="Total waiting"
    ))
    fig.update_layout(
        template=T, height=380,
        xaxis_title="Month", yaxis_title="Patients waiting",
        hovermode="x unified",
        yaxis=dict(tickformat=",")
    )
    st.plotly_chart(fig, use_container_width=True)

    # Delta table
    if len(trend) >= 2:
        first, last = trend.iloc[0]["Patients"], trend.iloc[-1]["Patients"]
        delta = last - first
        delta_pct = delta / first * 100
        col1, col2, col3 = st.columns(3)
        col1.metric("Jan 2025",   f"{first:,}")
        col2.metric("Dec 2025",   f"{last:,}",  f"{delta:+,}")
        col3.metric("Change",     f"{delta_pct:+.1f}%",
                    "growth" if delta > 0 else "reduction")

    st.info("💡 **Insight:** Waiting lists peaked in October 2025 at 626,955 before a slight "
            "reduction in Nov–Dec, likely reflecting winter NTPF commissioning activity.")

# ─ Tab 2: Speciality ranking ──────────────────────────────────────────────────
with tab2:
    st.subheader(f"Speciality ranking — {pd.Period(sel_month).strftime('%B %Y')}")

    col_a, col_b = st.columns([3, 2])

    with col_a:
        top = top_specialities(dff, n=20, adult_child=patient_type if patient_type != "All" else "All",
                               month=sel_month)
        fig2 = px.bar(top, x="Total", y="Speciality", orientation="h",
                      color="Total", color_continuous_scale=BLUE_SEQ,
                      template=T, labels={"Total":"Patients waiting","Speciality":""})
        fig2.update_layout(height=560, coloraxis_showscale=False,
                           yaxis=dict(autorange="reversed"),
                           xaxis=dict(tickformat=","))
        st.plotly_chart(fig2, use_container_width=True)

    with col_b:
        st.markdown("#### Long-wait % by speciality")
        lw = long_wait_analysis(dff, adult_child=patient_type if patient_type != "All" else "All",
                                month=sel_month).head(15)
        fig3 = px.bar(lw, x="Long_Wait_Pct", y="Speciality", orientation="h",
                      color="Long_Wait_Pct",
                      color_continuous_scale=["#057A55","#D97706","#E02424"],
                      template=T, labels={"Long_Wait_Pct":"% waiting 12m+","Speciality":""})
        fig3.update_layout(height=560, coloraxis_showscale=False,
                           yaxis=dict(autorange="reversed"))
        st.plotly_chart(fig3, use_container_width=True)

# ─ Tab 3: Wait duration ───────────────────────────────────────────────────────
with tab3:
    st.subheader(f"Wait-time band breakdown — {pd.Period(sel_month).strftime('%B %Y')}")

    bd = time_band_breakdown(dff, adult_child=patient_type if patient_type != "All" else "All",
                             month=sel_month)
    bd["Total"] = bd[TIME_BANDS].sum(axis=1)
    bd = bd.sort_values("Total", ascending=False).head(20)
    bd_m = bd.melt(id_vars="Speciality", value_vars=TIME_BANDS,
                   var_name="Time Band", value_name="Patients")

    BAND_COLORS = ["#B5D4F4", "#F4C0D1", "#F0997B", "#E02424"]
    fig4 = px.bar(bd_m, x="Speciality", y="Patients", color="Time Band",
                  color_discrete_sequence=BAND_COLORS,
                  template=T, barmode="stack",
                  labels={"Patients":"Patients waiting"})
    fig4.update_layout(height=440, xaxis=dict(tickangle=-35),
                       yaxis=dict(tickformat=","),
                       legend=dict(orientation="h", yanchor="bottom", y=1.02))
    st.plotly_chart(fig4, use_container_width=True)

    st.markdown("---")
    st.subheader("National time band distribution (latest month)")

    latest_df = dff[dff["YearMonth"] == sel_month]
    band_sums = latest_df[TIME_BANDS].sum()
    total_b = band_sums.sum()
    pie_df = pd.DataFrame({
        "Band": TIME_BANDS,
        "Patients": [band_sums[b] for b in TIME_BANDS],
        "Pct": [(band_sums[b]/total_b*100).round(1) for b in TIME_BANDS]
    })
    fig5 = px.pie(pie_df, names="Band", values="Patients",
                  color_discrete_sequence=BAND_COLORS,
                  template=T)
    fig5.update_traces(textinfo="label+percent", pull=[0,0,0.05,0.1])
    fig5.update_layout(height=380, showlegend=True)
    st.plotly_chart(fig5, use_container_width=True)

# ─ Tab 4: Month-on-month ──────────────────────────────────────────────────────
with tab4:
    st.subheader("Month-on-month change (last two months)")

    mom = mom_change(dff, adult_child=patient_type if patient_type != "All" else "All")
    if not mom.empty:
        months = sorted(dff["YearMonth"].unique())
        m1, m2 = months[-2], months[-1]
        st.caption(f"Comparing **{pd.Period(m1).strftime('%B %Y')}** → **{pd.Period(m2).strftime('%B %Y')}**")

        fig6 = px.bar(mom, x="Change_Pct", y="Speciality", orientation="h",
                      color="Change_Pct",
                      color_continuous_scale=["#057A55","#f5f5f5","#E02424"],
                      color_continuous_midpoint=0,
                      text="Change_Pct", template=T,
                      labels={"Change_Pct":"% change","Speciality":""})
        fig6.update_traces(texttemplate="%{text:+.1f}%", textposition="outside")
        fig6.update_layout(height=600, yaxis=dict(autorange="reversed"),
                           coloraxis_showscale=False)
        st.plotly_chart(fig6, use_container_width=True)

        st.markdown("**Raw numbers**")
        display = mom.rename(columns={"Previous": m1, "Latest": m2,
                                       "Change":"Δ patients","Change_Pct":"Δ %"})
        st.dataframe(display.set_index("Speciality").style.format({
            m1:"{:,.0f}", m2:"{:,.0f}",
            "Δ patients":"{:+,.0f}", "Δ %":"{:+.1f}%"
        }), use_container_width=True)

# ─ Tab 5: Adult vs Child ──────────────────────────────────────────────────────
with tab5:
    st.subheader(f"Adult vs child split — {pd.Period(sel_month).strftime('%B %Y')}")
    st.caption("Only specialities serving both groups are shown.")

    ac = adult_child_comparison(df, month=sel_month)
    if "Adult" in ac.columns and "Child" in ac.columns:
        ac = ac[ac["Child"] > 0].sort_values("Adult", ascending=False).head(20)
        ac_m = ac.melt(id_vars="Speciality", value_vars=["Adult","Child"],
                       var_name="Type", value_name="Patients")

        fig7 = px.bar(ac_m, x="Speciality", y="Patients", color="Type",
                      color_discrete_map={"Adult":"#1A56DB","Child":"#E02424"},
                      template=T, barmode="group",
                      labels={"Patients":"Patients waiting"})
        fig7.update_layout(height=440, xaxis=dict(tickangle=-35),
                           yaxis=dict(tickformat=","),
                           legend=dict(orientation="h", yanchor="bottom", y=1.02))
        st.plotly_chart(fig7, use_container_width=True)
    else:
        st.info("Apply 'All' patient type filter to see the adult/child split.")

# ── Footer ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.caption("Data: NTPF Open Data · `OpenData_OPNational02_2025.csv` · "
           "Outpatient waiting list by speciality · Jan–Dec 2025")
