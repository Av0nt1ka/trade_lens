"""Look and shared pieces for every page."""
import html
import json
import altair as alt
import pandas as pd
import streamlit as st
import core

PINK, ROSE, GRID, MUTED, BG = "#EC5C9C", "#A8356B", "#2E1D25", "#B08C9C", "#0C0709"


@st.cache_data
def data():
    return core.load()


D = data()
YEARS = sorted(D["Year"].unique())
COUNTRIES = D.groupby("Country")["usd"].sum().sort_values(ascending=False).index.tolist()
COMMODITIES = D.groupby("Commodity")["usd"].sum().sort_values(ascending=False).index.tolist()



def css():
    st.markdown(f"""<style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');
.stApp {{background:
  radial-gradient(900px 500px at 85% -5%, rgba(255,90,160,.17), transparent 65%),
  radial-gradient(700px 500px at -5% 35%, rgba(168,53,107,.16), transparent 65%), {BG};
  color:#F8E9EF;}}
.stApp p, .stApp label, .stApp input, .stApp button, .stApp li, .stApp a {{font-family:'IBM Plex Sans', system-ui, sans-serif !important;}}
header[data-testid="stHeader"] {{background:rgba(12,7,9,.96);}}
.block-container {{padding:4.6rem 2rem 3rem; max-width:1320px; animation:rise .25s ease-out both;}}
@keyframes rise {{from {{opacity:0;}} to {{opacity:1;}}}}
.stApp h1, .stApp h2 {{font-family:'IBM Plex Sans', system-ui, sans-serif !important; color:#F4ECEF; font-weight:600; letter-spacing:-.01em;}}
.stApp h3 {{font-family:'IBM Plex Sans', system-ui, sans-serif !important; font-size:1.25rem; color:#FFC4DC; font-weight:600; padding:0; margin:1.4rem 0 .5rem;}}
.eyebrow {{display:inline-flex; gap:10px; align-items:center; border:1px solid rgba(255,127,181,.35); background:rgba(255,127,181,.09);
  border-radius:9px; padding:5px 14px; font:600 .74rem 'IBM Plex Sans',sans-serif; color:#FFA8CC; margin-bottom:4px; flex-wrap:wrap;}}
.eyebrow i {{width:6px; height:6px; border-radius:50%; background:#FF7FB5;}}
.strip {{display:grid; grid-template-columns:repeat(auto-fit,minmax(190px,1fr)); gap:14px; margin:8px 0 14px;}}
.cell {{padding:16px 20px; border-radius:12px; background:linear-gradient(160deg, rgba(255,127,181,.11), rgba(255,127,181,.03));
  border:1px solid rgba(255,127,181,.18); transition:transform .25s, border-color .25s, box-shadow .25s;}}
.cell:hover {{transform:translateY(-3px); border-color:rgba(255,127,181,.55); box-shadow:0 14px 34px rgba(255,70,140,.14);}}
.cell small {{display:block; color:{MUTED}; font:600 .72rem 'IBM Plex Sans',sans-serif;}}
.cell b {{font:600 1.7rem 'IBM Plex Mono',monospace; color:#FFF0F6;}}
.cell span {{font:600 .74rem 'IBM Plex Sans',sans-serif; margin-left:8px;}}
.up {{color:#6FD39B;}} .down {{color:#FF8A7A;}}
.stButton button, .stDownloadButton button {{border-radius:9px; border:1px solid rgba(255,127,181,.25); background:rgba(255,127,181,.07);
  color:#FFC4DC; min-height:38px; font-weight:600; transition:all .2s;}}
.stButton button:hover, .stDownloadButton button:hover {{border-color:#FF7FB5; color:#fff; transform:translateY(-2px);}}
.stButton button[data-testid="stBaseButton-primary"] {{background:#FF7FB5; color:#1B0A12; border-color:#FF7FB5;}}
[data-testid="stPageLink"] a {{border-radius:12px; border:1px solid rgba(255,127,181,.22); background:rgba(255,127,181,.07);
  padding:14px 18px; transition:all .25s;}}
[data-testid="stPageLink"] a:hover {{background:rgba(255,127,181,.16); border-color:#FF7FB5; transform:translateY(-3px);}}
[data-testid="stPageLink"] p {{font-weight:700; color:#FFD7E8;}}
[data-baseweb="select"] > div, .stTextInput [data-baseweb="input"], .stNumberInput [data-baseweb="input"] {{border-radius:14px !important;}}
[data-testid="stDataFrame"], [data-testid="stExpander"] details {{border-radius:12px; overflow:hidden;}}
[data-testid="stExpander"] details {{border:1px solid rgba(255,127,181,.2); background:rgba(255,127,181,.04);}}
iframe {{border-radius:14px;}}
.ticker {{display:flex; flex-wrap:wrap; justify-content:space-between; gap:4px 16px; border-top:1px solid rgba(255,127,181,.18); border-bottom:1px solid rgba(255,127,181,.18); padding:8px 0;}}
.ticker span {{font:500 .71rem 'IBM Plex Mono',monospace; color:#B7A0AB;}}
.ticker b {{color:#FF9CC6; font-weight:600;}}
[data-baseweb="tab-list"] {{gap:6px;}}
[data-testid="stTopNav"] > div:has(a[href$="/globe"]) {{order:4 !important;}}
[data-testid="stTopNav"] > div:has(a[href$="/globe"]) ~ div:nth-child(5) {{order:5 !important;}}
.foot {{color:{MUTED}; font:500 .75rem 'IBM Plex Sans',sans-serif; border-top:1px solid rgba(255,127,181,.15); margin-top:34px; padding-top:12px;}}
@media (prefers-reduced-motion: reduce) {{.block-container {{animation:none;}} * {{transition:none !important;}}}}
</style>""", unsafe_allow_html=True)


