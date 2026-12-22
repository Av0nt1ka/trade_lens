import streamlit as st
from ui import *

bar("LIBRARY", "PLAIN EXPLANATIONS AND PRIMARY SOURCES")
st.title("Read this before you quote a number")

NOTES = {
    "Calendar year and financial year": "The terminal uses January to December. Official monthly releases usually report April to March. Never set one beside the other as if they match.",
    "FTA, CEPA, CETA, ECTA": "All are trade agreements. FTA mostly names the tariff deal. CEPA and CETA usually cover more, such as services and investment. ECTA has been used for an early, narrower package. Read the text, not the label.",
    "Rules of origin": "A lower tariff applies only to goods that count as made in the partner country. These rules stop a third country from routing goods through a partner.",
    "Tariffs and who pays": "A tariff is charged to the importer. How much reaches buyers, and how much the exporter absorbs, depends on the market. The scenario screen asks you to choose this.",
    "Elasticity": "How strongly quantity reacts to price. An elasticity of 2 means a 1% higher price cuts demand by about 2%. It differs by product, so test several values.",
    "HHI (concentration)": "Square each partner's percentage share and add them up. One supplier scores 10,000. Many small ones score close to 0.",
    "Why two sources disagree": "Revisions, timing, valuation and re-exports all differ between datasets. Say which source you used and when you took it.",
}
for title, text in NOTES.items():
    with st.expander(title):
        st.write(text)

st.subheader("Primary sources")
st.markdown("- [Trade statistics, Department of Commerce](https://tradestat.commerce.gov.in): commodity and country tables\n"
            "- [DGFT](https://www.dgft.gov.in): foreign trade policy and agreements\n"
            "- [RBI](https://www.rbi.org.in): balance of payments, services, reserves\n"
            "- [PIB](https://www.pib.gov.in): monthly trade releases\n"
            "- [UN Comtrade](https://comtradeplus.un.org): compare across countries\n"
            "- [WTO](https://www.wto.org): tariffs and disputes")

st.subheader("Research questions worth taking up")
st.markdown("1. Which imports lean on one supplier, and has that changed since 2022?\n"
            "2. Once a new agreement is in force, do exports of the covered goods grow faster than the rest?\n"
            "3. How much of the goods deficit is oil and gold, and what's left without them?\n"
            "4. Which export sectors are most exposed to one market's tariff?")
foot()
