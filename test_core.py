import core

d = core.load()
countries, commodities = sorted(d.Country.unique()), sorted(d.Commodity.unique())

t = core.totals(d)
assert abs(t.loc[2025, "Export"] - d[(d.Year == 2025) & (d.Type == "Export")].usd.sum()) < 1
assert core.parse("cty china", countries, commodities) == ("CTY", "China")
assert core.parse("usa", countries, commodities) == ("CTY", "United States")
assert core.parse("gold", countries, commodities) == ("CMD", "GOLD")
assert core.parse("dep", countries, commodities) == ("DEP", None)
assert core.parse("zzzz", countries, commodities) is None
r = core.tariff_shock(d, 2025, "United States", 0, 1, 2, 0)
assert abs(r.lost.sum()) < 1
r = core.tariff_shock(d, 2025, "United States", 0.25, 1, 2, 0)
assert abs(r.after.sum() / r.before.sum() - 1.25 ** -2) < 1e-9
r = core.tariff_shock(d, 2025, "United States", 0.25, 0, 2, 0)   # exporter absorbs all of it
assert abs(r.after.sum() / r.before.sum() - 1 / 1.25) < 1e-9
assert core.supply_shock(d, 2025, "China", 0.5, 1).gap.sum() == 0
p = core.price_shock(d, 2025, "GOLD", 0.2, 0)
assert abs((p["balance"] - p["new_balance"]) - 0.2 * p["bill"]) < 1
dep = core.dependency(d, 2025)
assert (dep.top_share <= 1.000001).all() and abs(dep.imports.sum() - t.loc[2025, "Import"]) < 1
print("all tests passed")
assert abs(core.cagr(100, 121, 2) - 10) < 1e-9 and core.cagr(0, 5, 1) is None
g = core.overlap(d, 2025)
assert g.overlap.between(0, 1).all()
s = d[d.Year == 2025].groupby("Country").usd.sum()
assert abs(sum(core.top_and_rest(s, 5).values()) - s.sum()) < 1
assert "China" in core.country_brief(d, "China", 2025)
print("new checks passed")
