![Correcting inflated sales figures](assets/cover.png)

**Finds sales recorded twice in a company's ERP and restores the real figure before it reaches management.**

## £380,000 of sales that did not exist, counted twice by mistake in a single month

**The problem.** One month of sales looked exceptional. On that basis, a company could hire or order too much stock.

**What I built.** I compared every row with all the others and removed the ones recorded twice.

**The result.** The file showed £1,126,000 of sales. The real figure was £747,000. Nothing in the file hinted at the error.

| **34,335** | **918** | **173** |
|:---:|:---:|:---:|
| rows recorded twice | stock notes mistaken for product names | doubtful cases left for a human to decide |

## Results

![Results](assets/results.png)

> **Worth knowing.** 918 notes such as “wrongly coded”, “found” or “smashed” were passing for product names.

## How it works

```mermaid
flowchart LR
    S1["<b>Compare</b><br/>Every row with every other"]
    S2["<b>Clean</b><br/>Codes, case, punctuation"]
    S3["<b>Elect</b><br/>The name used in real sales"]
    S4["<b>Flag</b><br/>Doubtful cases to a human"]
    S1 --> S2 --> S3 --> S4
```

## Inside the code

`audit.sql`

```sql
-- R1: strictly identical rows
create or replace table deduplicated as
select * exclude k from (
  select *, row_number() over (partition by Invoice, StockCode, Description, Quantity, InvoiceDate, Price, CustomerID, Country order by id) as k from raw_rows
) where k = 1;
```

## Run it

```
python 04-erp-duplicate-detection/audit.py
```

## Source and limits

Online Retail II, UCI, a UK retailer, 2009 to 2011. £379,722 is December 2010. Two identical rows can sometimes be a real double purchase.

[Back to all projects](../README.md)
