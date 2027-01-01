# Customers to win back before they leave

![Customers to win back before they leave](assets/cover.png)

Sorts the customers of a wholesaler into five groups, from their last purchase, how often they buy and how much they spend.

163 good customers have not ordered for more than four months. They spent £247,000 over the year, so they are the first ones to call.

![Results](assets/results.png)

## How it works

The groups are built on the first year of sales, then compared with what each customer really bought the following year.

| Group | Customers who came back | Average sales the next year |
|---|---:|---:|
| Champions | 95% | £5,287 |
| Regulars | 79% | £1,290 |
| Recent buyers | 53% | £447 |
| Slipping away | 52% | £465 |
| Dormant | 33% | £214 |

The champions are 19% of the customers and make 66% of the sales. The rules are in `customers.sql` and can be read in a few lines. A champion, for example, has ordered at least six times, the last one less than 60 days ago.

## Files

- [`customers.sql`](customers.sql), the five groups
- [`customers.py`](customers.py), the comparison with the following year
- [`customer_segments.csv`](customer_segments.csv), the group of each customer

## Run it

From the root of the repository, after `python download.py`:

```
python 06-rfm-customer-value/customers.py
```

## Data

- [Online Retail II](https://archive.ics.uci.edu/dataset/502/online+retail+ii), UCI Machine Learning Repository, CC BY 4.0

## Limits

Most customers are wholesalers. The shares only concern customers known in the first year. No campaign was run, so what a phone call would bring back is not known.

[All projects](../README.md)
