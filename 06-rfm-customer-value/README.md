![Customers to win back before they leave](assets/cover.png)

**Sorts customers by their purchases to show who to keep, who to call back and where to spend the marketing budget.**

## £247,000 of yearly purchases at risk, from 163 good customers spotted in time to call them back

**The problem.** Most companies treat every customer the same way. The best one gets the same offer as the one who will never return.

**What I built.** I scored each customer on three things, the last purchase, how often they buy and how much. Then I compared with the following year.

**The result.** 163 good customers had quietly stopped ordering. Together they spent £247,000 a year, and the tool lists who to call. It also picks out the best customers, the 19% who bring in 66% of sales.

| **95%** | **25×** | **163** |
|:---:|:---:|:---:|
| of the best customers came back the next year | more sales from a top customer than from a dormant one | good customers to call back now |

## Results

![Results](assets/results.png)

> **Worth knowing.** A customer who has bought once comes back 77% of the time. After a seventh order, it is 86%.

## How it works

```mermaid
flowchart LR
    S1["<b>Score</b><br/>Last purchase, how often, how much"]
    S2["<b>Segment</b><br/>5 groups, with simple rules"]
    S3["<b>Wait</b><br/>12 months of real sales"]
    S4["<b>Judge</b><br/>The ranking against real sales"]
    S1 --> S2 --> S3 --> S4
```

## Inside the code

`customers.sql`

```sql
create or replace macro rfm(start_at, end_at) as table
select client, sum(amount) as total_value, count(distinct Invoice) filter (not is_refund) as frequency,
       date_diff('day', max(InvoiceDate) filter (not is_refund)::date, max(end_at)::date) as recency
from sales where InvoiceDate >= start_at and InvoiceDate < end_at group by client having count(*) filter (not is_refund) > 0;

create or replace macro segment(f, r) as case
  when f >= 6 and r <= 60 then '1 Champions' when f >= 3 and r <= 120 then '2 Regulars'
  when f >= 3 then '3 Slipping away' when r <= 120 then '4 Recent buyers' else '5 Dormant' end;
```

## Run it

```
python 06-rfm-customer-value/customers.py
```

## Source and limits

Online Retail II, UCI, mostly wholesale customers, 2009 to 2011. Shares are measured among customers already known, new ones excluded. No campaign was run, so the gain from acting still needs a test.

[Back to all projects](../README.md)
