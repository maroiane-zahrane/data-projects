# Who to call first in a sales campaign

![Who to call first in a sales campaign](assets/cover.png)

Ranks the customers of a bank by their chance of buying a savings product, so that the sales team starts with the right ones.

Calling the first 10% of the list brings in a third of the sales, about three times more per call than calling at random. Half of the list brings in 72%.

![Results](assets/results.png)

## How it works

`campaign.sql` splits the calls in two halves. The first one is used to learn: for each profile (result of the last campaign, type of phone, age, job), what share of customers said yes. Small profiles are pulled towards the average, so that one lucky call does not put them first.

The second half is ranked with these scores, then compared with what really happened.

## Files

- [`campaign.sql`](campaign.sql), the scores and the ranking
- [`campaign.py`](campaign.py), measures the ranking
- [`profiles.csv`](profiles.csv), the score of each profile

## Run it

From the root of the repository, after `python download.py`:

```
python 08-campaign-call-targeting/campaign.py
```

## Data

- [Bank Marketing](https://archive.ics.uci.edu/dataset/222/bank+marketing), UCI Machine Learning Repository, CC BY 4.0. 41,188 calls made by a Portuguese bank between 2008 and 2010.

## Limits

The length of the call is in the data but is not used, since nobody knows it before calling. The results come from past calls. A new campaign would have to be measured again.

[All projects](../README.md)
