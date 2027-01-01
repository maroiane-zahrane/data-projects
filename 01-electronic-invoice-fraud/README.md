![Detection of fake invoices](assets/cover.png)

**Checks every supplier invoice before payment and blocks those where the bank details or the amount have been changed.**

## 98% of fake invoices blocked before payment, in a test with 108 fraud attempts

**The problem.** A scammer intercepts an invoice, swaps the bank details for his own and sends it on. It looks normal, so it gets paid.

**What I built.** Every invoice is checked against the order, the supplier file and past payments. If anything is off, the payment is blocked.

**The result.** I rigged 108 invoices to test it. It caught 106. The official compliance check caught none, because it only looks at the format.

| **106/108** | **0/40** | **4** |
|:---:|:---:|:---:|
| rigged invoices caught | honest invoices blocked by mistake | European invoice formats read by one tool |

## Results

![Results](assets/results.png)

> **Worth knowing.** An invoice carrying a fraudster's bank account can be 100% compliant.

## How it works

```mermaid
flowchart LR
    S1["<b>Read</b><br/>XML files and PDFs with hidden XML"]
    S2["<b>Merge</b><br/>4 European standards, 1 ledger"]
    S3["<b>Validate</b><br/>The European Commission rules"]
    S4["<b>Control</b><br/>Order, supplier, past payments"]
    S1 --> S2 --> S3 --> S4
```

## Inside the code

`controls.sql`

```sql
select i.invoice_id, i.kind, i.fault, i.seller, i.number, i.gross, i.official_ok,
       p.number is not null                                            as c1_already_booked,
       s.known_iban is not null and i.iban is distinct from s.known_iban as c2_bank_account_changed,
       abs(i.net - o.ordered_net) > 0.01 * abs(o.ordered_net)          as c3_differs_from_order,
       abs(i.net + i.vat - i.gross) > 0.02                             as c4_total_wrong,
       c1_already_booked or c2_bank_account_changed
         or coalesce(c3_differs_from_order, false) or coalesce(c4_total_wrong, false) as blocked
```

## Power BI

Open `power-bi/Invoice-Control.pbip` in Power BI Desktop and click **Refresh**. The data is embedded.

## Run it

```
python 01-electronic-invoice-fraud/invoices.py
```

## Source and limits

Public library of real, sample and test invoices. Traps are simulated on 40 compliant invoices, and the controls assume clean orders and supplier files. The 2 missed cases come from one supplier with two known accounts.

[Back to all projects](../README.md)
