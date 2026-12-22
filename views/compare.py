import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import core
from ui import *

bar("COMPARE", "Up to four partners side by side")
st.title("Put partners next to each other")
picks = st.multiselect("Countries", COUNTRIES, default=["United States", "China", "UAE"], max_selections=4)
if not picks:
    st.info("Pick at least one country.")
    st.stop()
measure = st.segmented_control("Measure", ["Export", "Import", "Balance"], default="Export") or "Export"
colours = [PINK, "#FFD7E8", ROSE, "#9A8FA6"]
fig = go.Figure()
summary = []
for name, colour in zip(picks, colours):
    t = core.totals(D[D["Country"] == name]).reindex(YEARS, fill_value=0)
    fig.add_trace(go.Scatter(x=[str(y) for y in YEARS], y=t[measure] / 1e9, name=name, mode="lines+markers",
                             line=dict(color=colour, width=3, shape="spline", smoothing=.6), marker=dict(size=9),
                             hovertemplate=f"{name}<br>%{{x}}: US$ %{{y:.1f}}bn<extra></extra>"))
    last, first = t.loc[YEARS[-1]], t.loc[YEARS[0]]
    summary.append({"Country": name, "Exports US$ bn": last.Export / 1e9, "Imports US$ bn": last.Import / 1e9,
                    "Balance US$ bn": last.Balance / 1e9,
                    "Export growth % a year": core.cagr(first.Export, last.Export, len(YEARS) - 1),
                    "Import growth % a year": core.cagr(first.Import, last.Import, len(YEARS) - 1)})
fig.update_layout(legend=dict(orientation="h", y=1.14))
fig.update_yaxes(title="US$ bn")
fig.update_xaxes(type="category")
plot(fig, 420, legend=True)
st.subheader(f"{YEARS[-1]} at a glance")
st.dataframe(pd.DataFrame(summary).set_index("Country").round(1), width="stretch")

st.subheader("Take a brief with you")
a, b = st.columns([3, 1], vertical_alignment="bottom")
who = a.selectbox("Country brief", picks)
b.download_button("Download brief", core.country_brief(D, who, int(YEARS[-1])),
                  f"India_{who.replace(' ', '_')}_trade_brief.html", "text/html", width="stretch")
st.caption("Opens in any browser. Use Print, then Save as PDF.")
foot()
