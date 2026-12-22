"""Data loading and every calculation in Trade Lens. No screen code here, so it can be tested."""
from pathlib import Path
import pandas as pd

DATA = Path(__file__).parent / "data"

NAMES = {"U S A": "United States", "U K": "United Kingdom", "U ARAB EMTS": "UAE", "CHINA P RP": "China",
         "KOREA RP": "South Korea", "KOREA DP RP": "North Korea", "SAUDI ARAB": "Saudi Arabia",
         "NETHERLAND": "Netherlands", "VIETNAM SOC REP": "Vietnam", "BANGLADESH PR": "Bangladesh",
         "SRI LANKA DSR": "Sri Lanka", "EGYPT A RP": "Egypt", "TANZANIA REP": "Tanzania",
         "PAKISTAN IR": "Pakistan", "BAHARAIN IS": "Bahrain", "YEMEN REPUBLC": "Yemen",
         "DOMINIC REP": "Dominican Republic", "SLOVAK REP": "Slovakia", "CONGO D. REP.": "DR Congo",
         "CONGO P REP": "Republic of the Congo", "LAO PD RP": "Laos"}
ALIASES = {"usa": "United States", "us": "United States", "america": "United States", "uk": "United Kingdom",
           "britain": "United Kingdom", "uae": "UAE", "korea": "South Korea", "prc": "China"}
SCREENS = {"OVR": "Overview", "CTY": "Country", "CMD": "Commodity", "DEP": "Dependency",
           "MOV": "Movers", "SIM": "Simulate", "DATA": "Data", "NOTES": "Notes"}


def clean_country(raw):
    return NAMES.get(raw, raw.title())


def load(path=DATA / "trade.csv.gz"):
    d = pd.read_csv(path)
    d["Country"] = d["Country"].map({c: clean_country(c) for c in d["Country"].unique()})
    d["Commodity"] = d["Commodity"].str.strip()
    return d


def totals(d):
    """Year by flow, plus balance. US$."""
    t = d.pivot_table(index="Year", columns="Type", values="usd", aggfunc="sum", fill_value=0)
    t = t.reindex(columns=["Export", "Import"], fill_value=0)
    t["Balance"] = t["Export"] - t["Import"]
    return t


def ranked(d, by):
    s = d.groupby(by)["usd"].sum().sort_values(ascending=False)
    total = s.sum()
    return pd.DataFrame({"usd": s, "share": s / total if total else 0.0})


def hhi(d, by):
    """Herfindahl-Hirschman index, 0 to 10,000. Higher means more concentrated."""
    return float(((ranked(d, by)["share"] * 100) ** 2).sum())


def change(d, by, year, base):
    p = d[d["Year"].isin([base, year])].pivot_table(index=by, columns="Year", values="usd",
                                                    aggfunc="sum", fill_value=0)
    p = p.reindex(columns=[base, year], fill_value=0)
    p["change"] = p[year] - p[base]
    p["pct"] = (p["change"] / p[base].where(p[base] > 0)) * 100
    return p.sort_values("change", ascending=False)


def dependency(d, year):
    """For every imported commodity: who supplies most of it, and how concentrated supply is."""
    imp = d[(d["Year"] == year) & (d["Type"] == "Import")]
    g = imp.groupby(["Commodity", "Country"], as_index=False)["usd"].sum()
    g = g.sort_values(["Commodity", "usd"], ascending=[True, False])
    total = g.groupby("Commodity")["usd"].transform("sum")
    g["share"] = g["usd"] / total
    g["sq"] = (g["share"] * 100) ** 2
    top = g.drop_duplicates("Commodity").set_index("Commodity")
    second = g[g.groupby("Commodity").cumcount() == 1].set_index("Commodity")
    out = pd.DataFrame({
        "imports": g.groupby("Commodity")["usd"].sum(),
        "top_supplier": top["Country"], "top_share": top["share"],
        "next_supplier": second["Country"], "next_share": second["share"],
        "suppliers": g.groupby("Commodity")["Country"].count(),
        "hhi": g.groupby("Commodity")["sq"].sum().round(0).astype(int)})
    return out.sort_values("imports", ascending=False)


