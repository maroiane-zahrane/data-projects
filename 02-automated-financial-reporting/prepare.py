"""Export one month of raw sales for the macro, and compute the control totals independently in SQL."""
import duckdb, pathlib
H = pathlib.Path(__file__).parent; c = duckdb.connect()
c.execute(f"""create view s as select Invoice, trim(StockCode) code, replace(coalesce(Description,''),';',',') label, Quantity::int qty, strftime(InvoiceDate,'%Y-%m-%d %H:%M') as sold_at, round(Price,2) price, coalesce(CustomerID::int::varchar,'') customer, Country country
  from '{H.parent}/data/retail.parquet' where InvoiceDate >= '2010-12-01' and InvoiceDate < '2011-01-01'""")
c.execute(f"copy (select * from s order by sold_at, Invoice, code, label, qty, price) to '{H}/sales_2010_12.csv' (header, delimiter ';', quote '')")
c.execute(f"""copy (with d as (select distinct * from s), p as (select *, regexp_matches(upper(code), '^[0-9]{{5}}[A-Z]{{0,2}}$|^DCGS|^PADS$|^SP1002$') ok from d)
  select (select count(*) from s) as rows_received, count(*) filter (ok and price > 0) as rows_kept, round(sum(qty*price) filter (ok and price > 0), 2) as net_sales from p) to '{H}/control_totals.csv' (header, delimiter ';')""")
print(open(H / "control_totals.csv").read())
