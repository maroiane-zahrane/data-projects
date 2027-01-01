"""Which products carry the sales, and which ones only take up space. Result in SQL and in a live Excel workbook."""
import duckdb, json, os, pathlib
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import CellIsRule
from openpyxl.worksheet.properties import PageSetupProperties
from openpyxl.utils import get_column_letter
H = pathlib.Path(__file__).parent; os.chdir(H.parent)
c = duckdb.connect(); c.execute((H / "stock.sql").read_text())
rows = c.sql("select code, description, units, orders, last_sale, sales from abc order by rank").fetchall(); n = len(rows) + 1
wb = Workbook(); s = wb.active; s.title = "Summary"; p = wb.create_sheet("Products")
F = lambda **k: Font(name="Arial", **k); dark = PatternFill("solid", fgColor="16161B"); soft = PatternFill("solid", fgColor="F5F5F3"); yellow = PatternFill("solid", fgColor="FFF3B0")
head = ["Code", "Product", "Units sold", "Orders", "Last sale", "Sales (£)", "Cumulative share", "Class"]
p.append(head)
for i, r in enumerate(rows, 2):
    p.append([*r, f"=SUM(F$2:F{i})/SUM(F$2:F${n})" if i == 2 else f"=G{i-1}+F{i}/SUM(F$2:F${n})", f'=IF(G{i}-F{i}/SUM(F$2:F${n})<Summary!$C$5,"A",IF(G{i}-F{i}/SUM(F$2:F${n})<Summary!$C$6,"B","C"))'])
for row in p.iter_rows(min_row=2):
    for x in row: x.font = F(size=10)
    row[2].number_format = row[3].number_format = "#,##0"; row[4].number_format = "dd/mm/yyyy"; row[5].number_format = "#,##0"; row[6].number_format = "0.0%"; row[7].alignment = Alignment(horizontal="center")
for x in p[1]: x.font = F(bold=True, color="FFFFFF"); x.fill = dark
for k, w in enumerate((11, 42, 12, 10, 13, 13, 18, 9), 1): p.column_dimensions[get_column_letter(k)].width = w
p.freeze_panes = "A2"; p.auto_filter.ref = f"A1:H{n}"
for v, col in (("A", "BFE8CF"), ("B", "FFE7A3"), ("C", "FFC9BD")): p.conditional_formatting.add(f"H2:H{n}", CellIsRule(operator="equal", formula=[f'"{v}"'], fill=PatternFill("solid", bgColor=col)))
s["B2"] = "Which products carry the sales?"; s["B2"].font = F(size=20, bold=True)
s["B3"] = "12 months of sales, December 2010 to December 2011. Change a yellow cell and the whole workbook follows."; s["B3"].font = F(size=10, color="63636C")
for a, t, v in ((5, "Class A, products making up to this share of sales", .8), (6, "Class B, up to this share", .99)):
    s[f"B{a}"] = t; s[f"C{a}"] = v; s[f"C{a}"].number_format = "0%"; s[f"C{a}"].fill = yellow; s[f"C{a}"].font = F(color="0000FF", bold=True); s[f"B{a}"].font = F()
for k, t in enumerate(["Class", "Products", "Share of products", "Sales (£)", "Share of sales", "What to do"]): x = s.cell(8, 2 + k, t); x.font = F(bold=True, color="FFFFFF"); x.fill = dark
for a, (v, t) in enumerate((("A", "Never run out, check every week"), ("B", "Reorder automatically"), ("C", "Clear the stock or stop ordering")), 9):
    for k, f in enumerate((v, f'=COUNTIF(Products!H$2:H${n},B{a})', f"=C{a}/C$12", f'=SUMIF(Products!H$2:H${n},B{a},Products!F$2:F${n})', f"=E{a}/E$12", t)):
        x = s.cell(a, 2 + k, f); x.font = F(size=12, bold=k == 0); x.fill = soft; x.number_format = ("General", "#,##0", "0%", "#,##0", "0%", "General")[k]
for k, f in enumerate(("Total", "=SUM(C9:C11)", "=SUM(D9:D11)", "=SUM(E9:E11)", "=SUM(F9:F11)", "")): x = s.cell(12, 2 + k, f or None); x.font = F(size=12, bold=True); x.number_format = ("General", "#,##0", "0%", "#,##0", "0%", "General")[k]
s["B14"] = "Source Online Retail II, UCI, a UK gift retailer. Products launched in the last three months are left out."; s["B14"].font = F(size=9, color="63636C")
for k, w in zip("ABCDEFG", (3, 50, 13, 19, 15, 16, 36)): s.column_dimensions[k].width = w
s.sheet_view.showGridLines = False; s.page_setup.orientation = 'landscape'; s.page_setup.fitToWidth, s.page_setup.fitToHeight = 1, 0; s.sheet_properties.pageSetUpPr = PageSetupProperties(fitToPage=True); wb.save(H / "stock-abc.xlsx")
tab = lambda v: json.loads(c.sql(f"select * from {v}").df().to_json(orient="records"))
r = dict(products=len(rows), summary=tab("summary"), curve=[c.sql(f"select coalesce(sum(sales),0)/(select sum(sales) from abc) from abc where rank > {len(rows)}*(1-{k}/100.0)").fetchall()[0][0] for k in range(0, 61, 2)],
  top=tab("(select description, sales, orders from abc order by rank limit 8)"), bottom=tab("(select description, sales, orders from abc where orders>1 order by rank desc limit 8)"))
json.dump(r, open(H / "results.json", "w"), indent=1); print(r)
