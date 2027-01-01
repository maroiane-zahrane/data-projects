"""Export the sales of December 2010 for the Excel macro, with the totals the macro has to match."""

from pathlib import Path

import duckdb

HERE = Path(__file__).parent
con = duckdb.connect()

con.execute(f"""
    create view december as
    select Invoice,
           trim(StockCode) as code,
           replace(coalesce(Description, ''), ';', ',') as label,
           Quantity::int as qty,
           strftime(InvoiceDate, '%Y-%m-%d %H:%M') as sold_at,
           round(Price, 2) as price,
           coalesce(CustomerID::int::varchar, '') as customer,
           Country as country
    from '{HERE.parent}/data/retail.parquet'
    where InvoiceDate >= '2010-12-01' and InvoiceDate < '2011-01-01'
""")

# The file is sorted, so that identical rows follow each other. The macro relies on it.
con.execute(f"""
    copy (select * from december order by sold_at, Invoice, code, label, qty, price, customer, country)
    to '{HERE}/sales_2010_12.csv' (header, delimiter ';', quote '')
""")

# Same rules as the macro, written in SQL, to check one against the other
con.execute(f"""
    copy (
        with without_duplicates as (select distinct * from december),
        checked as (
            select *, regexp_matches(upper(code), '^[0-9]{{5}}[A-Z]{{0,2}}$|^DCGS|^PADS$|^SP1002$') as is_product
            from without_duplicates
        )
        select (select count(*) from december) as rows_received,
               count(*) filter (is_product and price > 0) as rows_kept,
               round(sum(qty * price) filter (is_product and price > 0), 2) as net_sales
        from checked
    ) to '{HERE}/control_totals.csv' (header, delimiter ';')
""")
print((HERE / "control_totals.csv").read_text())
