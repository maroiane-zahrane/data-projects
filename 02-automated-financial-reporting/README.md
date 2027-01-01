![Monthly report in one click](assets/cover.png)

**Turns a raw sales file into an Excel report ready for management, with every total checked.**

## 2 seconds to turn one million rows of sales into a finished Excel report

**The problem.** At the end of every month, someone spends hours pasting figures into Excel. One broken formula, and management decides on the wrong number.

**What I built.** One command imports the raw file, cleans it, checks it against the database and lays out the report.

**The result.** The workbook is ready in 2 seconds. If a single total does not match the database, the report is not released.

| **1,067,371** | **5** | **161** |
|:---:|:---:|:---:|
| rows processed, more than one Excel sheet can hold | checks to pass before publishing | live formulas, so every total can be traced |

## Results

![Results](assets/results.png)

> **Worth knowing.** The raw file has 1,067,371 rows. One Excel sheet stops at 1,048,576, so the end would vanish.

## How it works

```mermaid
flowchart LR
    S1["<b>Import</b><br/>Raw monthly file, 65,004 rows"]
    S2["<b>Clean</b><br/>Duplicates, fees, tests"]
    S3["<b>Reconcile</b><br/>Against an independent SQL total"]
    S4["<b>Publish</b><br/>Or block the report"]
    S1 --> S2 --> S3 --> S4
```

## Inside the code

`MonthEnd.bas`

```vb
Private Function AlreadySeen(ByVal s As String) As Boolean
    ' Hash table with open addressing. Case sensitive on purpose: product 85123a is not 85123A.
    Dim h As Long, i As Long
    h = 7
    For i = 1 To Len(s)
        h = (h * 31 + (AscW(Mid(s, i, 1)) And 65535)) Mod SLOTS
    Next i
    Do While Len(keys(h)) > 0
        If StrComp(keys(h), s, vbBinaryCompare) = 0 Then AlreadySeen = True: Exit Function
        h = h + 1
        If h = SLOTS Then h = 0
    Loop
    keys(h) = s
```

## The workbook

![Excel workbook](assets/workbook.png)

## Use the macro

1. Open a blank workbook in Excel, press `Alt + F11`, then **File, Import File** and pick `MonthEnd.bas`.
2. Press `Alt + F8` and run `RunMonthEnd`.
3. Choose `sales_2010_12.csv`, then `control_totals.csv`. Expected result in `month_end_expected.json`.

## Run it

```
python 02-automated-financial-reporting/boardroom_report.py
python 02-automated-financial-reporting/prepare.py
```

## Source and limits

Online Retail II, UCI, a UK retailer, 2009 to 2011. The VBA macro handles one month, the Python version the full history. Two identical rows can sometimes be a real double purchase.

[Back to all projects](../README.md)