def tariff_shock(d, year, market, tariff, pass_through, elasticity, redirect, commodities=None):
    """Extra tariff on Indian goods in one market. Constant-elasticity demand, one period.

    tariff, pass_through, redirect are fractions. Returns one row per commodity.
    """
    x = d[(d["Year"] == year) & (d["Type"] == "Export") & (d["Country"] == market)]
    if commodities:
        x = x[x["Commodity"].isin(commodities)]
    base = x.groupby("Commodity")["usd"].sum()
    buyer_price = 1 + tariff * pass_through
    after = base * buyer_price ** (-elasticity) * buyer_price / (1 + tariff)
    lost = base - after
    out = pd.DataFrame({"before": base, "after": after, "lost": lost,
                        "redirected": lost.clip(lower=0) * redirect})
    out["net_loss"] = out["lost"] - out["redirected"]
    return out.sort_values("net_loss", ascending=False)


def supply_shock(d, year, supplier, cut, replaceable):
    """One supplier sends `cut` less. `replaceable` is the fraction of that found elsewhere."""
    dep = dependency(d, year)
    imp = d[(d["Year"] == year) & (d["Type"] == "Import") & (d["Country"] == supplier)]
    base = imp.groupby("Commodity")["usd"].sum()
    out = dep.loc[base.index, ["imports", "suppliers", "top_supplier", "next_supplier"]].copy()
    out["from_supplier"] = base
    out["share"] = base / out["imports"]
    out["gap"] = base * cut * (1 - replaceable)
    out["gap_share"] = out["gap"] / out["imports"]
    return out.sort_values("gap", ascending=False)


def price_shock(d, year, commodity, price_change, elasticity, also_exports=None):
    """World price of one import moves. Returns totals before and after, US$."""
    y = d[d["Year"] == year]
    imports = y.loc[y["Type"] == "Import", "usd"].sum()
    exports = y.loc[y["Type"] == "Export", "usd"].sum()
    bill = y.loc[(y["Type"] == "Import") & (y["Commodity"] == commodity), "usd"].sum()
    factor = (1 + price_change) ** (1 - elasticity)
    new_imports = imports + bill * (factor - 1)
    new_exports = exports
    if also_exports:
        sold = y.loc[(y["Type"] == "Export") & (y["Commodity"] == also_exports), "usd"].sum()
        new_exports = exports + sold * price_change
    return {"bill": bill, "new_bill": bill * factor,
            "imports": imports, "new_imports": new_imports,
            "exports": exports, "new_exports": new_exports,
            "balance": exports - imports, "new_balance": new_exports - new_imports}


def find(query, options):
    """Best match for a typed name. Exact, then starts with, then contains."""
    q = query.strip().lower()
    if not q:
        return None
    q = ALIASES.get(q, q).lower()
    for test in (lambda o: o == q, lambda o: o.startswith(q), lambda o: q in o):
        hits = [o for o in options if test(o.lower())]
        if hits:
            return min(hits, key=len)
    return None


def parse(text, countries, commodities):
    """Turn a command such as 'CTY china' or 'gold' into (screen, argument)."""
    words = text.strip().split(maxsplit=1)
    if not words:
        return None
    head, rest = words[0].upper(), words[1] if len(words) > 1 else ""
    if head in SCREENS:
        pool = countries if head == "CTY" else commodities if head == "CMD" else None
        if pool is None or not rest:
            return head, None
        hit = find(rest, pool)
        return (head, hit) if hit else None
    for screen, pool in (("CTY", countries), ("CMD", commodities)):
        hit = find(text, pool)
        if hit:
            return screen, hit
    return None


def cagr(first, last, years):
    """Compound annual growth, %. None if either end is zero."""
    if first <= 0 or last <= 0 or years <= 0:
        return None
    return ((last / first) ** (1 / years) - 1) * 100


