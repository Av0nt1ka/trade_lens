import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import core
from ui import *

L = pd.read_csv(core.DATA / "long.csv")
series = {n: g.set_index("year")["value"] for n, g in L.groupby("name", sort=False)}
EVENTS = {1991: "Reforms begin", 2008: "Global financial crisis", 2020: "Covid-19"}

bar("LONG VIEW", "World Bank, 1990 to 2025")
st.title("Thirty-five years of opening up")
exp, imp = series["Exports of goods and services (% of GDP)"], series["Imports of goods and services (% of GDP)"]
strip([("TRADE AS % OF GDP, 1990", f"{exp[1990] + imp[1990]:.1f}%", None),
       ("TRADE AS % OF GDP, 2025", f"{exp[2025] + imp[2025]:.1f}%", None),
       ("MERCHANDISE EXPORTS, 2025 VS 1990", f"{series['Merchandise exports (US$)'][2025] / series['Merchandise exports (US$)'][1990]:.0f}x", None),
       ("REMITTANCES, 2025", money(series["Remittances received (US$)"][2025]), None)])

picks = st.multiselect("Series", list(series), max_selections=4,
                       default=["Exports of goods and services (% of GDP)", "Imports of goods and services (% of GDP)"])
a, b = st.columns([3, 1])
years = a.slider("Years", 1990, 2025, (1990, 2025))
index = b.toggle("Index to first year = 100", False)
if picks:
    units = {("% of GDP" if "% of GDP" in p else "US$" if "(US$)" in p else "rupees") for p in picks}
    if len(units) > 1 and not index:
        index = True
        st.info("These series use different units, so they're shown as an index (first year = 100).")
    if index and any("Current account" in p for p in picks):
        st.warning("The current account crosses zero, so it can't be indexed. View it on its own.")
        picks = [p for p in picks if "Current account" not in p]
        index = len(picks) > 0 and index
    fig = go.Figure()
    for name, colour in zip(picks, [PINK, "#FFD7E8", ROSE, "#9A8FA6"]):
        s = series[name].loc[years[0]:years[1]]
        if index and len(s):
            s = s / s.iloc[0] * 100
        elif "(US$)" in name:
            s = s / 1e9
        fig.add_trace(go.Scatter(x=s.index, y=s.values, name=name, mode="lines", line=dict(color=colour, width=3),
                                 hovertemplate=f"{name}<br>%{{x}}: %{{y:,.1f}}<extra></extra>"))
    for y, label in EVENTS.items():
        if years[0] <= y <= years[1]:
            fig.add_vline(x=y, line=dict(color="#6E4A5A", dash="dot", width=1))
            fig.add_annotation(x=y, y=1.02, yref="paper", text=label, showarrow=False, font=dict(color="#B08C9C", size=11))
    fig.update_layout(legend=dict(orientation="h", y=-0.12), hovermode="x unified")
    if not index and "US$" in units:
        fig.update_yaxes(title="US$ bn")
    plot(fig, 500, legend=True)
    st.download_button("Download these series", L[L["name"].isin(picks)].to_csv(index=False), "india_long_run.csv", "text/csv")
st.caption("Source: World Bank World Development Indicators (CC BY 4.0), retrieved 22 December 2026. "
           "Years follow the World Bank's reporting, which for India can mean the fiscal year, so don't line them up with the terminal's calendar years.")
foot()
