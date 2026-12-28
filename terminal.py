import html
import pandas as pd
import streamlit as st
import core
from ui import *

S = st.session_state
S.setdefault("screen", "OVR")
S.setdefault("cty", "United States")
S.setdefault("cmd_pick", "PETROLEUM: CRUDE")
S.setdefault("error", "")
CODES = {k: v for k, v in core.SCREENS.items() if k != "NOTES"}


def go(screen):
    S.screen, S.error = screen, ""


def run_command():
    text = S.command
    hit = core.parse(text, COUNTRIES, COMMODITIES)
    if hit and hit[0] in CODES:
        screen, arg = hit
        go(screen)
        if arg:
            S["cty" if screen == "CTY" else "cmd_pick"] = arg
    elif text.strip():
        S.error = f"No match for '{text}'. Try CTY CHINA, CMD GOLD, DEP, SIM or DATA."
    S.command = ""


bar("TERMINAL", f"{CODES[S.screen]}, {YEARS[0]} to {YEARS[-1]}, DGCI&S")
st.title("Ask the data")
cols = st.columns([3] + [1] * len(CODES) + [1.3])
cols[0].text_input("Command", key="command", on_change=run_command, label_visibility="collapsed",
                   placeholder="Search: China, gold, DEP ...")
for col, code in zip(cols[1:], CODES):
    col.button(code, key=f"b_{code}", on_click=go, args=(code,), help=CODES[code], width="stretch",
               type="primary" if S.screen == code else "secondary")
year = cols[-1].selectbox("Year", YEARS, index=len(YEARS) - 1, label_visibility="collapsed")
prev = year - 1 if year - 1 in YEARS else None
if S.error:
    st.warning(S.error)

T = core.totals(D)


def yoy(t, col):
    if prev is None or prev not in t.index or not t.loc[prev, col]:
        return None
    return (t.loc[year, col] / t.loc[prev, col] - 1) * 100


def headline(t):
    strip([("EXPORTS", money(t.loc[year, "Export"]), yoy(t, "Export")),
           ("IMPORTS", money(t.loc[year, "Import"]), yoy(t, "Import")),
           ("BALANCE", money(t.loc[year, "Balance"]), None),
           ("TOTAL TRADE", money(t.loc[year, "Export"] + t.loc[year, "Import"]), None)])


screen = S.screen
Y = D[D["Year"] == year]
EXP, IMP = Y[Y["Type"] == "Export"], Y[Y["Type"] == "Import"]

# ---------- screens
if screen == "OVR":
    headline(T)
    a, b, c = st.columns(3)
    with a:
        st.subheader("Exports and imports")
        flows_chart(D, 260)
    with b:
        st.subheader(f"Top export markets {year}")
        bars(core.ranked(EXP, "Country")["usd"], PINK)
    with c:
        st.subheader(f"Top import sources {year}")
        bars(core.ranked(IMP, "Country")["usd"], ROSE)
    a, b = st.columns(2)
    for col, part, label in ((a, EXP, "Export"), (b, IMP, "Import")):
        with col:
            st.subheader(f"{label} commodities")
            table(core.ranked(part, "Commodity").head(15), money_cols=["usd"], share_cols=["share"],
                  rename={"usd": "Value", "share": "Share"})
    st.subheader("Concentration (HHI, higher = fewer hands)")
    conc = pd.DataFrame([{"Year": y,
                          "Export partners": core.hhi(D[(D.Year == y) & (D.Type == "Export")], "Country"),
                          "Import partners": core.hhi(D[(D.Year == y) & (D.Type == "Import")], "Country"),
                          "Export commodities": core.hhi(D[(D.Year == y) & (D.Type == "Export")], "Commodity"),
                          "Import commodities": core.hhi(D[(D.Year == y) & (D.Type == "Import")], "Commodity")}
                         for y in YEARS]).set_index("Year").round(0)
    st.dataframe(conc, width="stretch")

