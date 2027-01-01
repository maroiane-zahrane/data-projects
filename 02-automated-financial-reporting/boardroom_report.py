"""From a raw export of over a million rows to a self checking boardroom workbook, in one command."""
import json, pathlib, time, duckdb
from openpyxl import Workbook
from openpyxl.chart import LineChart, BarChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
T = time.perf_counter(); ICI = pathlib.Path(__file__).parent; R = ICI.parent
c = duckdb.connect(); c.execute(f"create view source as select * from '{R}/data/retail.parquet'")
c.execute((R / "04-erp-duplicate-detection/audit.sql").read_text())
c.execute("""create table sales as select d.*, r.chosen_label from deduplicated d join golden_record r using(code) where Price > 0""")
mois = c.sql("""select strftime(InvoiceDate,'%Y-%m') m, sum(Quantity*Price) filter(Invoice not ilike 'C%') raw_rows, -coalesce(sum(Quantity*Price) filter(Invoice ilike 'C%'),0) avoirs,
  count(distinct Invoice) filter(Invoice not ilike 'C%') factures, count(distinct CustomerID) clients from sales group by 1 order by 1""").fetchall()
pays = c.sql("select Country, sum(Quantity*Price) ca, count(distinct Invoice) filter(Invoice not ilike 'C%') f from sales group by 1 order by 2 desc limit 15").fetchall()
art = c.sql("select code, chosen_label, sum(Quantity)::bigint q, sum(Quantity*Price) ca, -coalesce(sum(Quantity*Price) filter(Invoice ilike 'C%'),0) av from sales group by 1,2 order by 4 desc limit 50").fetchall()
n = lambda s: c.sql(s).fetchall()[0][0]
CTRL = [("Rows received", n("select count(*) from raw_rows"), "Source file"),
        ("Identical rows removed", n("select count(*) from raw_rows")-n("select count(*) from deduplicated"), "Rule 1"),
        ("Rows that are not products (fees, tests, vouchers)", n("select count(*) from deduplicated join codes using(code) where not is_product"), "Rule 2"),
        ("Product rows without a price (stock moves)", n("select count(*) from deduplicated join codes using(code) where is_product and not coalesce(Price > 0, false)"), "Rule 3"),
        ("Rows kept in the report", n("select count(*) from sales"), "Base of all tabs")]
total_sql = n("select sum(Quantity*Price) from sales")
F = "Arial"; ENC, ROUGE, PALE = "121212", "6D1326", "F0ECE4"
wb = Workbook(); s = wb.active; s.title = "Summary"
def tete(w, l, cols, larg):
    for i, (t, g) in enumerate(zip(cols, larg), 1):
        x = w.cell(l, i, t); x.font = Font(name=F, bold=True, color="FFFFFF", size=10); x.fill = PatternFill("solid", fgColor=ENC); x.alignment = Alignment(wrap_text=True, vertical="center"); w.column_dimensions[L(i)].width = g
    w.freeze_panes = w.cell(l+1, 1)
def corps(w, l, rows, fmt):
    for i, r in enumerate(rows, l):
        for j, v in enumerate(r, 1):
            x = w.cell(i, j, v); x.font = Font(name=F, size=10); x.number_format = fmt[j-1]
    return l + len(rows) - 1
