![Best sellers and slow movers](assets/cover.png)

**Ranks a whole catalogue to show what must never run out and what just takes up space in the warehouse.**

## 1 in 3 products barely sells. Together, they bring in just 1% of sales

**The problem.** A retailer with 3,532 products pays to store all of them. Nobody can say which ones are worth the space.

**What I built.** An Excel workbook sorts every product into three groups, the essentials, the regulars and the slow movers. Change one threshold and everything updates.

**The result.** 773 products bring in 80% of sales and must never run out. Another 1,129 bring in 1% and could leave the catalogue with almost no effect on sales.

| **773** | **1,129** | **7,080** |
|:---:|:---:|:---:|
| products bring in 80% of sales | products to clear or stop ordering | Excel formulas, all live and traceable |

## Results

![Results](assets/results.png)

## How it works

```mermaid
flowchart LR
    S1["<b>Gather</b><br/>12 months of sales, refunds deducted"]
    S2["<b>Rank</b><br/>From the best seller to the least sold"]
    S3["<b>Group</b><br/>Essentials, regulars, slow movers"]
    S4["<b>Decide</b><br/>Restock, automate or stop"]
    S1 --> S2 --> S3 --> S4
```

## Inside the code

`stock.sql`

```sql
create or replace table abc as
select *, sum(sales) over (order by sales desc, code) / sum(sales) over () as cumulative,
       row_number() over (order by sales desc, code) as rank,
       case when cumulative - sales / sum(sales) over () < 0.80 then 'A'
            when cumulative - sales / sum(sales) over () < 0.99 then 'B'
            else 'C' end as class
from product order by rank;
```

## Excel workbook

[stock-abc.xlsx](stock-abc.xlsx) holds 7,080 live formulas. Change a yellow cell and every group is calculated again.

## Run it

```
python 07-stock-abc-analysis/stock.py
```

## Source and limits

Online Retail II, UCI, a UK gift retailer, 12 months to December 2011. Products launched in the last three months are left out, as they have not had time to sell. Amounts in pounds.

[Back to all projects](../README.md)
