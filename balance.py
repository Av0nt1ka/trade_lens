import altair as alt
import pandas as pd
import streamlit as st
from ui import *

L = latest()
T, B = L["trade"], L["bop"]
bar("BALANCE", "MINISTRY OF COMMERCE + RBI")
st.title("What pays for the gap")

st.subheader("Trade balance: goods and services (US$ bn)")
rows = pd.DataFrame(T["rows"]).set_index("period")
out = pd.DataFrame({"Goods exports": rows.goods_x, "Goods imports": rows.goods_m, "Goods balance": rows.goods_x - rows.goods_m,
                    "Services exports": rows.serv_x, "Services imports": rows.serv_m, "Services balance": rows.serv_x - rows.serv_m,
                    "Overall balance": rows.goods_x + rows.serv_x - rows.goods_m - rows.serv_m})
st.dataframe(out.round(2), width="stretch")
st.caption(f"Released {T['released']}. Provisional; services are estimates. [Release]({T['source']})")

st.subheader("Balance of payments (US$ bn, minus = money going out)")
bop = pd.DataFrame(B["rows"], index=B["columns"]).T
st.dataframe(bop.round(1), width="stretch")
st.caption(f"RBI, released {B['released']}. Preliminary. Current account deficit as % of GDP: "
           + ", ".join(f"{c}: {v}%" for c, v in zip(B["columns"], B["cad_gdp"])) + f". [Release]({B['source']})")

pick = st.radio("Period", B["columns"], index=1, horizontal=True)
parts = bop.loc[["Goods, net", "Services, net", "Primary income, net", "Secondary income, net"], pick].reset_index()
parts.columns = ["Part", "US$ bn"]
chart = alt.Chart(parts).mark_bar(cornerRadiusEnd=7).encode(
    y=alt.Y("Part:N", sort=None, title=None), x=alt.X("US$ bn:Q"),
    color=alt.condition(alt.datum["US$ bn"] > 0, alt.value(PINK), alt.value(ROSE)), tooltip=["Part", "US$ bn"])
st.altair_chart(style(chart, 220), width="stretch", theme=None)

st.subheader("Three things people mix up")
a, b, c = st.columns(3)
a.markdown("**Balance of trade**\n\nGoods exports minus goods imports. India runs a deficit here.")
b.markdown("**Current account**\n\nAdds services, income and transfers such as remittances. Far smaller deficit, because services and transfers bring money in.")
c.markdown("**Balance of payments**\n\nThe whole ledger, including investment and loans that finance the current account. Reserves move with the difference.")
foot()
