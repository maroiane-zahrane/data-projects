"""Call fewer people, keep the sales. The call order is learned on half of the customers and checked on the other half."""
import duckdb, json, os, pathlib
H = pathlib.Path(__file__).parent; os.chdir(H.parent)
c = duckdb.connect(); c.execute("set threads=1"); c.execute((H / "campaign.sql").read_text()); one = lambda q: c.sql(q).fetchall()[0]
n, s = one("select count(*), sum(sale) from call_list")
r = dict(calls=one("select count(*) from calls")[0], tested=n, sales=s, curve=[one(f"select coalesce(sum(sale),0) from call_list where call_rank <= {n}*{k}/100.0")[0] / s for k in range(0, 101, 5)],
  rate_all=s / n, rate_half=one(f"select avg(sale) from call_list where call_rank <= {n}/2")[0],
  groups={k: json.loads(c.sql(f"select {k} as name, count(*) calls, avg(sale) rate from call_list group by 1 order by 3 desc").df().to_json(orient="records")) for k in ("last_campaign", "age_group", "contact", "job")})
c.execute(f"copy (select last_campaign, contact, age_group, job, calls, sales, round(score,4) score from profile order by score desc) to '{H.name}/profiles.csv'")
json.dump(r, open(H / "results.json", "w"), indent=1); print(json.dumps(r, indent=0)[:3000])
