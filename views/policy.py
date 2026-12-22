import pandas as pd
import streamlit as st
import core
from ui import *

A = pd.read_csv(core.DATA / "agreements.csv").fillna("")
bar("TRADE POLICY", f"STATUS AS CHECKED {latest()['as_of'].upper()}")
st.title("Who India has a deal with")
st.markdown("Announced, signed and in force are three different things. Tariffs don't change for traders until a deal is in force.")

stages = st.multiselect("Stage", sorted(A.stage.unique()), default=sorted(A.stage.unique()))
show = A[A.stage.isin(stages)]
st.dataframe(show[["partner", "agreement", "stage", "date"]].rename(columns=str.title), width="stretch", hide_index=True)
if show.empty:
    st.stop()

name = st.selectbox("Look at one partner", show.partner)
r = show[show.partner == name].iloc[0]
members = r.members.split(";")
year = YEARS[-1]
Y = D[(D.Year == year) & D.Country.isin(members)]
x, m = Y[Y.Type == "Export"], Y[Y.Type == "Import"]
all_year = D[D.Year == year]

st.subheader(f"{r.partner}: {r.agreement}")
st.markdown(f"**{r.stage}.** {r.date}. {r.note}  \n[Source]({r.source})")
strip([(f"INDIA'S EXPORTS {year}", money(x.usd.sum()), None),
       (f"IMPORTS {year}", money(m.usd.sum()), None),
       ("BALANCE", money(x.usd.sum() - m.usd.sum()), None),
       ("SHARE OF INDIA'S EXPORTS", f"{x.usd.sum() / all_year[all_year.Type == 'Export'].usd.sum() * 100:.1f}%", None)])
a, b = st.columns(2)
for col, part, label in ((a, x, "India's main exports"), (b, m, "India's main imports")):
    with col:
        st.subheader(label)
        table(core.ranked(part, "Commodity").head(10), money_cols=["usd"], share_cols=["share"],
              rename={"usd": "Value", "share": "Share"})
st.caption(f"Trade figures are {year} and come before several of these deals took effect. They're a baseline, not the deal's impact.")
foot()
