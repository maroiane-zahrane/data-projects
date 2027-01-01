"""Remove the sales recorded twice, then keep one reliable name per product."""

import json
from difflib import SequenceMatcher
from pathlib import Path

import duckdb

HERE = Path(__file__).parent
EXAMPLES = ["20713", "22423", "23084", "22734", "85175", "22384"]

con = duckdb.connect()
con.execute(f"create view source as select * from '{HERE.parent}/data/retail.parquet'")
con.execute((HERE / "audit.sql").read_text())


def value(query):
    return con.execute(query).fetchall()[0][0]


def december(table):
    return value(f"""
        select round(sum(Quantity * Price), 2) from {table}
        where strftime(InvoiceDate, '%Y-%m') = '2010-12'
    """)


def status(product):
    if not isinstance(product.chosen_label, str):
        return "rejected"  # never sold, so no name can be trusted
    if product.codes_same_label > 1:
        return "review_duplicate"  # same name under several codes
    if product.n2 >= 5:
        similarity = SequenceMatcher(None, product.chosen_label, product.second_label).ratio()
        if similarity < 0.75:
            return "review_recoded"  # the code was reused for another product
    return "trusted"


products = con.sql("select * from golden_record order by sales desc, code").df()
counts = ["n1", "n2", "nb_labels", "codes_same_label", "spellings"]
products[counts] = products[counts].fillna(0).astype(int)
products["status"] = products.apply(status, axis=1)
products.drop(columns=["n1", "n2"]).to_csv(HERE / "product_master.csv", index=False)

rows = value("select count(*) from raw_rows")
sales = value("select sum(Quantity * Price) from raw_rows")
unused_labels = "from labels l join codes using (code) where is_product and n_sold = 0"

results = {
    "rows": rows,
    "sales": round(sales, 2),
    "duplicate_rows": rows - value("select count(*) from deduplicated"),
    "duplicate_sales": round(sales - value("select sum(Quantity * Price) from deduplicated"), 2),
    "december_2010": {"in_the_file": december("raw_rows"), "without_duplicates": december("deduplicated")},
    "product_codes_raw": value("select count(distinct StockCode) from raw_rows"),
    "product_codes_clean": value("select count(*) from codes"),
    "codes_that_are_not_products": value("select count(*) from codes where not is_product"),
    "stock_notes": value(f"select count(*) {unused_labels}"),
    "rows_with_a_stock_note": int(value(f"select sum(l.n) {unused_labels}")),
    "products": len(products),
    "products_with_several_names": int((products.nb_labels > 1).sum()),
    "status": products.status.value_counts().to_dict(),
    "sales_by_status": products.groupby("status").sales.sum().round(2).to_dict(),
    "examples": {},
}
for code in EXAMPLES:
    labels = con.sql(f"""
        select Description as label, count(*) as times_typed, count(*) filter (Price > 0) as sales_rows
        from deduplicated
        where code = '{code}' and Description is not null
        group by 1 order by 2 desc, 1
    """).df()
    results["examples"][code] = labels.to_dict("records")

(HERE / "results.json").write_text(json.dumps(results, indent=1, ensure_ascii=False))
print(json.dumps({k: v for k, v in results.items() if k != "examples"}, indent=1))
