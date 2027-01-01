"""Build the sales report in Excel from the raw file, over a million rows, and check its totals."""

import json
import time
from pathlib import Path

import duckdb
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

HERE = Path(__file__).parent
ROOT = HERE.parent
DARK, RED, LIGHT, GREY = "121212", "6D1326", "F0ECE4", "555555"

started = time.perf_counter()

# ---- 1. Clean the sales, with the rules of project 04

con = duckdb.connect()
con.execute(f"create view source as select * from '{ROOT}/data/retail.parquet'")
con.execute((ROOT / "04-erp-duplicate-detection/audit.sql").read_text())
con.execute("""
    create table sales as
    select d.*, g.chosen_label, Quantity * Price as amount, Invoice ilike 'C%' as is_refund
    from deduplicated d join golden_record g using (code)
    where Price > 0
""")


def value(query):
    return con.execute(query).fetchall()[0][0]


months = con.execute("""
    select strftime(InvoiceDate, '%Y-%m') as month,
           sum(amount) filter (not is_refund) as gross,
           -coalesce(sum(amount) filter (is_refund), 0) as refunds,
           count(distinct Invoice) filter (not is_refund) as invoices,
           count(distinct CustomerID) as customers
    from sales group by 1 order by 1
""").fetchall()

countries = con.execute("""
    select Country, sum(amount) as net, count(distinct Invoice) filter (not is_refund) as invoices
    from sales group by 1 order by 2 desc limit 15
""").fetchall()

products = con.execute("""
    select code, chosen_label, sum(Quantity)::bigint as quantity, sum(amount) as net,
           -coalesce(sum(amount) filter (is_refund), 0) as refunds
    from sales group by 1, 2 order by 4 desc limit 50
""").fetchall()

received = value("select count(*) from raw_rows")
unique_rows = value("select count(*) from deduplicated")
not_products = value("select count(*) from deduplicated join codes using (code) where not is_product")
no_price = value("""
    select count(*) from deduplicated join codes using (code)
    where is_product and not coalesce(Price > 0, false)
""")
kept = value("select count(*) from sales")
net_sales = value("select sum(amount) from sales")

# ---- 2. Write the workbook

workbook = Workbook()
summary = workbook.active
summary.title = "Summary"


def write_table(title, headers, widths, formats, rows):
    """One sheet per table, a dark header row and one number format per column."""
    sheet = workbook.create_sheet(title)
    for column, (header, width) in enumerate(zip(headers, widths), start=1):
        cell = sheet.cell(1, column, header)
        cell.font = Font(name="Arial", bold=True, color="FFFFFF", size=10)
        cell.fill = PatternFill("solid", fgColor=DARK)
        cell.alignment = Alignment(wrap_text=True, vertical="center")
        sheet.column_dimensions[get_column_letter(column)].width = width
    for line, row in enumerate(rows, start=2):
        for column, content in enumerate(row, start=1):
            cell = sheet.cell(line, column, content)
            cell.font = Font(name="Arial", size=10)
            cell.number_format = formats[column - 1]
    sheet.freeze_panes = "A2"
    return sheet


last = len(months) + 1  # last row of the Monthly sheet
month_rows = []
for i, (month, gross, refunds, invoices, customers) in enumerate(months, start=2):
    has_previous_year = i >= 14 and month != "2011-12"
    month_rows.append(
        [
            month,
            gross,
            refunds,
            f"=B{i}-C{i}",
            invoices,
            customers,
            f"=IF(E{i}=0,0,B{i}/E{i})",
            f"=IF(B{i}=0,0,C{i}/B{i})",
            f"=D{i}/D{i - 12}-1" if has_previous_year else None,
        ]
    )

monthly = write_table(
    "Monthly",
    ["Month", "Gross sales £", "Refunds £", "Net sales £", "Invoices", "Active customers"]
    + ["Average basket £", "Refund rate", "Year on year"],
    [11, 16, 13, 15, 11, 13, 15, 13, 17],
    ["@"] + ["#,##0"] * 6 + ["0.0%", "+0.0%;-0.0%"],
    month_rows,
)
note = monthly.cell(last + 2, 1, "December 2011 stops on the 9th, so its change is not computed.")
note.font = Font(name="Arial", italic=True, size=9)

