# Cleaning a product file before an ERP migration

![Cleaning a product file before an ERP migration](assets/cover.png)

Checks every product record of a jewellery house before it is loaded in a new ERP, and tells each team what to correct.

Of the 150 records, 55 can be loaded today. The other 95 are blocked, with 160 errors to correct. Once an error is in the ERP, it spreads to the stocks, the orders and the sales, so it is cheaper to stop it at the door.

![Results](assets/results.png)

## The ten rules

| | Check | Who corrects it | Errors |
|---|---|---|---:|
| R01 | The product code is used only once | Product data | 6 |
| R02 | The product code is written JW-00000 | Product data | 4 |
| R03 | The metal is filled in | Design | 31 |
| R04 | The metal is one of the four in use | Product data | 6 |
| R05 | A product with a stone has its carats | Design | 27 |
| R06 | The carats are a number between 0.01 and 50 | Product data | 4 |
| R07 | The customs code is filled in | Customs | 28 |
| R08 | The customs code is the one for gold and platinum | Customs | 5 |
| R09 | The workshop exists in the reference list | Production | 24 |
| R10 | No step is approved before the previous one | Production | 25 |

## How it works

Six Power Query queries, each with one job.

```mermaid
flowchart LR
    Products --> Audit
    Workshops --> Audit
    Audit --> Ready[Ready for the ERP]
    Audit --> Corrections
    Rules --> Corrections
```

`Audit.pq` reads every column as text, then applies the ten rules to each record. A typing error is refused, never converted in silence. For example, an English version of Excel reads the carats `2,1` as 21.

```powerquery
if p[Main stone] <> "None" and IsEmpty(p[Carats]) then "R05" else null,
if not IsEmpty(p[Carats]) and not IsCarats(p[Carats]) then "R06" else null,
```

`check.py` applies the same rules in Python. It is there to compare the totals, and it writes the workbook sent to the teams.

## Files

- [`power-query/`](power-query/), the six queries
- [`audit.xlsx`](audit.xlsx), the summary, the corrections by team and the records ready to load
- [`rules.csv`](rules.csv), the rules, and why each of them matters
- [`data/`](data/), the product file and the list of workshops
- [`check.py`](check.py), the same rules in Python

## Run it

In Excel or Power BI Desktop, create one blank query per file of `power-query/`, with the same name, and paste the code in the advanced editor. Start with `Products`, `Workshops` and `Rules`.

In Python, from the root of the repository. This project does not need `download.py`.

```
python 10-erp-migration-audit/check.py
```

## Data and limits

The 150 records are invented, as no company publishes its product file. The errors were placed on purpose, so the share of blocked records says nothing about a real company. What can be reused is the method, the ten rules and the list sent to each team.

The first version was written in Python in September 2026. This one, with ten rules and Power Query, dates from January 2027.

[All projects](../README.md)