elif screen in ("CTY", "CMD"):
    is_country = screen == "CTY"
    key, col_name, other = ("cty", "Country", "Commodity") if is_country else ("cmd_pick", "Commodity", "Country")
    pick = st.selectbox("Country" if is_country else "Commodity", COUNTRIES if is_country else COMMODITIES, key=key)
    one = D[D[col_name] == pick]
    t = core.totals(one).reindex(YEARS, fill_value=0)
    headline(t)
    one_y = one[one["Year"] == year]
    x, m = one_y[one_y["Type"] == "Export"], one_y[one_y["Type"] == "Import"]
    share_x = x["usd"].sum() / EXP["usd"].sum() * 100
    share_m = m["usd"].sum() / IMP["usd"].sum() * 100
    strip([("SHARE OF INDIA'S EXPORTS", f"{share_x:.2f}%", None),
           ("SHARE OF INDIA'S IMPORTS", f"{share_m:.2f}%", None),
           (f"EXPORT {other.upper()} HHI", f"{core.hhi(x, other):,.0f}" if len(x) else "-", None),
           (f"IMPORT {other.upper()} HHI", f"{core.hhi(m, other):,.0f}" if len(m) else "-", None)])
    st.subheader(f"{pick}: four-year record")
    flows_chart(one)
    a, b = st.columns(2)
    for col, part, label in ((a, x, "India sells"), (b, m, "India buys")):
        with col:
            st.subheader(f"{label} ({year})")
            if part.empty:
                st.caption("Nothing recorded for this year.")
            else:
                table(core.ranked(part, other), money_cols=["usd"], share_cols=["share"],
                      rename={"usd": "Value", "share": "Share"}, height=420)
    download(one, "trade_lens_extract.csv")

elif screen == "DEP":
    st.subheader(f"Import dependency screen, {year}")
    a, b = st.columns(2)
    floor = a.number_input("Minimum imports (US$ m)", 0, 100000, 500, 100)
    share = b.slider("Top supplier holds at least (%)", 0, 100, 50)
    dep = core.dependency(D, year)
    hit = dep[(dep["imports"] >= floor * 1e6) & (dep["top_share"] >= share / 100)]
    strip([("COMMODITIES FLAGGED", f"{len(hit)}", None), ("IMPORTS COVERED", money(hit["imports"].sum()), None),
           ("SHARE OF IMPORT BILL", f"{hit['imports'].sum() / IMP['usd'].sum() * 100:.1f}%", None)])
    table(hit, money_cols=["imports"], share_cols=["top_share", "next_share"], height=480,
          rename={"imports": "Imports", "top_supplier": "Top supplier", "top_share": "Top share",
                  "next_supplier": "Next supplier", "next_share": "Next share", "suppliers": "Suppliers", "hhi": "HHI"})
    st.caption("A large supplier share is a reason to look closer, not proof of risk. It ignores domestic output, stocks and how fast buyers can switch.")
    download(hit, f"dependency_{year}.csv")

elif screen == "MOV":
    if prev is None:
        st.info(f"Pick a year after {YEARS[0]} to compare with the year before.")
    else:
        a, b = st.columns(2)
        flow = a.radio("Flow", ["Export", "Import"], horizontal=True)
        by = b.radio("By", ["Commodity", "Country"], horizontal=True)
        ch = core.change(D[D["Type"] == flow], by, year, prev)
        for title, part in (("Biggest increases", ch[ch["change"] > 0].head(15)),
                            ("Biggest falls", ch[ch["change"] < 0].tail(15).iloc[::-1])):
            st.subheader(f"{title}, {prev} to {year}")
            table(part, money_cols=[prev, year, "change"], pct_cols=["pct"],
                  rename={prev: str(prev), year: str(year), "change": "Change", "pct": "% change"})

