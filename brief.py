import streamlit as st
import streamlit.components.v1 as components
import core
from ui import *

L = latest()
rows = {r["period"]: r for r in L["trade"]["rows"]}
now, before = rows["Apr-Nov 2026"], rows["Apr-Nov 2025"]
month, month_before = rows["Nov 2026"], rows["Nov 2025"]


def pct(a, b):
    return (a / b - 1) * 100


gap_now, gap_before = month["goods_m"] - month["goods_x"], month_before["goods_m"] - month_before["goods_x"]
HERO = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
@import url('https://fonts.googleapis.com/css2?family=IBM+Plex+Sans:wght@400;500;600;700&family=IBM+Plex+Mono:wght@400;500;600&display=swap');
*{margin:0;padding:0;box-sizing:border-box}
body{background:transparent;color:#F8E9EF;font-family:'IBM Plex Sans',system-ui,sans-serif;height:100vh;display:flex;flex-direction:column;justify-content:center;overflow:hidden}
.tag{font-size:13px;font-weight:700;color:#FF9CC6;margin-bottom:14px}
h1{font-family:'IBM Plex Sans',system-ui,sans-serif;font-size:clamp(34px,8vw,58px);line-height:1.06;color:#FFE1EE;letter-spacing:-.015em}
h1 em{font-style:normal;color:#FF8FC0}
p{font-size:16px;line-height:1.65;color:#D9BFCB;margin:18px 0 24px;max-width:520px}
.big{display:inline-block;border-radius:14px;padding:18px 26px;background:rgba(255,127,181,.1);border:1px solid rgba(255,127,181,.28);align-self:flex-start}
.big small{display:block;font-size:12px;font-weight:700;color:#B08C9C}
.big b{font-family:'IBM Plex Mono',monospace;font-weight:500;font-size:42px;color:#fff}
.big span{display:block;font-size:13px;color:#FFA8CC}
</style></head><body>
<div class="tag">For students and researchers</div>
<h1 style="animation-delay:.08s">India buys more<br>than it sells.<br><em>See exactly where.</em></h1>
<p style="animation-delay:.18s">What India trades, with whom, what the latest official releases say, and which deals are actually in force.</p>
<div class="big"><small>Goods deficit, November 2026</small><b>$GAPbn</b><span>WAS a year earlier</span></div>
</body></html>"""

MAP = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
*{margin:0;padding:0}
body{height:100vh;overflow:hidden;background:radial-gradient(closest-side,rgba(236,92,156,.16),transparent);font-family:'IBM Plex Sans',system-ui,sans-serif}
svg{width:100%;height:100%;display:block}
text{font-size:11px;font-weight:600;fill:#F8E9EF;paint-order:stroke;stroke:#0C0709;stroke-width:3px}
.p circle{fill:#fff}
.p .halo{fill:#fff;opacity:.14;transition:opacity .2s}
.p:hover .halo{opacity:.45}
</style></head><body>SVG</body></html>"""

latest_year = D[D["Year"] == YEARS[-1]]
items = []
for flow, word in (("Export", "sells to"), ("Import", "buys from")):
    for name, r in core.ranked(latest_year[latest_year["Type"] == flow], "Country").head(3).iterrows():
        items.append(f"<span>India {word} {name} <b>{money(r.usd)}</b></span>")
st.markdown(f"<div class='ticker' aria-label='Largest partners in {YEARS[-1]}'>{''.join(items)}</div>",
            unsafe_allow_html=True)

left, right = st.columns([1, 1], vertical_alignment="center")
with left:
    components.html(HERO.replace("GAP", f"{gap_now:.2f}").replace("WAS", f"${gap_before:.2f}bn"), height=500)
with right:
    components.html(MAP.replace("SVG", (core.DATA.parent / "assets" / "india.svg").read_text(encoding="utf-8")), height=540)
    st.caption("India's main sea ports. Boundary: Natural Earth, India point of view.")
a, b = st.columns(2)
a.page_link("views/analytics.py", label="See where the pressure is", icon=":material/scatter_plot:", width="stretch")
b.page_link("views/terminal.py", label="Search the data", icon=":material/query_stats:", width="stretch")

st.subheader("Goods, November 2026")
strip([("EXPORTS", f"${month['goods_x']:.2f}bn", pct(month["goods_x"], month_before["goods_x"])),
       ("IMPORTS", f"${month['goods_m']:.2f}bn", pct(month["goods_m"], month_before["goods_m"])),
       ("GOODS DEFICIT", f"${month['goods_m'] - month['goods_x']:.2f}bn", None),
       ("GOODS + SERVICES DEFICIT", f"${month['goods_m'] + month['serv_m'] - month['goods_x'] - month['serv_x']:.2f}bn", None)])

a, b = st.columns([3, 2])
with a:
    st.subheader("What the numbers say")
    st.markdown(
        f"Imports are running well ahead of exports. In April to November 2026, goods exports grew "
        f"**{pct(now['goods_x'], before['goods_x']):.1f}%** and goods imports **{pct(now['goods_m'], before['goods_m']):.1f}%**. "
        f"The goods gap reached **${now['goods_m'] - now['goods_x']:.1f}bn**.\n\n"
        f"Services soften it. India ran a services surplus of **${now['serv_x'] - now['serv_m']:.1f}bn** over the same months, "
        f"which is why the combined deficit is far smaller than the goods one.\n\n"
        "Don't read one month as a trend. Oil and gold can swing a single print hard.")
    st.caption(f"Source: Ministry of Commerce and Industry, released {L['trade']['released']}. "
               f"Services figures are estimates. [Release]({L['trade']['source']})")
with b:
    st.subheader("Policy, last few months")
    st.markdown("- **16 Dec**: India-EU FTA signed. Not yet in force.\n"
                "- **14 Dec**: India-US interim deal announced. Not yet in force.\n"
                "- **20 Oct**: India-New Zealand FTA in force.\n"
                "- **15 Jul**: India-UK CETA in force.\n"
                "- **1 Jun**: India-Oman CEPA in force.")
    st.page_link("views/policy.py", label="Open the trade policy tracker")

st.subheader("Where to go")
for col, (path, title, text) in zip(st.columns(4) + st.columns(4), [
        ("views/structure.py", "Structure", "Flow diagrams and a clickable map of the trade basket."),
        ("views/analytics.py", "Analysis", "What is rising, what leans on one supplier, what flows both ways."),
        ("views/compare.py", "Compare", "Partners side by side, with a brief you can download."),
        ("views/longview.py", "Long view", "India's opening up since 1990."),
        ("views/terminal.py", "Terminal", "Countries, commodities, dependency screens and scenarios."),
        ("views/balance.py", "Balance of payments", "Trade balance, current account and what pays for the gap."),
        ("views/library.py", "Library", "Plain explanations and where to find primary data."),
        ("views/globe.py", "Globe", "Who India trades with, on a map you can spin.")]):
    with col:
        st.page_link(path, label=title, width="stretch")
        st.caption(text)
foot()
