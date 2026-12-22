import pandas as pd
import streamlit as st
import core
from ui import *

bar("METHOD", "SOURCES, FORMULAS, LIMITS")
st.subheader("Source")
st.markdown("Directorate General of Commercial Intelligence and Statistics (DGCI&S), as compiled in "
            "[Vonter/india-export-import](https://github.com/Vonter/india-export-import). "
            "Calendar years, US$, merchandise only. Country and commodity groupings follow the source.")
st.subheader("Reconciliation against UN Comtrade")
check = pd.read_csv(core.DATA / "comtrade_check.csv").rename(columns={"usd": "comtrade"})
ours = D.groupby(["Year", "Type"], as_index=False)["usd"].sum()
rec = ours.merge(check, on=["Year", "Type"], how="left")
rec["gap"] = (rec["usd"] / rec["comtrade"] - 1) * 100
table(rec, money_cols=["usd", "comtrade"], pct_cols=["gap"], index=False,
      rename={"usd": "This terminal", "comtrade": "UN Comtrade", "gap": "Gap %"})
st.caption("Comtrade figures were saved when this was built. Sources revise and define totals differently, so check the gap before quoting a number.")
st.subheader("Definitions")
st.markdown("- **HHI**: sum of squared percentage shares, 0 to 10,000.\n"
            "- **Balance**: exports minus imports.\n"
            "- **Tariff scenario**: buyer price rises by tariff x pass-through; quantity follows a constant elasticity; India keeps the rest of the price.\n"
            "- **Supplier cut-off**: supplier's sales x cut x (1 - replaced).\n"
            "- **Price shock**: import bill x (1 + price change) ^ (1 - volume response).")
st.subheader("Added measures")
st.markdown("- **Growth a year**: compound annual growth between the first and chosen year.\n"
            "- **Trade overlap (Grubel-Lloyd)**: 1 - |exports - imports| / (exports + imports).\n"
            "- **Long view**: World Bank World Development Indicators, CC BY 4.0.")
st.subheader("What this can't do")
st.markdown("No services trade, no monthly data, no tariff lines, no quantities, no live prices. "
            "Scenarios are single-step arithmetic with no exchange-rate or supply-chain effects. "
            "The globe shows yearly trade values, not ship positions. Latest figures and deal statuses were typed in by hand from the linked sources. Built with AI assistance.")

foot()
