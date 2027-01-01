# Best sellers and slow movers

![Best sellers and slow movers](assets/cover.png)

Sorts the 3,532 products of a retailer into three classes, to decide what must never run out and what takes up space for nothing.

773 products make 80% of the sales. At the other end, 1,129 products make 1%.

![Results](assets/results.png)

## How it works

`stock.sql` ranks the products by sales over twelve months, refunds deducted. `stock.py` writes the result in an Excel workbook.

The workbook has 7,080 formulas. Change one of the two yellow cells and the three classes are calculated again.

## Files

- [`stock-abc.xlsx`](stock-abc.xlsx), the workbook
- [`stock.sql`](stock.sql), the ranking
- [`stock.py`](stock.py), writes the workbook

## Run it

From the root of the repository, after `python download.py`:

```
python 07-stock-abc-analysis/stock.py
```

## Data

- [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI Machine Learning Repository, CC BY 4.0

## Limits

Products launched in the last three months are left out, they have not had time to sell. The file has no stock levels and no margins, and both matter before a product is dropped.

[All projects](../README.md)
