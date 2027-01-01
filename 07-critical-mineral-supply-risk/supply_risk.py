import duckdb, json, os, sys, pathlib
H = pathlib.Path(__file__).parent; os.chdir(H.parent); sys.path.insert(0, ".")
from style import *
c = duckdb.connect(); c.execute((H / "supply_risk.sql").read_text())
m = c.sql("select * from mineral_risk").df(); s = c.sql("select * from stress_test limit 8").df(); print(m.to_string()); print(s.to_string())
re = c.sql("""select country, value from read_csv('data/world-mineral-production/data/mineral-statistics.csv') where commodity='Rare Earths' and measure='Reserves' and year=2025 and value is not null order by 2 desc""").df(); print(re)
ch = s[s.country == "China"].iloc[0]
r = dict(minerals=len(m), high=int((m.hhi > 2500).sum()), china_leads=int((m.leader == "China").sum()), china_half=int(ch.lose_half), china_quarter=int(ch.lose_a_quarter), china_supplies=int(ch.supplies), which=ch.which,
    next_country=s.iloc[1].country, next_half=int(s.iloc[1].lose_half), risk=m[["commodity", "leader", "leader_share", "hhi", "producers"]].to_dict("records"), stress=s.drop(columns="which").to_dict("records"),
    matrix={k: {a: round(100 * b) for a, b in g[["country", "share"]].values if b >= .03} for k, g in c.sql("select * from share").df().groupby("commodity")})
json.dump(r, open(H / "results.json", "w"), indent=1); print({k: v for k, v in r.items() if k not in ("risk", "matrix")})
fig, ax = plt.subplots(figsize=(11, 6)); t = m.head(16)[::-1]
ax.barh(t.commodity, t.leader_share, color=[ACCENT if x == "China" else SOFT for x in t.leader]); ax.set_xlim(0, 112)
for i, (v, l) in enumerate(zip(t.leader_share, t.leader)): ax.text(v + 1, i, f"{v:.0f}%  {l}", va="center", fontsize=10)
ax.set_title(f"If China stops, {r['china_half']} critical minerals lose over half their supply"); ax.set_xlabel("Share of world production held by the first country, 2025"); save(fig, H / "chart.png")
