"""Rank the customers of a bank by their chance of buying, and measure what the ranking is worth."""

import json
import os
from pathlib import Path

import duckdb

HERE = Path(__file__).parent
os.chdir(HERE.parent)  # campaign.sql reads the file in data/

con = duckdb.connect()
con.execute("set threads = 1")  # keeps the rows in the order of the file
con.execute((HERE / "campaign.sql").read_text())


def value(query):
    return con.execute(query).fetchall()[0][0]


customers = value("select count(*) from call_list")
sales = value("select sum(sale) from call_list")


def sales_reached(percent):
    """Share of all sales made by calling only the first x% of the list."""
    last_rank = customers * percent / 100
    return round((value(f"select sum(sale) from call_list where call_rank <= {last_rank}") or 0) / sales, 4)


def rate_by(column):
    return con.sql(f"""
        select {column} as name, count(*) as calls, round(avg(sale), 4) as rate
        from call_list group by 1 order by 3 desc
    """).df().to_dict("records")


results = {
    "calls": value("select count(*) from calls"),
    "customers_ranked": customers,
    "sales": int(sales),
    "sale_rate": round(sales / customers, 4),
    "sales_reached": {percent: sales_reached(percent) for percent in range(0, 101, 5)},
    "sale_rate_by_profile": {c: rate_by(c) for c in ("last_campaign", "age_group", "contact", "job")},
}

con.execute(f"""
    copy (
        select last_campaign, contact, age_group, job, calls, sales, round(score, 4) as score
        from profile order by score desc, last_campaign, contact, age_group, job
    ) to '{HERE.name}/profiles.csv'
""")
(HERE / "results.json").write_text(json.dumps(results, indent=1))
print(json.dumps(results, indent=1))