def growth_table(d, flow, year, base, by="Commodity"):
    p = d[(d["Type"] == flow) & d["Year"].isin([base, year])].pivot_table(
        index=by, columns="Year", values="usd", aggfunc="sum", fill_value=0).reindex(columns=[base, year], fill_value=0)
    p = p[(p[base] > 0) & (p[year] > 0)].copy()
    p["cagr"] = ((p[year] / p[base]) ** (1 / (year - base)) - 1) * 100
    return p.sort_values(year, ascending=False)


def overlap(d, year, by="Commodity"):
    """Grubel-Lloyd index: 1 - |X - M| / (X + M). 1 means two-way trade, 0 means one-way."""
    t = d[d["Year"] == year].pivot_table(index=by, columns="Type", values="usd", aggfunc="sum", fill_value=0)
    t = t.reindex(columns=["Export", "Import"], fill_value=0)
    t["total"] = t["Export"] + t["Import"]
    t = t[t["total"] > 0].copy()
    t["overlap"] = 1 - (t["Export"] - t["Import"]).abs() / t["total"]
    return t.sort_values("total", ascending=False)


def top_and_rest(series, n, rest="All others"):
    s = series.sort_values(ascending=False)
    head = s.head(n).to_dict()
    if len(s) > n:
        head[rest] = s.iloc[n:].sum()
    return head


def country_brief(d, country, year):
    """A printable one-page HTML summary of India's trade with one country."""
    from html import escape
    c = d[d["Country"] == country]
    t = totals(c).reindex(sorted(d["Year"].unique()), fill_value=0)
    y, all_y = c[c["Year"] == year], d[d["Year"] == year]

    def table(head, rows):
        return ("<table><tr>" + "".join(f"<th>{h}</th>" for h in head) + "</tr>" +
                "".join("<tr>" + "".join(f"<td>{escape(str(v))}</td>" for v in r) + "</tr>" for r in rows) + "</table>")

    def top(flow):
        r = ranked(y[y["Type"] == flow], "Commodity").head(10)
        return table(["Commodity", "US$ m", "Share %"],
                     [(n, f"{v.usd / 1e6:,.1f}", f"{v.share * 100:.1f}") for n, v in r.iterrows()])

    shares = {f: y[y["Type"] == f]["usd"].sum() / all_y[all_y["Type"] == f]["usd"].sum() * 100 for f in ("Export", "Import")}
    record = table(["Year", "Exports US$ m", "Imports US$ m", "Balance US$ m"],
                   [(int(i), f"{r.Export / 1e6:,.0f}", f"{r.Import / 1e6:,.0f}", f"{r.Balance / 1e6:,.0f}") for i, r in t.iterrows()])
    return f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>India and {escape(country)}: trade brief</title>
<style>body{{font:14px/1.55 'IBM Plex Sans',Segoe UI,Arial,sans-serif;max-width:760px;margin:40px auto;padding:0 20px;color:#1c1418}}
h1{{font-size:26px;border-bottom:3px solid #C2185B;padding-bottom:8px}}h2{{font-size:16px;margin-top:28px;color:#8E1549}}
table{{border-collapse:collapse;width:100%}}th,td{{border-bottom:1px solid #e4d6dd;padding:6px 8px;text-align:right}}
th:first-child,td:first-child{{text-align:left}}small{{color:#6d5a63}}</style></head><body>
<h1>India and {escape(country)}: trade brief, {year}</h1>
<p>{escape(country)} took <b>{shares['Export']:.1f}%</b> of India's goods exports and supplied <b>{shares['Import']:.1f}%</b> of its goods imports.</p>
<h2>Four-year record</h2>{record}<h2>India's main exports, {year}</h2>{top('Export')}<h2>India's main imports, {year}</h2>{top('Import')}
<p><small>Source: DGCI&amp;S, calendar years, merchandise only. Generated by Trade Lens. Check figures at source before citing.</small></p>
</body></html>"""
