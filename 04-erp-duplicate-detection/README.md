# Correcting inflated sales figures

![Correcting inflated sales figures](assets/cover.png)

Finds the sales recorded twice in a company's system, and keeps one reliable name per product.

In December 2010 the file shows £1,126,000 of sales. £380,000 of it was counted twice.

![Results](assets/results.png)

## How it works

`audit.sql` works in three steps.

1. Strictly identical rows are kept once. 34,335 rows are removed.
2. Codes that are not products are set aside: delivery fees, tests, gift vouchers.
3. For each product, the name kept is the one used in real sales. Stock notes typed in the name field, such as "wrongly coded" or "found", are ignored. There are 918 of them.

`audit.py` then gives a status to each product. 4,566 are reliable, 367 are rejected because they were never sold, and 173 need a decision, for example when a code was reused for another product.

## Files

- [`audit.sql`](audit.sql), the cleaning rules
- [`audit.py`](audit.py), the status of each product
- [`product_master.csv`](product_master.csv), the clean product list

## Run it

From the root of the repository, after `python download.py`:

```
python 04-erp-duplicate-detection/audit.py
```

## Data

- [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI Machine Learning Repository, CC BY 4.0

## Limits

Two identical rows are treated as an error. Some of them may be real purchases of the same product in the same order.

Almost all the double counting falls between 1 and 9 December 2010. The public file joins two yearly extracts, and both contain these nine days. It is a common trap when two exports are put together, and it is why the check comes before any report.

[All projects](../README.md)
