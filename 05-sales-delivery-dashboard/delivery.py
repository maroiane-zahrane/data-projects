"""Prepare the orders read by the Power BI report, and the figures used to check it."""

import json
import os
from pathlib import Path

import duckdb

HERE = Path(__file__).parent
os.chdir(HERE.parent)  # delivery.sql reads the files in data/

con = duckdb.connect()
con.execute((HERE / "delivery.sql").read_text())


def records(table):
    return json.loads(
        con.sql(f"from {table}").df().to_json(orient="records", date_format="iso", double_precision=6)
    )


con.execute(f"""
    copy (select * from orders order by ordered, state, sales, days_to_deliver, days_late, rating)
    to '{HERE.name}/orders.csv'
""")

results = {view: records(view) for view in ("total", "late_or_not", "by_delay", "by_state", "by_month", "avoidable")}
(HERE / "results.json").write_text(json.dumps(results, indent=1))
print(results["total"])
