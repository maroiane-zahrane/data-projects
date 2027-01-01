"""Mask personal and banking data in a document before it is sent to an AI assistant.
The detector only sees plain text. The XML tags of the invoice are the answer key, used for scoring only."""
import sys, glob, json, re, hashlib, pathlib, os
import lxml.etree as E, pypdf
H = pathlib.Path(__file__).parent; os.chdir(H.parent); sys.path.insert(0, ".")

# ---------- detector
def iban_ok(s):
    s = re.sub(r"\s", "", s).upper()
    return int("".join(str(int(c, 36)) for c in s[4:] + s[:4])) % 97 == 1
def iban_like(s):
    """Fail safe: a mistyped account number is still sensitive, so it is masked even when the checksum is wrong."""
    s = re.sub(r"\s", "", s); return 15 <= len(s) <= 34 and sum(c.isdigit() for c in s) >= 10
LEGAL = r"(?:GmbH(?: & Co\.? KG)?|AG|KG|e\.?K\.?|SAS|SARL|SA|S\.r\.l\.?|SpA|S\.p\.A\.?|Ltd\.?|Limited|BV|B\.V\.|NV|AS|ASA|AB|Oy|Inc\.?|mbH|OHG|UG|PLC)"
RULES = [  # order matters, the most specific first
    ("EMAIL", re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"), None),
    ("IBAN", re.compile(r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]){11,30}\b"), iban_like),
    ("VAT", re.compile(r"\b(?:ATU\d{8}|(?:BE|DE|DK|FI|FR|HU|IT|LU|NL|NO|PL|SE|ES|GB|CZ|PT|SK|SI|RO|BG|HR|EE|LT|LV|IE|EL|MT|CY) ?(?=[A-Z0-9]*\d{6})[A-Z0-9]{8,12}(?:MVA)?)\b"), None),
    ("TAXID", re.compile(r"(?<![\w/])\d{2,3}/\d{3}/\d{4,5}(?![\w/])"), None),
    ("PHONE", re.compile(r"(?<![\w.,/-])(?:\+|00)\d{1,3}[ ()/.-]*\d(?:[ ()/.-]{0,2}\d){5,12}(?![\w])|(?<![\w.,/-])\(?0\d{1,5}\)?[ /-]{1,3}\d(?:[ /-]?\d){4,10}(?![\w.,])|(?<![\w.,/-])0[1-9]\d{8,9}(?![\w.,])"), None),
    ("NAME", re.compile(rf"(?m)(?<=: )[^:\n]*?\b{LEGAL}(?=\W|$)"), None),
    ("NAME", re.compile(r"(?m)(?<=: )(?:Herrn?|Frau|Mr\.?|Mrs\.?|M\.|Mme) ?[A-ZÄÖÜ][^\n]+"), None),
]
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
def unmask(text, vault):
    for t, v in vault.items(): text = text.replace(t, v)
    return text

# ---------- test set: real and sample invoices, flattened to plain text
P = E.XMLParser(resolve_entities=False, no_network=True)
TRUTH = {"IBANID": "IBAN", "ElectronicMail": "EMAIL", "Telephone": "PHONE", "PersonName": "NAME", "RegistrationName": "NAME", "IBAN": "IBAN", "Denominazione": "NAME"}
def label(n):
    t, par = E.QName(n).localname, E.QName(n.getparent()).localname if n.getparent() is not None else ""
    gp = E.QName(n.getparent().getparent()).localname if n.getparent() is not None and n.getparent().getparent() is not None else ""
    if t in TRUTH: return TRUTH[t]
    if t == "Name" and (par.endswith("TradeParty") or par == "PartyName" or (par == "Contact")): return "NAME"
    if t == "ID" and par == "SpecifiedTaxRegistration" and n.get("schemeID") == "VA": return "VAT"
    if t == "CompanyID" and par == "PartyTaxScheme": return "VAT"
    if t == "CompleteNumber": return "PHONE" if "Telephone" in par else None
    if t == "URIID" and "Email" in par: return "EMAIL"
    if t == "ID" and par == "PayeeFinancialAccount" and re.match(r"[A-Z]{2}\d\d", n.text or ""): return "IBAN"
def load():
    seen = set()
    for f in sorted(set(glob.glob("data/corpus/**/*", recursive=True) + glob.glob("data/eInvoicing-EN16931/*/examples/*"))):
        low = f.lower()
        try:
            if low.endswith(".pdf"): b = next((x[0] for k, x in pypdf.PdfReader(f).attachments.items() if k.lower().endswith(".xml")), None)
            elif low.endswith((".xml", ".xml.sample")): b = open(f, "rb").read()
            else: continue
            root = E.fromstring(b, P)
        except Exception: continue
        h = hashlib.sha256(b).hexdigest()
        if h in seen: continue
        seen.add(h); lines, truth = [], []
        for n in root.iter():
            if not isinstance(n.tag, str) or len(n) or not (n.text or "").strip(): continue
            v = re.sub(r"\s+", " ", n.text.strip())
            if len(v) > 2000: continue                    # embedded attachments
            lines.append(f"{'Field'}: {v}"); k = label(n)
            if k in ("IBAN", "VAT") and sum(c.isdigit() for c in v) < 6: k = None      # placeholders such as "Seller VAT number"
            if k and len(v) > 2: truth.append((k, v))
        names = [v for k, v in truth if k == "NAME"]
        if truth: yield dict(file=f, text="\n".join(lines), truth=sorted(set(truth)), key=names[0] if names else f)
docs = list(load())
side = lambda d: int(hashlib.md5(d["key"].encode()).hexdigest(), 16) % 2   # a supplier is never on both sides
dev, test = [d for d in docs if side(d)], [d for d in docs if not side(d)]
def score(ds, known):
    hit, tot, clean, extra, toks, nums, ok_nums, back = {}, {}, 0, 0, 0, 0, 0, 0; missed = []
    for d in ds:
        out, vault = mask(d["text"], known(d)); left = 0
        vals = [v for _, v in d["truth"]]
        for k, v in d["truth"]:
            tot[k] = tot.get(k, 0) + 1
            gone = not re.search(rf"(?<!\w){re.escape(v)}(?!\w)", out); hit[k] = hit.get(k, 0) + gone; left += not gone
            if not gone: missed.append((k, v))
        clean += left == 0; back += unmask(out, vault) == d["text"]
        toks += len(vault); extra += sum(not any(v in t or t in v for t in vals) for v in vault.values())
        a = re.findall(r"(?m)^Field: (-?\d+\.\d{2})$", d["text"]); nums += len(a); ok_nums += len(re.findall(r"(?m)^Field: (-?\d+\.\d{2})$", out))
    ident = [k for k in tot if k != "NAME"]
    return dict(docs=len(ds), identifiers=[sum(hit[k] for k in ident), sum(tot[k] for k in ident)], values=sum(tot.values()), recall={k: [hit[k], tot[k]] for k in tot}, recall_all=round(100 * sum(hit.values()) / sum(tot.values()), 1), clean_docs=clean,
                masked=toks, useful_mask_pct=round(100 * (1 - extra / toks), 1), amounts=nums, amounts_kept=ok_nums, reversible=back), missed
rules_only = lambda d: ()
erp = lambda d: {v for k, v in d["truth"] if k == "NAME" and len(v) > 3}    # names of this invoice's parties, as the ERP knows them
if __name__ == "__main__":
    r = dict(total_docs=len(docs)); 
    for name, ds in (("dev", dev), ("test", test)):
        for mode, kn in (("rules", rules_only), ("rules_erp", erp)):
            r[f"{name}_{mode}"], miss = score(ds, kn)
            if "-v" in sys.argv and name == "dev": print(name, mode, miss[:40])
    print(json.dumps(r, indent=1))
    d = next(x for x in test if {"IBAN", "EMAIL", "PHONE", "VAT"} <= {k for k, _ in x["truth"]}); out, v = mask(d["text"], erp(d))
    r["demo"] = dict(vault=v); json.dump(r, open(H / "results.json", "w"), indent=1, ensure_ascii=False)
