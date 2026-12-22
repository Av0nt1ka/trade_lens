import streamlit as st
from ui import css

st.set_page_config(page_title="Trade Lens | India", page_icon=":material/public:", layout="wide")


def p(file, title, icon, **kw):
    return st.Page(f"views/{file}.py", title=title, icon=f":material/{icon}:", **kw)


page = st.navigation({
    "": [p("brief", "Brief", "auto_awesome", default=True),
         p("globe", "Globe", "public")],   # ui.css() moves this tab to sit before Reference
    "Explore": [p("terminal", "Terminal", "query_stats"),
                p("structure", "Structure", "account_tree"), p("analytics", "Analysis", "scatter_plot"),
                p("compare", "Compare", "compare_arrows")],
    "Economy": [p("longview", "Long view", "timeline"), p("balance", "Balance", "account_balance"),
                p("policy", "Policy", "handshake")],
    "Reference": [p("library", "Library", "menu_book"), p("method", "Method", "rule")],
}, position="top")
css()
page.run()
