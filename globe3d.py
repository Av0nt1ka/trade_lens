"""Builds the three.js globe: trade data in Python, drawing in assets/globe.html."""
import json
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
import core
from ui import D, YEARS

ASSETS = Path(__file__).parent / "assets"
INDIA = (78, 22)
# approximate centre of each partner: (longitude, latitude)
PLACES = {
    "China": (104, 35), "United States": (-98, 39), "UAE": (54.3, 24), "Russia": (60, 58), "Saudi Arabia": (45, 24),
    "Singapore": (103.8, 1.35), "Hong Kong": (114.2, 22.3), "Germany": (10, 51), "Iraq": (43.7, 33),
    "South Korea": (128, 36), "Japan": (138, 37), "Netherlands": (5.3, 52), "Indonesia": (113, -2),
    "United Kingdom": (-2, 54), "Australia": (134, -25), "Thailand": (101, 15), "Malaysia": (102, 4),
    "Switzerland": (8.2, 46.8), "Vietnam": (107, 16), "South Africa": (24, -29), "Qatar": (51.2, 25.3),
    "France": (2, 47), "Brazil": (-52, -10), "Italy": (12.5, 42.5), "Belgium": (4.5, 50.6), "Bangladesh": (90, 24),
    "Oman": (56, 21), "Kuwait": (47.6, 29.3), "Taiwan": (121, 23.7), "Nepal": (84, 28), "Spain": (-4, 40),
    "Ireland": (-8, 53), "Nigeria": (8, 9), "Tanzania": (35, -6), "Mexico": (-102, 23), "Canada": (-106, 56),
    "Peru": (-76, -10), "Turkey": (35, 39), "Egypt": (30, 27), "Ghana": (-1, 8), "Sri Lanka": (80.7, 7.8),
    "Argentina": (-64, -34), "Angola": (17.5, -12), "Chile": (-71, -33), "Iran": (53, 32), "Israel": (35, 31),
}
LANES = {
    "Europe, via Suez": [(72.8, 18.9), (60, 15), (52, 13), (43.4, 12.6), (38, 20), (32.6, 30), (25, 34), (11, 37.5),
                         (-5.6, 36), (-10, 40), (-6, 49), (4, 52)],
    "Gulf, via Hormuz": [(72.8, 18.9), (62, 23), (57, 25.8), (56.3, 26.6), (51, 27.5)],
    "East Asia, via Malacca": [(80.3, 13.1), (93, 7), (99, 4), (104, 1.2), (110, 9), (119, 22), (122.5, 31)],
    "Atlantic, via the Cape": [(72.8, 18.9), (60, 0), (55, -14), (50, -28), (38, -36), (18, -36), (0, -15),
                               (-30, 18), (-72, 39)],
}
CHOKE = {"Strait of Hormuz": (56.4, 26.6), "Bab el-Mandeb": (43.4, 12.6), "Suez Canal": (32.5, 30.2),
         "Strait of Malacca": (101, 2.5), "Cape of Good Hope": (18.5, -34.4)}
CHOKE_TEXT = {
    "Strait of Hormuz": "The way out of the Gulf. A large part of India's crude comes from suppliers around it.",
    "Bab el-Mandeb": "The southern door to the Red Sea. Europe-bound cargo normally passes here.",
    "Suez Canal": "Links the Red Sea to the Mediterranean and shortens the run to Europe.",
    "Strait of Malacca": "The narrow route to East Asia, between Malaysia and Indonesia.",
    "Cape of Good Hope": "The long way round Africa, used when the Red Sea route is unsafe. More days, more cost.",
}


def tour(partners, country):
    """Five stops, written from the latest year of data so the numbers can't drift."""
    year = int(YEARS[-1])
    y = D[D["Year"] == year]
    x = y[y["Type"] == "Export"]["usd"].sum()
    m = y[y["Type"] == "Import"]["usd"].sum()
    market, source = partners[year]["Export"][0], partners[year]["Import"][0]
    s = country[year][source["name"]]
    gulf = ["Iraq", "Saudi Arabia", "Kuwait", "Qatar", "UAE", "Iran", "Bahrain"]
    crude = y[(y["Type"] == "Import") & (y["Commodity"] == "PETROLEUM: CRUDE")]
    share = crude[crude["Country"].isin(gulf)]["usd"].sum() / crude["usd"].sum() * 100
    return [
        {"title": "Start in India", "flow": "Both", "pick": None, "look": [70, 20],
         "text": f"In {year} India sold ${x / 1e9:.0f}bn of goods and bought ${m / 1e9:.0f}bn. That gap is the thread to pull."},
        {"title": f"The biggest customer: {market['name']}", "flow": "Export", "pick": market["name"], "look": None,
         "text": f"It took {market['share']:.0f}% of India's goods exports. A tariff change there is felt here."},
        {"title": f"The biggest supplier: {source['name']}", "flow": "Import", "pick": source["name"], "look": None,
         "text": f"India bought ${s['m'] / 1e9:.0f}bn and sold ${s['x'] / 1e9:.0f}bn. Top purchase: {s['tm'][0][0].lower()}."},
        {"title": "One narrow door", "flow": "Import", "pick": None, "look": list(CHOKE["Strait of Hormuz"]),
         "text": f"{share:.0f}% of India's crude imports by value came from Gulf suppliers around Hormuz. Not all of it must pass the strait."},
        {"title": "The long way round", "flow": "Export", "pick": None, "look": [20, -15],
         "text": "When the Red Sea route is unsafe, Europe-bound ships go round the Cape. More days, more cost. Now it's your turn."},
    ]


@st.cache_data
def payload():
    partners, country, places = {}, {}, {}
    for year in YEARS:
        y = D[D["Year"] == year]
        partners[int(year)], country[int(year)] = {}, {}
        for flow in ("Export", "Import"):
            rank = core.ranked(y[y["Type"] == flow], "Country")
            rank = rank[rank.index.isin(PLACES)].head(40)
            partners[int(year)][flow] = [
                {"name": n, "usd": float(r.usd), "share": float(r.share * 100),
                 "lon": PLACES[n][0], "lat": PLACES[n][1]} for n, r in rank.iterrows()]
        for name in {p["name"] for f in partners[int(year)].values() for p in f}:
            c = y[y["Country"] == name]
            info = {}
            for flow, key, top in (("Export", "x", "tx"), ("Import", "m", "tm")):
                part = c[c["Type"] == flow]
                info[key] = float(part["usd"].sum())
                info[top] = [[n, float(v)] for n, v in core.ranked(part, "Commodity")["usd"].head(5).items()]
            country[int(year)][name] = info
            places[name] = PLACES[name]
    return {"tour": tour(partners, country),
            "years": [int(y) for y in YEARS], "partners": partners, "country": country, "places": places,
            "india": INDIA, "lanes": LANES,
            "chokes": [{"name": n, "lon": p[0], "lat": p[1], "text": CHOKE_TEXT[n]} for n, p in CHOKE.items()]}


@st.cache_data
def page(compact):
    html = (ASSETS / "globe.html").read_text(encoding="utf-8")
    data = json.dumps({**payload(), "compact": compact}).replace("</", "<\\/")
    return (html.replace("/*THREE*/", (ASSETS / "three.min.js").read_text(encoding="utf-8"))
                .replace("/*LAND*/", (ASSETS / "land.json").read_text(encoding="utf-8"))
                .replace("/*DATA*/", data))


def show(height=680, compact=False):
    components.html(page(compact), height=height)