m = wb.create_sheet("Monthly"); tete(m, 1, ["Month","Gross sales £","Refunds £","Net sales £","Invoices","Active customers","Average basket £","Refund rate","Year on year"], [11,16,13,15,11,13,15,13,17])
rows = [(a,b,av,f"=B{i}-C{i}",f,k,f"=IF(E{i}=0,0,B{i}/E{i})",f"=IF(B{i}=0,0,C{i}/B{i})", f"=D{i}/D{i-12}-1" if i >= 14 and a != "2011-12" else None) for i,(a,b,av,f,k) in enumerate(mois, 2)]
fin = corps(m, 2, rows, ["@","#,##0","#,##0","#,##0","#,##0","#,##0","#,##0","0.0%","+0.0%;-0.0%"])
m.cell(fin+2, 1, "December 2011 is partial (stops on the 9th), so its change is not computed.").font = Font(name=F, italic=True, size=9)
p = wb.create_sheet("Countries"); tete(p, 1, ["Countries","Net sales £","Invoices","Share of sales"], [22,16,12,13]); corps(p, 2, [(a,b,f,f"=B{i}/SUM(Monthly!$D$2:$D${fin})") for i,(a,b,f) in enumerate(pays,2)], ["@","#,##0","#,##0","0.0%"])
a = wb.create_sheet("Products"); tete(a, 1, ["Code","Clean label","Net quantity","Net sales £","Refunds £","Share of sales"], [10,42,15,15,13,13]); corps(a, 2, [(x[0],x[1],x[2],x[3],x[4],f"=D{i}/SUM(Monthly!$D$2:$D${fin})") for i,x in enumerate(art,2)], ["@","@","#,##0","#,##0","#,##0","0.0%"])
k = wb.create_sheet("Checks"); tete(k, 1, ["Check","Value","Origin"], [58,18,34]); corps(k, 2, CTRL, ["@","#,##0","@"])
corps(k, 8, [("Row gap (must be 0)", "=B2-B3-B4-B5-B6", "Formula"), ("Net sales from the database £", total_sql, "Independent SQL query"), ("Net sales in the workbook £", f"=SUM(Monthly!D2:D{fin})", "Formula"), ("Sales gap (must be 0)", "=ROUND(B9-B10,2)", "Formula"), ("Verdict", '=IF(AND(B8=0,B11=0),"Report validated","To be checked")', "Formula")], ["@","#,##0","@"])
s.sheet_view.showGridLines = False
for col, w in zip("ABCDEFGH", (3,23,23,23,23,3,3,3)): s.column_dimensions[col].width = w
s["B2"] = "Sales performance"; s["B2"].font = Font(name=F, size=20, bold=True)
s["B3"] = "UK gift retailer, December 2009 to December 2011, in pounds"; s["B3"].font = Font(name=F, size=10, color="555555")
for col, t, f, fm in (("B","Net sales",f"=SUM(Monthly!D2:D{fin})","£#,##0"),("C","Invoices",f"=SUM(Monthly!E2:E{fin})","#,##0"),("D","Average basket",f"=SUM(Monthly!B2:B{fin})/SUM(Monthly!E2:E{fin})","£#,##0"),("E","Refund rate",f"=SUM(Monthly!C2:C{fin})/SUM(Monthly!B2:B{fin})","0.0%")):
    s[f"{col}5"] = t; s[f"{col}5"].font = Font(name=F, size=10, color="555555"); s[f"{col}6"] = f; s[f"{col}6"].number_format = fm; s[f"{col}6"].font = Font(name=F, size=20, bold=True, color=ROUGE if col == "B" else ENC)
    for l in (5,6): s[f"{col}{l}"].fill = PatternFill("solid", fgColor=PALE); s[f"{col}{l}"].alignment = Alignment(horizontal="left", indent=1)
s["B8"] = "Checks"; s["C8"] = "=Checks!B12"
for x in ("B8","C8"): s[x].font = Font(name=F, size=10, bold=x=="C8")
def graphe(ch, titre, ou, w, h):
    ch.title = titre; ch.title.overlay = False; ch.roundedCorners = False; ch.legend = None; ch.x_axis.delete = ch.y_axis.delete = False; ch.width, ch.height = w, h; ch.y_axis.number_format = "#,##0"; s.add_chart(ch, ou)
g = LineChart(); g.add_data(Reference(m, min_col=4, min_row=1, max_row=fin), titles_from_data=True); g.set_categories(Reference(m, min_col=1, min_row=2, max_row=fin)); g.series[0].graphicalProperties.line.solidFill = ROUGE; g.series[0].smooth = False; graphe(g, "Monthly net sales (£)", "B11", 18.5, 8)
b = BarChart(); b.type = "bar"; b.add_data(Reference(p, min_col=2, min_row=2, max_row=7)); b.set_categories(Reference(p, min_col=1, min_row=3, max_row=7)); b.series[0].val.numRef.f = "'Countries'!$B$3:$B$7"; b.series[0].graphicalProperties.solidFill = "14110F"; b.x_axis.scaling.orientation = "maxMin"; graphe(b, "Top five export markets (£)", "B28", 18.5, 7)
for w in wb: w.page_setup.orientation = "landscape"; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True
s.page_setup.orientation = "portrait"; s.page_setup.fitToHeight = 1; s.print_area = "A1:F43"
wb.save(R / "02-automated-financial-reporting/boardroom_report.xlsx"); d = time.perf_counter() - T
formules = sum(1 for w in wb for r in w.iter_rows() for x in r if isinstance(x.value, str) and x.value.startswith("="))
json.dump({"secondes": d, "lignes": CTRL[0][1], "retenues": CTRL[-1][1], "formules": formules, "onglets": len(wb.sheetnames), "ca": total_sql}, open(R / "02-automated-financial-reporting/report_run.json", "w"), indent=1)
print(f"{CTRL[0][1]} lignes, {formules} formules, {d:.1f} s", total_sql, CTRL)
