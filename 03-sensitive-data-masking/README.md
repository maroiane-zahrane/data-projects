# Using AI without exposing customers

![Using AI without exposing customers](assets/cover.png)

Hides the names, bank details, emails and phone numbers of a document before it is sent to an AI such as ChatGPT, then puts them back in the answer.

Measured on 167 public invoices:

| | Hidden | Total |
|---|---:|---:|
| Bank accounts | 81 | 81 |
| Emails | 52 | 52 |
| VAT numbers | 224 | 230 |
| Phone numbers | 39 | 52 |
| Names, with the customer file | 466 | 468 |
| Names, without it | 192 | 468 |

![Results](assets/results.png)

## How it works

`masking.py` looks for each kind of data with a regular expression and replaces it with a code such as `[IBAN_1]`. The same value always gets the same code, so the text still makes sense. Names are hard to recognise, so the filter also takes the list of customers and suppliers of the company.

```python
text, codes = mask("Please pay FR76 3000 6000 0112 3456 7890 189", known_names=["Martin SARL"])
answer = unmask(answer_of_the_ai, codes)
```

`measure.py` compares what was hidden with the XML tags of the invoices, which say what each value really is. The suppliers used to write the rules are not the ones used to measure them.

## Files

- [`masking.py`](masking.py), the filter
- [`measure.py`](measure.py), the test on public invoices
- [`results.json`](results.json), its result

## Run it

From the root of the repository, after `python download.py`:

```
python 03-sensitive-data-masking/measure.py
```

## Data

- [ZUGFeRD corpus](https://github.com/ZUGFeRD/corpus), Apache 2.0
- [EN 16931 examples](https://github.com/ConnectingEurope/eInvoicing-EN16931), European Commission, EUPL 1.2

## Limits

The score on names assumes that every customer and supplier is already in the company's file. 17 documents out of 167 still show at least one value, mostly a phone number. Postal addresses are not covered. Someone still has to read the text before it is sent.

[All projects](../README.md)
