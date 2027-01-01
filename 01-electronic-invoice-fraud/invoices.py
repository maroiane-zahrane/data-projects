"""One ledger from four European e-invoice standards, then two lines of defence:
   1. the official EN 16931 validator (is the file legal?)
   2. ERP controls in SQL (should we pay it?)"""
import sys, glob, json, hashlib, copy, random, time, pathlib
import duckdb, pandas as pd, pypdf
import lxml.etree as E
from saxonche import PySaxonProcessor
sys.path.insert(0, str(pathlib.Path(__file__).parent.parent))
DATA = pathlib.Path(__file__).parent.parent / "data"
HERE = pathlib.Path(__file__).parent
PARSER = E.XMLParser(resolve_entities=False, no_network=True)
random.seed(7)

# ---------- 1. extract the XML hidden inside PDF invoices, or read it directly
def read(path):
    low = path.lower()
    if low.endswith(".pdf"):
        for name, blobs in pypdf.PdfReader(path).attachments.items():
            if name.lower().endswith(".xml"):
                return blobs[0], "PDF with embedded XML"
        return None, None
    if low.endswith((".xml", ".xml.sample")):
        return open(path, "rb").read(), "XML"
    return None, None

def one(node, *paths):
    for p in paths:
        for step in [".//" + "/".join(f"*[local-name()='{s}']" for s in p.split("/"))]:
            r = node.xpath(step)
            if r and (r[0].text or "").strip():
                return r[0].text.strip()
    return None

def num(v):
    try: return float(v)
    except (TypeError, ValueError): return None

CII = dict(number=("ExchangedDocument/ID", "HeaderExchangedDocument/ID"),
  date=("ExchangedDocument/IssueDateTime/DateTimeString", "HeaderExchangedDocument/IssueDateTime/DateTimeString"),
  seller=("SellerTradeParty/Name",), buyer=("BuyerTradeParty/Name",),
  seller_vat=("SellerTradeParty/SpecifiedTaxRegistration/ID",),
  iban=("PayeePartyCreditorFinancialAccount/IBANID",),
  currency=("ApplicableHeaderTradeSettlement/InvoiceCurrencyCode", "ApplicableSupplyChainTradeSettlement/InvoiceCurrencyCode"),
  net=("TaxBasisTotalAmount",), vat=("TaxTotalAmount",), gross=("GrandTotalAmount",), lines_total=("LineTotalAmount",))
UBL = dict(number=("dummy",), date=("IssueDate",),
  seller=("AccountingSupplierParty/Party/PartyLegalEntity/RegistrationName", "AccountingSupplierParty/Party/PartyName/Name"),
  buyer=("AccountingCustomerParty/Party/PartyLegalEntity/RegistrationName", "AccountingCustomerParty/Party/PartyName/Name"),
  seller_vat=("AccountingSupplierParty/Party/PartyTaxScheme/CompanyID",), iban=("PayeeFinancialAccount/ID",),
  currency=("DocumentCurrencyCode",), net=("LegalMonetaryTotal/TaxExclusiveAmount",), vat=("TaxTotal/TaxAmount",),
  gross=("LegalMonetaryTotal/TaxInclusiveAmount",), lines_total=("LegalMonetaryTotal/LineExtensionAmount",))
PA = dict(number=("DatiGeneraliDocumento/Numero",), date=("DatiGeneraliDocumento/Data",),
  seller=("CedentePrestatore/DatiAnagrafici/Anagrafica/Denominazione",), buyer=("CessionarioCommittente/DatiAnagrafici/Anagrafica/Denominazione",),
  seller_vat=("CedentePrestatore/DatiAnagrafici/IdFiscaleIVA/IdCodice",), iban=("DettaglioPagamento/IBAN",),
  currency=("DatiGeneraliDocumento/Divisa",), net=("DatiRiepilogo/ImponibileImporto",), vat=("DatiRiepilogo/Imposta",),
  gross=("DatiGeneraliDocumento/ImportoTotaleDocumento",), lines_total=("dummy",))

def standard(root):
    t = E.QName(root).localname
    return {"CrossIndustryInvoice": "CII / Factur-X", "CrossIndustryDocument": "ZUGFeRD 1", "Invoice": "UBL / Peppol",
            "CreditNote": "UBL / Peppol", "FatturaElettronica": "FatturaPA (Italy)"}.get(t)

