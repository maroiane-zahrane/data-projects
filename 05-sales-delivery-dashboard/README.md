# Sales and delivery dashboard

![Sales and delivery dashboard](assets/cover.png)

A Power BI report on the sales, the late parcels and the reviews of an online marketplace.

62% of the customers whose parcel is late leave a bad review, against 9% when it arrives on time. Once a parcel is three days late, half of the customers leave one. Rio de Janeiro has almost three times as many late parcels as São Paulo, so it is the first place to look at.

More than one bad review in four could be avoided with on-time deliveries. Of the 12,310 bad reviews, 3,986 come from late orders. With the 9% seen on orders delivered on time, there would be about 594 of them. That is 3,392 fewer, or 28% of the total.

![Results](assets/results.png)

## How it works

`delivery.sql` joins the orders, the deliveries and the reviews into one table, one row per order. The report reads that table. It has a calendar, a list of regions, and ten DAX measures, such as:

```dax
Negative share when late =
CALCULATE ( [Negative share], Orders[Days late] > 0 )
```

Open `power-bi/Sales-Delivery.pbip` in Power BI Desktop and click **Refresh**. The data comes from `orders.csv`.

## Files

- [`power-bi/`](power-bi/), the report
- [`delivery.sql`](delivery.sql), prepares the data
- [`delivery.py`](delivery.py), runs the SQL and saves the figures used to check the report
- [`orders.csv`](orders.csv), 96,470 orders

## Run it

From the root of the repository, after `python download.py`:

```
python 05-sales-delivery-dashboard/delivery.py
```

## Data

- [Olist data](https://github.com/olist/work-at-olist-data), a Brazilian online marketplace, orders from 2016 to 2018. Also on [Kaggle](https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce).

## Limits

A bad review is 1 or 2 stars out of 5. Late means after the date promised to the customer. The link between late parcels and bad reviews is strong, but other causes are not studied here. The 28% is an estimate, it assumes that late orders would be rated like the others if they arrived on time.

[All projects](../README.md)
