# Fake invoice detection

![Fake invoice detection](assets/cover.png)

Checks a supplier invoice before payment. It is blocked when the bank details or the amount do not match what the company already knows.

I set 108 traps in compliant invoices to test it: the same invoice sent twice, a bank account replaced, a quantity doubled. The controls stopped 106 of them and did not block any of the 40 genuine invoices. The official validator of the European Commission stopped none, because it only checks the format of the file.

![Results](assets/results.png)

## How it works

`invoices.py` reads four European formats (Factur-X, ZUGFeRD, Peppol, FatturaPA), including the XML attached inside PDF invoices, and puts them in one table. It then runs the official validator and sets the traps.

`controls.sql` compares each invoice with three things: the order, the bank account on file for the supplier, and the invoices already booked. One difference is enough to block the payment.

The Power BI report shows the result for each type of trap. Open `power-bi/Invoice-Control.pbip` in Power BI Desktop and click **Refresh**.

## Files

- [`invoices.py`](invoices.py), reads the invoices, sets the traps, saves the results
- [`controls.sql`](controls.sql), the controls
- [`ledger.csv`](ledger.csv), the invoices read, one row each
- [`verdict.csv`](verdict.csv), the decision for each invoice tested
- [`power-bi/`](power-bi/), the report

## Run it

From the root of the repository, after `python download.py`:

```
python 01-electronic-invoice-fraud/invoices.py
```

Allow about ten minutes, the official validator is slow.

## Data

- [ZUGFeRD corpus](https://github.com/ZUGFeRD/corpus), a public library of real, sample and test invoices, Apache 2.0
- [EN 16931 validation rules](https://github.com/ConnectingEurope/eInvoicing-EN16931), European Commission, EUPL 1.2

## Limits

The traps are simulated. The controls assume that the orders and the supplier file are correct. The two cases missed come from one supplier that has two bank accounts on file.

[All projects](../README.md)