share = f"/SUM(Monthly!$D$2:$D${last})"
by_country = write_table(
    "Countries",
    ["Country", "Net sales £", "Invoices", "Share of sales"],
    [22, 16, 12, 13],
    ["@", "#,##0", "#,##0", "0.0%"],
    [[*row, f"=B{i}{share}"] for i, row in enumerate(countries, start=2)],
)
write_table(
    "Products",
    ["Code", "Product", "Net quantity", "Net sales £", "Refunds £", "Share of sales"],
    [10, 42, 15, 15, 13, 13],
    ["@", "@", "#,##0", "#,##0", "#,##0", "0.0%"],
    [[*row, f"=D{i}{share}"] for i, row in enumerate(products, start=2)],
)
write_table(
    "Checks",
    ["Check", "Value", "Origin"],
    [58, 18, 34],
    ["@", "#,##0", "@"],
    [
        ["Rows received", received, "Source file"],
        ["Identical rows removed", received - unique_rows, "Rule 1"],
        ["Rows that are not products (fees, tests, vouchers)", not_products, "Rule 2"],
        ["Product rows without a price (stock moves)", no_price, "Rule 3"],
        ["Rows kept in the report", kept, "Used by every sheet"],
        [],
        ["Row gap (must be 0)", "=B2-B3-B4-B5-B6", "Formula"],
        ["Net sales in the database £", net_sales, "SQL query"],
        ["Net sales in the workbook £", f"=SUM(Monthly!D2:D{last})", "Formula"],
        ["Sales gap (must be 0)", "=ROUND(B9-B10,2)", "Formula"],
        ["Verdict", '=IF(AND(B8=0,B11=0),"Report validated","To be checked")', "Formula"],
    ],
)

# ---- 3. Summary sheet, with the key figures and two charts

summary.sheet_view.showGridLines = False
for column, width in zip("ABCDEF", (3, 23, 23, 23, 23, 3)):
    summary.column_dimensions[column].width = width

summary["B2"] = "Sales performance"
summary["B2"].font = Font(name="Arial", size=20, bold=True)
summary["B3"] = "UK gift retailer, December 2009 to December 2011, in pounds"
summary["B3"].font = Font(name="Arial", size=10, color=GREY)

gross_total = f"SUM(Monthly!B2:B{last})"
invoice_total = f"SUM(Monthly!E2:E{last})"
key_figures = {
    "B": ("Net sales", f"=SUM(Monthly!D2:D{last})", "£#,##0"),
    "C": ("Invoices", f"={invoice_total}", "#,##0"),
    "D": ("Average basket", f"={gross_total}/{invoice_total}", "£#,##0"),
    "E": ("Refund rate", f"=SUM(Monthly!C2:C{last})/{gross_total}", "0.0%"),
}
for column, (label, formula, number_format) in key_figures.items():
    summary[f"{column}5"] = label
    summary[f"{column}5"].font = Font(name="Arial", size=10, color=GREY)
    summary[f"{column}6"] = formula
    summary[f"{column}6"].number_format = number_format
    summary[f"{column}6"].font = Font(name="Arial", size=20, bold=True, color=RED if column == "B" else DARK)
    for line in (5, 6):
        summary[f"{column}{line}"].fill = PatternFill("solid", fgColor=LIGHT)
        summary[f"{column}{line}"].alignment = Alignment(horizontal="left", indent=1)

summary["B8"] = "Checks"
summary["B8"].font = Font(name="Arial", size=10)
summary["C8"] = "=Checks!B12"
summary["C8"].font = Font(name="Arial", size=10, bold=True)


def add_chart(chart, title, position, height):
    chart.title = title
    chart.title.overlay = False
    chart.legend = None
    chart.roundedCorners = False
    chart.x_axis.delete = chart.y_axis.delete = False
    chart.y_axis.number_format = "#,##0"
    chart.width, chart.height = 18.5, height
    summary.add_chart(chart, position)


line = LineChart()
line.add_data(Reference(monthly, min_col=4, min_row=1, max_row=last), titles_from_data=True)
line.set_categories(Reference(monthly, min_col=1, min_row=2, max_row=last))
line.series[0].graphicalProperties.line.solidFill = RED
line.series[0].smooth = False
add_chart(line, "Monthly net sales (£)", "B11", 8)

# The United Kingdom is the first row, the chart starts after it
bars = BarChart()
bars.type = "bar"
bars.add_data(Reference(by_country, min_col=2, min_row=3, max_row=7))
bars.set_categories(Reference(by_country, min_col=1, min_row=3, max_row=7))
bars.series[0].graphicalProperties.solidFill = DARK
bars.x_axis.scaling.orientation = "maxMin"
add_chart(bars, "Top five export markets (£)", "B28", 7)

for sheet in workbook:
    sheet.page_setup.orientation = "landscape"
    sheet.page_setup.fitToWidth = 1
    sheet.page_setup.fitToHeight = 0
    sheet.sheet_properties.pageSetUpPr.fitToPage = True
summary.page_setup.orientation = "portrait"
summary.page_setup.fitToHeight = 1
summary.print_area = "A1:F43"

workbook.save(HERE / "boardroom_report.xlsx")
seconds = time.perf_counter() - started

formulas = sum(
    str(cell.value).startswith("=") for sheet in workbook for row in sheet.iter_rows() for cell in row
)
report = {
    "seconds": round(seconds, 1),
    "rows_received": received,
    "rows_kept": kept,
    "formulas": formulas,
    "sheets": len(workbook.sheetnames),
    "net_sales": round(net_sales, 2),
}
(HERE / "report_run.json").write_text(json.dumps(report, indent=1))
print(report)
