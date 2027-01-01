![Who to call first in a sales campaign](assets/cover.png)

**Ranks customers by how likely they are to buy, so that the sales team starts with the right ones.**

## 3 times more sales per call, when you start with the 10% of customers most likely to buy

**The problem.** A bank calls its customers one after another to offer a savings product. Nine calls out of ten end with a no.

**What I built.** I studied 20,594 past calls to learn which profiles say yes, then ranked 20,594 other customers from the most to the least likely.

**The result.** The first 10% of the list brings in a third of all sales. The team could stop halfway and still keep 72% of them.

| **1 in 3** | **68%** | **41,188** |
|:---:|:---:|:---:|
| sales made with just 10% of the calls | of customers who had said yes before bought again | real calls studied |

## Results

![Results](assets/results.png)

## How it works

```mermaid
flowchart LR
    S1["<b>Learn</b><br/>Half of past calls, who said yes"]
    S2["<b>Score</b><br/>A chance of buying for each profile"]
    S3["<b>Rank</b><br/>The call list, best customers first"]
    S4["<b>Check</b><br/>On the other half, never seen before"]
    S1 --> S2 --> S3 --> S4
```

## Inside the code

`campaign.sql`

```sql
create or replace table profile as
select last_campaign, contact, age_group, job, count(*) as calls, sum(sale) as sales,
       (sum(sale) + 20 * (select avg(sale) from calls where id % 2 = 1)) / (count(*) + 20) as score
from calls where id % 2 = 1 group by all;
```

## Run it

```
python 08-campaign-call-targeting/campaign.py
```

## Source and limits

Bank Marketing, UCI, a Portuguese bank, 41,188 calls between 2008 and 2010. The length of the call is left out, as it is only known afterwards. Results on past data, a new campaign would need its own check.

[Back to all projects](../README.md)