elif screen == "SIM":
    kind = st.radio("Scenario", ["Tariff on Indian exports", "Supplier cut-off", "Import price shock"], horizontal=True)
    st.caption(f"Base year {year}. Arithmetic on recorded trade using YOUR assumptions. Not a forecast.")
    if kind == "Tariff on Indian exports":
        a, b, c = st.columns(3)
        market = a.selectbox("Market imposing the tariff", COUNTRIES, index=COUNTRIES.index("United States"))
        picked = a.multiselect("Commodities (empty = all)", COMMODITIES)
        tariff = b.slider("Extra tariff (%)", 0, 100, 25) / 100
        through = b.slider("Passed on to buyers (%)", 0, 100, 100) / 100
        elast = c.slider("Demand elasticity (assumption)", 0.0, 6.0, 1.5, 0.1)
        redirect = c.slider("Lost sales re-sold elsewhere (%)", 0, 100, 0) / 100
        r = core.tariff_shock(D, year, market, tariff, through, elast, redirect, picked)
        if r.empty:
            st.info("No exports recorded for that choice.")
        else:
            all_x = EXP["usd"].sum()
            strip([("EXPORTS AT RISK (BASE)", money(r["before"].sum()), None),
                   ("AFTER TARIFF", money(r["after"].sum()), None),
                   ("NET LOSS", money(r["net_loss"].sum()), None),
                   ("AS % OF ALL EXPORTS", f"{r['net_loss'].sum() / all_x * 100:.2f}%", None)])
            table(r.head(25), money_cols=["before", "after", "lost", "redirected", "net_loss"],
                  rename={"before": "Before", "after": "After", "lost": "Lost", "redirected": "Re-sold", "net_loss": "Net loss"})
            st.subheader("How much the answer depends on your assumptions (net loss, US$ bn)")
            grid = pd.DataFrame(
                [[core.tariff_shock(D, year, market, t / 100, through, e, redirect, picked)["net_loss"].sum() / 1e9
                  for t in (10, 25, 50)] for e in (0.5, 1.0, 2.0, 3.0, 5.0)],
                index=[f"elasticity {e}" for e in (0.5, 1.0, 2.0, 3.0, 5.0)],
                columns=["10% tariff", "25% tariff", "50% tariff"])
            st.dataframe(grid.round(2), width="stretch")
            download(r, "tariff_scenario.csv")
    elif kind == "Supplier cut-off":
        a, b, c = st.columns(3)
        supplier = a.selectbox("Supplier", COUNTRIES, index=COUNTRIES.index("China"))
        cut = b.slider("Supply falls by (%)", 0, 100, 50) / 100
        repl = c.slider("Of that, replaced from others (%)", 0, 100, 30) / 100
        r = core.supply_shock(D, year, supplier, cut, repl)
        if r.empty:
            st.info("No imports recorded from that country.")
        else:
            strip([("IMPORTS FROM SUPPLIER", money(r["from_supplier"].sum()), None),
                   ("UNFILLED GAP", money(r["gap"].sum()), None),
                   ("COMMODITIES WHERE GAP > 20%", f"{(r['gap_share'] > 0.2).sum()}", None)])
            table(r.head(30)[["imports", "from_supplier", "share", "gap", "gap_share", "suppliers"]],
                  money_cols=["imports", "from_supplier", "gap"], share_cols=["share", "gap_share"],
                  rename={"imports": "All imports", "from_supplier": "From supplier", "share": "Supplier share",
                          "gap": "Gap", "gap_share": "Gap share", "suppliers": "Suppliers"})
            download(r, "supplier_scenario.csv")
    else:
        a, b, c = st.columns(3)
        item = a.selectbox("Imported commodity", COMMODITIES, index=COMMODITIES.index("PETROLEUM: CRUDE"))
        move = b.slider("World price change (%)", -50, 100, 20) / 100
        elast = c.slider("Volume response (0 = buy the same amount)", 0.0, 1.0, 0.0, 0.05)
        also = None
        if item == "PETROLEUM: CRUDE" and a.checkbox("Refined product export prices move too", True):
            also = "PETROLEUM PRODUCTS"
        r = core.price_shock(D, year, item, move, elast, also)
        strip([("BILL BEFORE", money(r["bill"]), None), ("BILL AFTER", money(r["new_bill"]), None),
               ("BALANCE BEFORE", money(r["balance"]), None), ("BALANCE AFTER", money(r["new_balance"]), None)])
        out = pd.DataFrame({"Before": [r["exports"], r["imports"], r["balance"]],
                            "After": [r["new_exports"], r["new_imports"], r["new_balance"]]},
                           index=["Exports", "Imports", "Balance"])
        table(out, money_cols=["Before", "After"])

elif screen == "DATA":
    st.subheader("Build your own table")
    a, b = st.columns(2)
    f_years = a.multiselect("Years", YEARS, default=YEARS)
    f_flow = b.multiselect("Flow", ["Export", "Import"], default=["Export", "Import"])
    f_cty = a.multiselect("Countries (empty = all)", COUNTRIES)
    f_cmd = b.multiselect("Commodities (empty = all)", COMMODITIES)
    group = a.multiselect("Break down by", ["Type", "Country", "Commodity"], default=["Type", "Country"])
    wide = b.checkbox("Years as columns", True)
    q = D[D["Year"].isin(f_years) & D["Type"].isin(f_flow)]
    if f_cty:
        q = q[q["Country"].isin(f_cty)]
    if f_cmd:
        q = q[q["Commodity"].isin(f_cmd)]
    if q.empty:
        st.info("No rows match.")
    else:
        if wide and group:
            res = q.pivot_table(index=group, columns="Year", values="usd", aggfunc="sum", fill_value=0)
            res = res.sort_values(res.columns[-1], ascending=False).reset_index()
            res.columns = [str(c) for c in res.columns]
            values = [str(y) for y in sorted(f_years) if str(y) in res.columns]
        else:
            res = q.groupby(["Year"] + group, as_index=False)["usd"].sum().sort_values("usd", ascending=False)
            values = ["usd"]
        st.caption(f"{len(res):,} rows. Screen shows the first 2,000 in US$ m. The export has all rows in US$.")
        table(res.head(2000), money_cols=values, height=460, index=False)
        st.download_button("EXPORT CSV", res.to_csv(index=False).encode(), "trade_lens_query.csv", "text/csv")


foot()