def flat(root):
    std = standard(root)
    m = UBL if std.startswith("UBL") else PA if std.startswith("Fattura") else CII
    r = {k: one(root, *p) for k, p in m.items()}
    if std.startswith("UBL"):
        r["number"] = next((c.text for c in root if isinstance(c.tag, str) and E.QName(c).localname == "ID"), None)
        line = ".//*[local-name()='InvoiceLine' or local-name()='CreditNoteLine']"
    elif std.startswith("Fattura"): line = ".//*[local-name()='DettaglioLinee']"
    else: line = ".//*[local-name()='IncludedSupplyChainTradeLineItem']"
    r["n_lines"] = len(root.xpath(line))
    for k in ("net", "vat", "gross", "lines_total"): r[k] = num(r[k])
    r["standard"] = std
    return r

files = sorted(set(glob.glob(f"{DATA}/corpus/**/*", recursive=True)
      + glob.glob(f"{DATA}/eInvoicing-EN16931/*/examples/*")))
seen, docs, unreadable, dup_files = set(), [], 0, 0
t0 = time.time()
for f in files:
    try:
        blob, carrier = read(f)
        if blob is None: continue
        h = hashlib.sha256(blob).hexdigest()
        if h in seen: dup_files += 1; continue
        root = E.fromstring(blob, PARSER)
        if not standard(root) or not E.QName(root).namespace or "CBFBUY" in E.QName(root).namespace: continue
        seen.add(h)
        docs.append(dict(file=str(pathlib.Path(f).relative_to(DATA)), carrier=carrier, root=root, **flat(root)))
    except Exception:
        unreadable += 1
read_s = time.time() - t0
ledger = pd.DataFrame([{k: v for k, v in d.items() if k != "root"} for d in docs])

# ---------- 2. the official validator published for the European Commission
proc = PySaxonProcessor(license=False); xs = proc.new_xslt30_processor()
OFF = {k: xs.compile_stylesheet(stylesheet_file=f"{DATA}/eInvoicing-EN16931/{p}") for k, p in
       {"CII": "cii/xslt/EN16931-CII-validation.xslt", "UBL": "ubl/xslt/EN16931-UBL-validation.xslt"}.items()}
def official(root):
    out = OFF["CII" if standard(root).startswith("CII") else "UBL"].transform_to_string(xdm_node=proc.parse_xml(xml_text=E.tostring(root, encoding="unicode")))
    rep = E.fromstring(out.encode(), PARSER)
    return sorted({a.get("id") for a in rep.xpath(".//*[local-name()='failed-assert'][@flag='fatal' or @role='fatal']")})
ok_std = ledger.standard.isin(["CII / Factur-X", "UBL / Peppol"])
ledger["official_errors"] = None
for i in ledger[ok_std].index:
    try: ledger.at[i, "official_errors"] = official(docs[i]["root"])
    except Exception: ledger.at[i, "official_errors"] = ["NOT PROCESSED"]
ledger["official_ok"] = ledger.official_errors.map(lambda e: None if e is None else len(e) == 0)

# ---------- 3. stress test: put seven faults into legal invoices
def setx(root, path, fn):
    r = root.xpath(".//" + "/".join(f"*[local-name()='{s}']" for s in path.split("/")))
    if not r: return False
    r[0].text = fn(r[0].text); return True
def iban_of(country="FR"):
    b = "".join(random.choice("0123456789") for _ in range(23)); s = b + "".join(str(int(c, 36)) for c in country) + "00"
    return f"{country}{98 - int(s) % 97:02d}{b}"
def drop(root, path):
    r = root.xpath(".//" + "/".join(f"*[local-name()='{s}']" for s in path.split("/")))
    for n in r: n.getparent().remove(n)
    return bool(r)
P = {"CII": dict(gross="GrandTotalAmount", iban="PayeePartyCreditorFinancialAccount/IBANID", num="ExchangedDocument/ID",
                 cur="ApplicableHeaderTradeSettlement/InvoiceCurrencyCode", seller="SellerTradeParty/Name", vat="ApplicableTradeTax/CalculatedAmount"),
     "UBL": dict(gross="LegalMonetaryTotal/TaxInclusiveAmount", iban="PayeeFinancialAccount/ID", num=None, cur="DocumentCurrencyCode",
                 seller="AccountingSupplierParty/Party/PartyLegalEntity/RegistrationName", vat="TaxTotal/TaxSubtotal/TaxAmount")}
