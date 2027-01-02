"""Apply the same ten rules in Python, to check the totals given by Power Query, and write the reports."""

import json
import re
from collections import Counter
from pathlib import Path

import pandas as pd
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

HERE = Path(__file__).parent
METALS = {"Yellow gold 750", "White gold 750", "Rose gold 750", "Platinum 950"}
STEPS = {"Not started": 0, "In progress": 1, "Approved": 2}

products = pd.read_csv(HERE / "data/products.csv", dtype=str, keep_default_na=False)
workshops = set(pd.read_csv(HERE / "data/workshops.csv")["Workshop"])
rules = pd.read_csv(HERE / "rules.csv").set_index("Rule")
copies = products["Product code"].value_counts()


def plausible(carats):
    return bool(re.fullmatch(r"\d+(\.\d+)?", carats)) and 0.01 <= float(carats) <= 50


def broken_rules(p):
    design, prototype, production = (STEPS[p[step]] for step in ("Design", "Prototype", "Production"))
    checks = {
        "R01": copies[p["Product code"]] > 1,
        "R02": not re.fullmatch(r"JW-\d{5}", p["Product code"]),
        "R03": p["Metal"] == "",
        "R04": p["Metal"] != "" and p["Metal"] not in METALS,
        "R05": p["Main stone"] != "None" and p["Carats"] == "",
        "R06": p["Carats"] != "" and not plausible(p["Carats"]),
        "R07": p["Customs code"] == "",
        "R08": p["Customs code"] not in ("", "711319"),
        "R09": p["Workshop"] not in workshops,
        "R10": prototype > design or production > prototype,
    }
    return [rule for rule, broken in checks.items() if broken]


products["Broken rules"] = products.apply(broken_rules, axis=1)
ready = products[products["Broken rules"].str.len() == 0].drop(columns="Broken rules")
blocked = products[products["Broken rules"].str.len() > 0]
report = blocked.explode("Broken rules")[["Product code", "Name", "Broken rules"]].rename(columns={"Broken rules": "Rule"})
report = report.merge(rules[["Check", "Who corrects it"]], left_on="Rule", right_index=True, how="left")
report = report.sort_values(["Who corrects it", "Rule", "Product code"], kind="stable")



def write_workbook():
    """The file given to the teams: a summary with formulas, the corrections to make and the products to load."""
    book = Workbook()
    dark, light = PatternFill("solid", fgColor="2B1B3D"), PatternFill("solid", fgColor="F3EAD7")

    def sheet(title, table, widths):
        ws = book.create_sheet(title)
        ws.append(list(table.columns))
        for row in table.itertuples(index=False):
            ws.append(list(row))
        for cell in ws[1]:
            cell.font, cell.fill = Font(bold=True, color="FFFFFF"), dark
        for column, width in zip("ABCDEFGHIJKLMN", widths):
            ws.column_dimensions[column].width = width
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

    summary = book.active
    summary.title = "Summary"
    summary.sheet_view.showGridLines = False
    summary["A1"] = "Product file, audit before the ERP migration"
    summary["A1"].font = Font(bold=True, size=16)
    lines = [
        ("Products checked", "=B4+B5"),
        ("Ready for the ERP", "=COUNTA('Ready for ERP'!A:A)-1"),
        ("Blocked, to correct first", "=COUNTA(Blocked!A:A)-1"),
        ("Share ready", "=B4/B3"),
    ]
    for row, (label, formula) in enumerate(lines, 3):
        summary.cell(row, 1, label)
        summary.cell(row, 2, formula).font = Font(bold=True, size=13)
    summary["B6"].number_format = "0%"
    for column, title in enumerate(["Rule", "Errors", "Check", "Who corrects it", "Why it matters"], 1):
        cell = summary.cell(8, column, title)
        cell.font, cell.fill = Font(bold=True, color="FFFFFF"), dark
    for row, (rule, line) in enumerate(rules.iterrows(), 9):
        values = [rule, f"=COUNTIF(Corrections!C:C,A{row})", line["Check"], line["Who corrects it"], line["Why it matters"]]
        for column, text in enumerate(values, 1):
            cell = summary.cell(row, column, text)
            cell.alignment = Alignment(vertical="center")
            if row % 2:
                cell.fill = light
    for column, width in zip("ABCDE", [27, 11, 52, 18, 70]):
        summary.column_dimensions[column].width = width

    sheet("Corrections", report, [15, 26, 8, 52, 18])
    sheet("Blocked", blocked.assign(**{"Broken rules": blocked["Broken rules"].str.join(", ")}), [15, 26] + [16] * 12 + [18])
    sheet("Ready for ERP", ready, [15, 26] + [16] * 12)
    book.save(HERE / "audit.xlsx")


write_workbook()

results = {
    "products": len(products),
    "ready": len(ready),
    "blocked": len(blocked),
    "share_ready": round(len(ready) / len(products), 3),
    "errors": len(report),
    "by_rule": {rule: int((report["Rule"] == rule).sum()) for rule in rules.index},
    "by_team": report["Who corrects it"].value_counts().to_dict(),
    "errors_per_blocked_product": dict(sorted(Counter(blocked["Broken rules"].str.len().tolist()).items())),
}
(HERE / "results.json").write_text(json.dumps(results, indent=1))
print(json.dumps(results, indent=1))
