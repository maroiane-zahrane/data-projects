"""What a late parcel costs in customer satisfaction, and where to act first."""
import duckdb, json, os, pathlib
H = pathlib.Path(__file__).parent; os.chdir(H.parent)
c = duckdb.connect(); c.execute((H / "delivery.sql").read_text())
tab = lambda v: json.loads(c.sql(f"select * from {v}").df().to_json(orient="records", date_format="iso"))
c.execute(f"copy (select * from orders order by ordered, state) to '{H.name}/orders.csv'")
r = {v: tab(v) for v in ("late_or_not", "by_delay", "by_state", "by_month")}
r["total"] = tab("(select count(*) orders, sum(sales) sales, avg((days_late>0)::int) late, avg((rating<=2)::int) negative, sum((rating<=2)::int) negatives, sum((rating<=2 and days_late>0)::int) negatives_late from orders)")[0]
json.dump(r, open(H / "results.json", "w"), indent=1); print(r["total"], r["late_or_not"], r["by_delay"])
