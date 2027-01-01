# Monthly report in one click

![Monthly report in one click](assets/cover.png)

Turns a raw sales file into an Excel report for management, and checks every total before showing it.

There are two versions. The Python one handles the full history, 1,067,371 rows, in about 2 seconds. That is more than an Excel sheet can hold. The VBA macro does the same job for one month, directly in Excel.

![Results](assets/results.png)

## How it works

The raw file contains rows recorded twice, delivery fees, tests and products without a price. Both versions remove them, then compare five totals with the ones calculated in SQL. If one is different, the report shows BLOCKED instead of the sales.

In December 2010 the file adds up to £1,126,445. Once it is cleaned, £758,090 is left.

![The workbook](assets/workbook.png)

To use the macro:

1. In Excel, press `Alt + F11`, then **File > Import File** and choose `MonthEnd.bas`.
2. Press `Alt + F8` and run `RunMonthEnd`.
3. Choose `sales_2010_12.csv`, then `control_totals.csv`.

## Files

- [`MonthEnd.bas`](MonthEnd.bas), the VBA macro
- [`sales_2010_12.csv`](sales_2010_12.csv), the raw sales of December 2010
- [`control_totals.csv`](control_totals.csv), the totals the macro has to match
- [`boardroom_report.py`](boardroom_report.py), the Python version, for the full history
- [`boardroom_report.xlsx`](boardroom_report.xlsx), the workbook it produces, with 161 formulas
- [`prepare.py`](prepare.py), creates the two files read by the macro

## Run it

From the root of the repository, after `python download.py`:

```
python 02-automated-financial-reporting/boardroom_report.py
python 02-automated-financial-reporting/prepare.py
```

## Data

- [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI Machine Learning Repository, CC BY 4.0

## Limits

Two identical rows are treated as an error. Some of them may be real purchases of the same product in the same order.

[All projects](../README.md)
