"""Customer value: a segmentation judged on the following year, not on its promises."""
import json, pathlib, duckdb
ICI = pathlib.Path(__file__).parent; RACINE = ICI.parent
c = duckdb.connect(); c.execute(f"create view source as select * from '{RACINE}/data/retail.parquet'")
c.execute((ICI / "customers.sql").read_text()); un = lambda s: c.sql(s).df().iloc[0].to_dict(); tab = lambda s: c.sql(s).df().to_dict("records")
T0, T1, T2 = "timestamp '2009-12-01'", "timestamp '2010-12-10'", "timestamp '2011-12-10'"
r = {"global": un("select count(*) lignes, count(distinct client) clients, sum(amount) ca, count(distinct country_name) country_name, count(distinct Invoice) filter(not is_refund) factures, -sum(amount) filter(is_refund) avoirs from sales")}
c.execute(f"create table a2 as select client, sum(amount) v from sales where InvoiceDate >= {T1} and InvoiceDate < {T2} group by 1")
r["validation"] = tab(f"""select segment(frequency,recency) seg, count(*) clients, sum(total_value) ca_avant, sum(coalesce(v,0)) ca_apres, avg((coalesce(v,0)>0)::int) retour, avg(coalesce(v,0)) par_client
  from rfm({T0},{T1}) left join a2 using(client) group by 1 order by 1""")
r["annee2"] = un(f"select sum(v) ca, count(*) clients, sum(v) filter(client not in (select client from sales where InvoiceDate<{T1})) ca_nouveaux from a2")
r["actuel"] = tab(f"select segment(frequency,recency) seg, count(*) clients, sum(total_value) ca from rfm({T1},{T2}) group by 1 order by 1")
r["pareto"] = tab(f"""with k as (select client, sum(amount) v from sales group by 1), z as (select *, ntile(100) over (order by v desc) p from k)
  select p, sum(sum(v)) over(order by p)/sum(sum(v)) over() cumul from z group by p order by p""")
# from order n to order n+1, customers acquired before mid 2011 (at least 6 months of hindsight)
r["fidelite"] = tab("""with k as (select client, count(distinct Invoice) f, min(InvoiceDate) d from sales where not is_refund group by 1 having min(InvoiceDate)<timestamp '2011-06-10')
  select n, count(*) filter(f>=n) a, count(*) filter(f>=n+1)*1.0/count(*) filter(f>=n) taux from k, range(1,9) t(n) group by n order by n""")
# silent valuable customers: 3 orders or more, nothing for 120 days
r["a_reveiller"] = un(f"select count(*) n, sum(total_value) ca, median(total_value) med from rfm({T1},{T2}) where segment(frequency,recency)='3 Slipping away'")
c.execute(f"copy (select client::int client, segment(frequency,recency) segment, frequency, recency, round(total_value,2) total_value from rfm({T1},{T2}) order by total_value desc) to '{RACINE}/06-rfm-customer-value/customer_segments.csv'")
json.dump(r, open(RACINE / "06-rfm-customer-value/results.json", "w"), ensure_ascii=False, indent=1, default=float)
r2=dict(r); r2["pareto"]=[x for x in r["pareto"] if x["p"] in (1,5,10,20,50)]; print(json.dumps(r2, indent=1, default=float, ensure_ascii=False))