def bar(left, right):
    st.markdown(f"<div class='eyebrow'><i></i>{html.escape(left.title())}<span style='opacity:.65'>{html.escape(right)}</span></div>",
                unsafe_allow_html=True)


def foot():
    st.markdown("<div class='foot'>Trade Lens, built by Avantika. Check figures at source before citing.</div>",
                unsafe_allow_html=True)


def money(v):
    a = abs(v)
    if a >= 1e9:
        return f"{'-' if v < 0 else ''}${a / 1e9:,.1f}bn"
    return f"{'-' if v < 0 else ''}${a / 1e6:,.0f}m"


def strip(cells):
    """cells: (label, value, percentage change or None)."""
    out = ""
    for label, value, pct in cells:
        move = ""
        if pct is not None and pd.notna(pct):
            move = f"<span class='{'up' if pct >= 0 else 'down'}'>{pct:+.1f}% YoY</span>"
        out += f"<div class='cell'><small>{html.escape(label)}</small><b>{html.escape(value)}</b>{move}</div>"
    st.markdown(f"<div class='strip'>{out}</div>", unsafe_allow_html=True)


def table(df, money_cols=(), pct_cols=(), share_cols=(), height=None, rename=None, index=True):
    show = df.copy()
    config = {}
    for c in money_cols:
        show[c] = show[c] / 1e6
        config[c] = st.column_config.NumberColumn(f"{(rename or {}).get(c, c)} (US$ m)", format="%,.1f")
    for c in share_cols:
        show[c] = show[c] * 100
        config[c] = st.column_config.NumberColumn(f"{(rename or {}).get(c, c)} %", format="%.1f")
    for c in pct_cols:
        config[c] = st.column_config.NumberColumn((rename or {}).get(c, c), format="%+.1f")
    for c, label in (rename or {}).items():
        config.setdefault(c, st.column_config.Column(label))
    show.columns = [str(c) for c in show.columns]
    config = {str(k): v for k, v in config.items()}
    args = dict(column_config=config, width="stretch", hide_index=not index)
    if height:
        args["height"] = height
    st.dataframe(show, **args)


def style(chart, height):
    return (chart.properties(height=height, background="transparent")
            .configure_view(stroke=None)
            .configure_axis(labelColor=MUTED, titleColor=MUTED, gridColor=GRID, domainColor=GRID,
                            labelFont="IBM Plex Sans", titleFont="IBM Plex Sans", labelLimit=230)
            .configure_legend(labelColor="#F8E9EF", title=None, orient="top", labelFont="IBM Plex Sans"))


def flows_chart(d, height=230):
    t = d.groupby(["Year", "Type"], as_index=False)["usd"].sum()
    t["US$ bn"] = t["usd"] / 1e9
    c = alt.Chart(t).mark_bar(cornerRadiusEnd=7).encode(
        x=alt.X("Year:O", title=None, axis=alt.Axis(labelAngle=0)), xOffset=alt.XOffset("Type:N"),
        y=alt.Y("US$ bn:Q"),
        color=alt.Color("Type:N", scale=alt.Scale(domain=["Export", "Import"], range=[PINK, ROSE])),
        tooltip=["Year", "Type", alt.Tooltip("US$ bn:Q", format=",.2f")])
    st.altair_chart(style(c, height), width="stretch", theme=None)


def bars(series, colour, height=260):
    t = series.head(10).rename("v").reset_index()
    t.columns = ["name", "v"]
    t["US$ bn"] = t["v"] / 1e9
    c = alt.Chart(t).mark_bar(color=colour, cornerRadiusEnd=7).encode(
        y=alt.Y("name:N", sort="-x", title=None), x=alt.X("US$ bn:Q"),
        tooltip=["name", alt.Tooltip("US$ bn:Q", format=",.2f")])
    st.altair_chart(style(c, height), width="stretch", theme=None)


def download(df, name):
    st.download_button("EXPORT CSV", df.to_csv().encode(), file_name=name, mime="text/csv")




@st.cache_data
def latest():
    return json.loads((core.DATA / "latest.json").read_text())


def plot(fig, height=460, legend=False, left=70):
    """Shared dressing for every plotly chart."""
    fig.update_layout(height=height, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="IBM Plex Sans, sans-serif", color="#EBDDE3", size=12),
                      margin=dict(l=left, r=16, t=24, b=56), showlegend=legend,
                      hoverlabel=dict(bgcolor="#1A1217", bordercolor=PINK, font_family="IBM Plex Sans"))
    fig.update_xaxes(gridcolor=GRID, zerolinecolor="#5A3B49", automargin=True)
    fig.update_yaxes(gridcolor=GRID, zerolinecolor="#5A3B49", automargin=True)
    st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})
