import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import streamlit as st
import core
from ui import *

bar("STRUCTURE", "How India's trade is put together")
st.title("Follow the money")
year = st.segmented_control("Year", [int(y) for y in YEARS], default=int(YEARS[-1])) or int(YEARS[-1])
Y = D[D["Year"] == year]
flow_tab, map_tab = st.tabs(["Flow diagram", "Commodity map"])

with flow_tab:
    a, b = st.columns([3, 1])
    view = a.radio("Show", ["Suppliers, India, markets", "What India sells, and to whom", "Who sells India what"], horizontal=True)
    n = b.slider("Names per column", 4, 15, 8)
    exp, imp = Y[Y["Type"] == "Export"], Y[Y["Type"] == "Import"]
    links = []   # (left column, name), (right column, name), value
    if view.startswith("Suppliers"):
        for name, v in core.top_and_rest(imp.groupby("Country")["usd"].sum(), n).items():
            links.append(((0, name), (1, "India"), v))
        for name, v in core.top_and_rest(exp.groupby("Country")["usd"].sum(), n).items():
            links.append(((1, "India"), (2, name), v))
    else:
        part, left, right = (exp, "Commodity", "Country") if view.startswith("What") else (imp, "Country", "Commodity")
        tops = {col: part.groupby(col)["usd"].sum().nlargest(n).index for col in (left, right)}
        p = part.assign(**{col: part[col].where(part[col].isin(tops[col]), f"All other {'countries' if col == 'Country' else 'goods'}")
                           for col in (left, right)})
        for (l, r), v in p.groupby([left, right])["usd"].sum().items():
            links.append(((0, l), (1, r), v))
    nodes = list(dict.fromkeys([x for l, r, _ in links for x in (l, r)]))
    index = {k: i for i, k in enumerate(nodes)}
    fig = go.Figure(go.Sankey(
        arrangement="snap",
        node=dict(label=[k[1] for k in nodes], pad=14, thickness=14, line=dict(width=0),
                  color=["#F4A9C7" if k[1] == "India" else PINK if k[0] else ROSE for k in nodes],
                  hovertemplate="%{label}<br>US$ %{value:,.0f}<extra></extra>"),
        link=dict(source=[index[l] for l, _, _ in links], target=[index[r] for _, r, _ in links],
                  value=[v for *_, v in links], color="rgba(232,99,156,0.22)",
                  hovertemplate="%{source.label} to %{target.label}<br>US$ %{value:,.0f}<extra></extra>")))
    plot(fig, 620, left=10)
    st.caption("Band width shows value. Hover over a band or a name. Drag names to rearrange them.")

with map_tab:
    flow = st.radio("Basket", ["Export", "Import"], horizontal=True)
    part = Y[Y["Type"] == flow]
    top = part.groupby("Commodity")["usd"].sum().nlargest(40).index
    p = part[part["Commodity"].isin(top)]
    keep = p.groupby(["Commodity", "Country"])["usd"].sum()
    rows = [(c, k, v) for c in top for k, v in core.top_and_rest(keep.loc[c], 8).items()]
    t = pd.DataFrame(rows, columns=["Commodity", "Country", "usd"])
    fig = px.treemap(t, path=[px.Constant(f"India's top 40 {flow.lower()}s"), "Commodity", "Country"], values="usd")
    fig.update_traces(marker=dict(cornerradius=6, line=dict(color="#0C0709", width=2)),
                      hovertemplate="%{label}<br>US$ %{value:,.0f}<br>%{percentParent:.1%} of parent<extra></extra>",
                      textinfo="label+percent parent")
    fig.update_layout(treemapcolorway=["#B13B70", "#8E2F5A", "#C94F85", "#74284A", "#A8356B"])
    plot(fig, 640, left=10)
    st.caption("Click a commodity to open it and see its partners. Click the bar at the top to go back.")
foot()
