"""Sort customers by recency, frequency and amount, then check the groups against the following year."""

import json
from pathlib import Path

import duckdb

HERE = Path(__file__).parent

# The first year is used to build the groups, the second one to check them
START = "timestamp '2009-12-01'"
MIDDLE = "timestamp '2010-12-10'"
END = "timestamp '2011-12-10'"

con = duckdb.connect()
con.execute(f"create view source as select * from '{HERE.parent}/data/retail.parquet'")
con.execute((HERE / "customers.sql").read_text())
con.execute(f"""
    create table year_2 as
    select client, sum(amount) as spent
    from sales where InvoiceDate >= {MIDDLE} and InvoiceDate < {END}
    group by 1
""")


def records(query):
    return con.sql(query).df().to_dict("records")


results = {
    "overview": records("""
        select count(*) as rows, count(distinct client) as clients, round(sum(amount), 2) as sales,
               count(distinct country_name) as countries
        from sales
    """)[0],
    # groups built on year 1, sales observed in year 2
    "check_on_year_2": records(f"""
        select segment(frequency, recency) as segment,
               count(*) as clients,
               round(sum(total_value), 2) as sales_year_1,
               round(sum(coalesce(spent, 0)), 2) as sales_year_2,
               round(avg((coalesce(spent, 0) > 0)::int), 4) as came_back,
               round(avg(coalesce(spent, 0)), 2) as sales_per_client
        from rfm({START}, {MIDDLE}) left join year_2 using (client)
        group by 1 order by 1
    """),
    # groups today, built on year 2
    "today": records(f"""
        select segment(frequency, recency) as segment, count(*) as clients, round(sum(total_value), 2) as sales
        from rfm({MIDDLE}, {END})
        group by 1 order by 1
    """),
    # 3 orders or more, and nothing for 120 days
    "to_call_back": records(f"""
        select count(*) as clients, round(sum(total_value), 2) as sales
        from rfm({MIDDLE}, {END})
        where segment(frequency, recency) = '3 Slipping away'
    """)[0],
}

con.execute(f"""
    copy (
        select client::int as client, segment(frequency, recency) as segment, frequency, recency,
               round(total_value, 2) as total_value
        from rfm({MIDDLE}, {END})
        order by total_value desc, client
    ) to '{HERE}/customer_segments.csv'
""")
(HERE / "results.json").write_text(json.dumps(results, indent=1, default=float))
print(json.dumps(results, indent=1, default=float))
