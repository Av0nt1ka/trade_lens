import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
import core
from ui import *

bar("ANALYSIS", "Screens built from DGCI&S data")
st.title("Where the pressure is")
year = st.segmented_control("Year", [int(y) for y in YEARS[1:]], default=int(YEARS[-1])) or int(YEARS[-1])
base = int(YEARS[0])
t1, t2, t3, t4 = st.tabs(["Export momentum", "Import dependency", "Two-way trade", "Concentration"])


def bubbles(x, y, names, size, custom, hover, xtitle, ytitle, cut=None):
    fig = go.Figure(go.Scatter(x=x, y=y, mode="markers", text=names, customdata=custom, hovertemplate=hover,
                               marker=dict(size=np.sqrt(size / size.max()) * 55 + 7, color=PINK, opacity=.62,
                                           line=dict(width=1, color="#FFD7E8"))))
    if cut is not None:
        fig.add_vline(x=cut, line=dict(color="#B08C9C", dash="dot", width=1))
    fig.update_xaxes(title=xtitle)
    fig.update_yaxes(title=ytitle, type="log", dtick=1)
    plot(fig, 540)


with t1:
    floor = st.slider("Ignore exports smaller than (US$ m)", 100, 5000, 1000, 100)
    g = core.growth_table(D, "Export", year, base)
    g = g[g[year] >= floor * 1e6]
    bubbles(g["cagr"].clip(-40, 60), g[year] / 1e9, g.index, g[year], g["cagr"],
            "<b>%{text}</b><br>US$ %{y:.1f}bn<br>%{customdata:+.1f}% a year<extra></extra>",
            f"Compound annual growth, {base} to {year} (%)", "Exports, US$ bn (log scale)", cut=0)
    st.caption("Right of the dotted line is growing. High and right is large and growing. Growth above 60% or below -40% is drawn at the edge. Values are current dollars, so prices move them too.")
    a, b = st.columns(2)
    for col, label, part in ((a, "Fastest risers", g.nlargest(8, "cagr")), (b, "Fastest fallers", g.nsmallest(8, "cagr"))):
        with col:
            st.subheader(label)
            table(part[[year, "cagr"]], money_cols=[year], pct_cols=["cagr"], rename={year: "Value", "cagr": "% a year"})

with t2:
    dep = core.dependency(D, year)
    dep = dep[dep["imports"] >= 500e6]
    bubbles(dep["top_share"] * 100, dep["imports"] / 1e9, dep.index, dep["imports"], dep["top_supplier"],
            "<b>%{text}</b><br>US$ %{y:.1f}bn<br>%{x:.0f}% from %{customdata}<extra></extra>",
            "Share held by the largest supplier (%)", "Imports, US$ bn (log scale)", cut=50)
    st.caption("Imports above US$500m. Right of the line, one country supplies more than half.")

with t3:
    o = core.overlap(D, year)
    head = o.head(25).sort_values("overlap")
    strip([("WEIGHTED TRADE OVERLAP", f"{(o['overlap'] * o['total']).sum() / o['total'].sum():.2f}", None),
           ("MOSTLY ONE-WAY (BELOW 0.2)", f"{(o['overlap'] < .2).sum()}", None),
           ("STRONGLY TWO-WAY (ABOVE 0.8)", f"{(o['overlap'] > .8).sum()}", None)])
    fig = go.Figure(go.Bar(x=head["overlap"], y=head.index, orientation="h", marker=dict(color=PINK, cornerradius=6),
                           customdata=np.stack([head["Export"] / 1e9, head["Import"] / 1e9], axis=1),
                           hovertemplate="<b>%{y}</b><br>overlap %{x:.2f}<br>exports US$ %{customdata[0]:.1f}bn<br>imports US$ %{customdata[1]:.1f}bn<extra></extra>"))
    plot(fig, 640, left=300)
    st.caption("Grubel-Lloyd index for the 25 largest commodity groups: 1 means India sells about as much as it buys. "
               "Broad groups overstate overlap, because different products sit inside one name.")

with t4:
    rows = [{"Year": int(y), "Series": f"{f} {by}", "HHI": core.hhi(D[(D.Year == y) & (D.Type == f)], col)}
            for y in YEARS for f in ("Export", "Import") for col, by in (("Country", "partners"), ("Commodity", "goods"))]
    h = pd.DataFrame(rows)
    fig = go.Figure()
    for (name, part), colour, dash in zip(h.groupby("Series", sort=False), [PINK, "#FFD7E8", ROSE, "#9A8FA6"], ["solid", "dash", "solid", "dash"]):
        fig.add_trace(go.Scatter(x=part["Year"].astype(str), y=part["HHI"], name=name, mode="lines+markers",
                                 line=dict(color=colour, dash=dash, width=2.5), marker=dict(size=9)))
    fig.update_layout(legend=dict(orientation="h", y=1.14))
    fig.update_xaxes(type="category")
    plot(fig, 420, legend=True)
    st.dataframe(h.pivot(index="Year", columns="Series", values="HHI").round(0), width="stretch")
    st.caption("Higher means fewer hands.")
foot()