def scale(root, k=2):
    """Bill k times the ordered quantity, keeping every total consistent."""
    std = standard(root)
    for n in root.iter():
        if not isinstance(n.tag, str): continue
        t = E.QName(n).localname
        q = t in ("BilledQuantity", "InvoicedQuantity", "CreditedQuantity")
        unit = t in ("ChargeAmount", "PriceAmount") or (n.getparent() is not None and E.QName(n.getparent()).localname in ("AppliedTradeAllowanceCharge", "Price") )
        pay = t in ("TotalPrepaidAmount", "PrepaidAmount", "RoundingAmount", "PayableRoundingAmount")
        if q or (t.endswith("Amount") and not unit):
            v = num(n.text)
            if v is not None: n.text = f"{v * k:.4f}".rstrip("0").rstrip(".") if q else f"{v * k:.2f}"
    return True
FAULTS = {
  "Total does not add up":   ("file", lambda r, p: setx(r, p["gross"], lambda v: f"{float(v) + 10:.2f}")),
  "VAT amount altered":      ("file", lambda r, p: setx(r, p["vat"], lambda v: f"{float(v) + 5:.2f}")),
  "Unknown currency code":   ("file", lambda r, p: setx(r, p["cur"], lambda v: "EURO")),
  "Supplier name missing":   ("file", lambda r, p: drop(r, p["seller"])),
  "Same invoice sent twice": ("money", lambda r, p: True),
  "Bank account replaced":   ("money", lambda r, p: setx(r, p["iban"], lambda v: iban_of())),
  "Double the quantity ordered": ("money", lambda r, p: scale(r)),
}
legal = [i for i in ledger.index if ledger.official_ok[i] and ledger.iban[i] and ledger.n_lines[i] and (ledger.gross[i] or 0) > 0]
base, keys = [], set()
for i in legal:                                   # one clean invoice per supplier + number
    k = (ledger.seller[i], ledger.number[i])
    if k not in keys: keys.add(k); base.append(i)
approved = ledger.loc[base].copy(); approved["invoice_id"] = base
incoming, rejected_by_law = [], []
for i in base:
    for name, (kind, f) in FAULTS.items():
        r = copy.deepcopy(docs[i]["root"]); p = P["CII" if standard(r).startswith("CII") else "UBL"]
        if not f(r, p): continue
        row = flat(r)                             # only the duplicate keeps an already booked number
        if name != "Same invoice sent twice": row["number"] = f"{ledger.number[i]}-M2"
        incoming.append(dict(invoice_id=i, fault=name, kind=kind, official_ok=len(official(r)) == 0, **row))
    incoming.append(dict(invoice_id=i, fault="(clean, next month)", kind="clean", official_ok=True, **{**flat(docs[i]["root"]), "number": f"{ledger.number[i]}-M2"}))
incoming = pd.DataFrame(incoming)
con = duckdb.connect()
for n, d in dict(approved=approved.drop(columns=["official_errors"]), incoming=incoming).items(): con.register(n, d)
con.execute((HERE / "controls.sql").read_text())
res = con.sql("select * from score order by kind, fault").df()
ctl = con.sql("select count(*) n, sum(blocked::int) b from verdict where kind='clean'").df()
print(res.to_string()); print(ctl)

# ---------- 4. results
off = ledger[ledger.official_ok.notna()]
top = off.explode("official_errors").official_errors.dropna().value_counts()
con.execute("copy (select * from verdict) to '{HERE}/verdict.csv' (header)".replace('{HERE}', str(HERE)))
ledger.drop(columns=["official_errors"]).to_csv(HERE / "ledger.csv", index=False)
m = res.groupby("kind")[["n", "stopped_by_validator", "stopped_by_erp", "stopped_by_either"]].sum()
out = dict(files=len(ledger), from_pdf=int((ledger.carrier != "XML").sum()), duplicates_skipped=dup_files, unreadable=unreadable,
  by_standard=ledger.standard.value_counts().to_dict(), read_seconds=round(read_s, 1),
  checked_officially=len(off), refused=int((off.official_ok == False).sum()), refused_pct=round(100 * (off.official_ok == False).mean(), 1),
  top_rules=top.head(6).to_dict(), base_invoices=len(base), test_invoices=len(incoming),
  money=m.loc["money"].to_dict(), file=m.loc["file"].to_dict(), false_alarms=int(ctl.b[0]), clean=int(ctl.n[0]),
  faults=res.to_dict("records"))
json.dump(out, open(HERE / "results.json", "w"), indent=1, default=float); print(json.dumps(out, indent=1, default=float))
