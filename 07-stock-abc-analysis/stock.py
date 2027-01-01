"""Sort the products in three classes with SQL, and deliver the result in an Excel workbook with live formulas."""

import json
import os
from pathlib import Path

import duckdb
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.properties import PageSetupProperties

HERE = Path(__file__).parent
os.chdir(HERE.parent)  # stock.sql reads the file in data/

con = duckdb.connect()
con.execute((HERE / "stock.sql").read_text())
products = con.execute(
    "select code, description, units, orders, last_sale, sales from abc order by rank"
).fetchall()
last = len(products) + 1  # last row of the Products sheet

DARK = PatternFill("solid", fgColor="16161B")
SOFT = PatternFill("solid", fgColor="F5F5F3")
YELLOW = PatternFill("solid", fgColor="FFF3B0")


def font(**options):
    return Font(name="Arial", **options)


workbook = Workbook()
summary = workbook.active
summary.title = "Summary"
sheet = workbook.create_sheet("Products")

# ---- Products sheet, one row per product, best seller first

headers = ["Code", "Product", "Units sold", "Orders", "Last sale", "Sales (£)", "Cumulative share", "Class"]
widths = [11, 42, 12, 10, 13, 13, 18, 9]
formats = ["@", "@", "#,##0", "#,##0", "dd/mm/yyyy", "#,##0", "0.0%", "@"]

sheet.append(headers)
for i, product in enumerate(products, start=2):
    share = f"F{i}/SUM(F$2:F${last})"
    cumulative = f"={share}" if i == 2 else f"=G{i - 1}+{share}"
    share_before = f"G{i}-{share}"
    product_class = f'=IF({share_before}<Summary!$C$5,"A",IF({share_before}<Summary!$C$6,"B","C"))'
    sheet.append([*product, cumulative, product_class])

for row in sheet.iter_rows(min_row=2):
    for cell, number_format in zip(row, formats):
        cell.font = font(size=10)
        cell.number_format = number_format
    row[7].number_format = "General"
    row[7].alignment = Alignment(horizontal="center")
for column, (cell, width) in enumerate(zip(sheet[1], widths), start=1):
    cell.font = font(bold=True, color="FFFFFF")
    cell.fill = DARK
    sheet.column_dimensions[get_column_letter(column)].width = width

sheet.freeze_panes = "A2"
sheet.auto_filter.ref = f"A1:H{last}"
for letter, color in {"A": "BFE8CF", "B": "FFE7A3", "C": "FFC9BD"}.items():
    fill = PatternFill("solid", bgColor=color)
    sheet.conditional_formatting.add(
        f"H2:H{last}", CellIsRule(operator="equal", formula=[f'"{letter}"'], fill=fill)
    )

# ---- Summary sheet, the two thresholds and the three classes

summary["B2"] = "Which products carry the sales?"
summary["B2"].font = font(size=20, bold=True)
summary["B3"] = (
    "12 months of sales, December 2010 to December 2011. Change a yellow cell and the whole workbook follows."
)
summary["B3"].font = font(size=10, color="63636C")

thresholds = {
    5: ("Class A, products making up to this share of sales", 0.80),
    6: ("Class B, up to this share", 0.99),
}
for line, (label, threshold) in thresholds.items():
    summary[f"B{line}"] = label
    summary[f"B{line}"].font = font()
    summary[f"C{line}"] = threshold
    summary[f"C{line}"].number_format = "0%"
    summary[f"C{line}"].fill = YELLOW
    summary[f"C{line}"].font = font(color="0000FF", bold=True)

table = [
    ["Class", "Products", "Share of products", "Sales (£)", "Share of sales", "What to do"],
]
actions = {
    "A": "Never run out, check every week",
    "B": "Reorder automatically",
    "C": "Clear the stock or stop ordering",
}
for line, (letter, action) in enumerate(actions.items(), start=9):
    table.append(
        [
            letter,
            f"=COUNTIF(Products!H$2:H${last},B{line})",
            f"=C{line}/C$12",
            f"=SUMIF(Products!H$2:H${last},B{line},Products!F$2:F${last})",
            f"=E{line}/E$12",
            action,
        ]
    )
table.append(["Total", "=SUM(C9:C11)", "=SUM(D9:D11)", "=SUM(E9:E11)", "=SUM(F9:F11)", None])

for line, row in enumerate(table, start=8):
    for column, (content, number_format) in enumerate(
        zip(row, ["General", "#,##0", "0%", "#,##0", "0%", "General"]), start=2
    ):
        cell = summary.cell(line, column, content)
        cell.number_format = number_format
        if line == 8:
            cell.font, cell.fill = font(bold=True, color="FFFFFF"), DARK
        elif line == 12:
            cell.font = font(size=12, bold=True)
        else:
            cell.font, cell.fill = font(size=12, bold=column == 2), SOFT

summary["B14"] = (
    "Source Online Retail II, UCI, a UK gift retailer. Products launched in the last three months are left out."
)
summary["B14"].font = font(size=9, color="63636C")
for column, width in zip("ABCDEFG", (3, 50, 13, 19, 15, 16, 36)):
    summary.column_dimensions[column].width = width
summary.sheet_view.showGridLines = False
summary.page_setup.orientation = "landscape"
summary.page_setup.fitToWidth, summary.page_setup.fitToHeight = 1, 0
summary.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True)
workbook.save(HERE / "stock-abc.xlsx")

# ---- Figures used on the website


def records(query):
    return json.loads(con.sql(query).df().to_json(orient="records", double_precision=6))


def sales_lost(percent):
    """Share of sales lost by removing the x% of products that sell the least."""
    first_removed = len(products) * (1 - percent / 100)
    lost = con.execute(f"select coalesce(sum(sales), 0) from abc where rank > {first_removed}").fetchall()[0][
        0
    ]
    return round(lost / sum(product[5] for product in products), 5)


results = {
    "products": len(products),
    "classes": records("from summary"),
    "sales_lost": {percent: sales_lost(percent) for percent in range(0, 61, 2)},
    "best_sellers": records("select description, sales, orders from abc order by rank limit 8"),
}
(HERE / "results.json").write_text(json.dumps(results, indent=1))
print(results["classes"])
