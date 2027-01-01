![Simulation of raw material shortages](assets/cover.png)

**Simulates a country halting its exports and lists the materials that industry would run short of.**

## 14 / 35 critical materials would lose over half their supply without China

**The problem.** A charger, a radar or an electric car depends on metals few people watch. If one country stops exporting, factories stop too.

**What I built.** I simulated an export stop for each country, one by one, across 35 critical materials.

**The result.** Without China, 14 of them lose more than half their supply. No other country could block more than two.

| **14/35** | **22** | **2** |
|:---:|:---:|:---:|
| materials lose half their supply without China | depend on too few countries | is the most any other country could block |

## Results

![Results](assets/results.png)

> **Worth knowing.** China's ban on gallium exports to the United States is only paused, until 27 January 2027. Gallium is in chargers, radars and 5G antennas.

## How it works

```mermaid
flowchart LR
    S1["<b>Collect</b><br/>US Geological Survey, 2025"]
    S2["<b>Measure</b><br/>Concentration index per mineral"]
    S3["<b>Stress</b><br/>Remove one country at a time"]
    S4["<b>Rank</b><br/>What to secure first"]
    S1 --> S2 --> S3 --> S4
```

## Inside the code

`supply_risk.sql`

```sql
create or replace table stress_test as                -- remove each country, count the minerals that lose half their supply
select country,
       count(*) filter (share > 0.50)                as lose_half,
       count(*) filter (share > 0.25)                as lose_a_quarter,
       count(*) filter (share > 0.05)                as supplies,
       string_agg(commodity, ', ' order by share desc) filter (share > 0.50) as which
from share group by country order by lose_half desc, lose_a_quarter desc;
```

## Run it

```
python 07-critical-mineral-supply-risk/supply_risk.py
```

## Source and limits

US Geological Survey, Mineral Commodity Summaries 2026, estimates for 2025. Primary production, without stocks or recycling. Concentrated means a Herfindahl index above 2,500.

[Back to all projects](../README.md)
