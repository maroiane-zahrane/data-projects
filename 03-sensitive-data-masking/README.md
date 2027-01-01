![Using AI without exposing customers](assets/cover.png)

**Hides names, bank details and emails in a document before it is sent to an AI such as ChatGPT.**

## 0 leaks of customer bank details, across 167 documents prepared for an AI

**The problem.** Teams paste contracts and invoices into ChatGPT to save time. Client names, bank details and emails go with them.

**What I built.** My filter swaps each sensitive detail for a code before sending, then puts the real values back into the answer.

**The result.** No bank account and no email got through. Phone numbers are harder, with 39 caught out of 52, so a human still checks.

| **81/81** | **466/468** | **100%** |
|:---:|:---:|:---:|
| bank accounts hidden | names hidden | of amounts left intact, so the AI can still work |

## Results

![Results](assets/results.png)

> **Worth knowing.** A mistyped account number is still sensitive. So the tool masks it even when its checksum is wrong.

## How it works

```mermaid
flowchart LR
    S1["<b>Detect</b><br/>IBAN, VAT, email, phone, name"]
    S2["<b>Mask</b><br/>One stable code per value"]
    S3["<b>Ask the AI</b><br/>On a document without identities"]
    S4["<b>Restore</b><br/>Real values, on your side only"]
    S1 --> S2 --> S3 --> S4
```

## Inside the code

`masking.py`

```python
def mask(text, known=()):
    vault, n = {}, {}
    def put(kind, value):
        for t, v in vault.items():
            if v == value: return t                       # same value, same token, so the AI can still follow who is who
        n[kind] = n.get(kind, 0) + 1; t = f"[{kind}_{n[kind]}]"; vault[t] = value; return t
    for name in sorted(known, key=len, reverse=True):     # supplier and customer names already in the ERP
        text = re.sub(rf"(?<!\w){re.escape(name)}(?!\w)", lambda m: put("NAME", m[0]), text)
    for kind, rx, check in RULES:
        text = rx.sub(lambda m: put(kind, m[0]) if not check or check(m[0]) else m[0], text)
    return text, vault
```

## Run it

```
python 03-sensitive-data-masking/masking.py
```

## Source and limits

Measured on 167 public invoices from suppliers kept out of the tuning. 150 of them come out with nothing sensitive left, 17 still show at least one value, mostly phone numbers. Postal addresses are not covered. A human check is still needed.

[Back to all projects](../README.md)
