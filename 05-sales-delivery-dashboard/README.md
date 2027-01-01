![Sales and delivery dashboard](assets/cover.png)

**A Power BI report that follows sales, late parcels and customer reviews in one place, and shows where to act first.**

## 62% of customers whose parcel is late leave a bad review, against 9% when it arrives on time

**The problem.** An online store sees its bad reviews go up and does not know why. Sales are in one file, deliveries in another, reviews in a third.

**What I built.** I joined the three files, 96,470 orders in all, then built a dashboard that goes from the big picture down to a single region.

**The result.** The cause is clear. Once a parcel is three days late, half of customers leave a bad review. One region has late deliveries almost three times as often as the one next door, so that is where to start.

| **3 days** | **7%** | **96,470** |
|:---:|:---:|:---:|
| of delay are enough to disappoint one customer in two | of orders arrive late and cause a third of bad reviews | real orders analysed |

## Results

![Results](assets/results.png)

## How it works

```mermaid
flowchart LR
    S1["<b>Join</b><br/>Orders, deliveries, reviews"]
    S2["<b>Model</b><br/>Calendar, regions, orders, 9 DAX measures"]
    S3["<b>Show</b><br/>One page, from the big picture to each region"]
    S4["<b>Act</b><br/>Start with the region that is late most often"]
    S1 --> S2 --> S3 --> S4
```

## Inside the code

`power-bi`

```dax
Negative share =
DIVIDE ( [Negative reviews], [Rated orders] )

Negative share when late =
CALCULATE ( [Negative share], Orders[Days late] > 0 )
```

## Power BI

Open `power-bi/Sales-Delivery.pbip` in Power BI Desktop and click **Refresh**. The data is read from `orders.csv` in this folder.

## Run it

```
python 05-sales-delivery-dashboard/delivery.py
```

## Source and limits

Olist, a Brazilian online marketplace, 96,470 orders delivered between 2016 and 2018. A bad review is 1 or 2 stars out of 5. Late means after the date promised to the customer.

[Back to all projects](../README.md)
