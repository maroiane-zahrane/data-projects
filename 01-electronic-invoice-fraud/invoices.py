"""Read European electronic invoices into one table, set traps in some of them, and test two controls.

1. The official validator checks that the file follows the European standard.
2. controls.sql compares the invoice with the order, the supplier and the past payments.

Allow about ten minutes, the official validator is slow.
"""

import copy
import hashlib
import json
import random
from pathlib import Path

import duckdb
import lxml.etree as ET
import pandas as pd
import pypdf
from saxonche import PySaxonProcessor

HERE = Path(__file__).parent
DATA = HERE.parent / "data"
RULES = DATA / "eInvoicing-EN16931"
PARSER = ET.XMLParser(resolve_entities=False, no_network=True)
random.seed(7)  # same fake bank accounts at every run

# Where each field is stored, standard by standard. The first path that exists is used.
CII = dict(
    number=("ExchangedDocument/ID", "HeaderExchangedDocument/ID"),
    date=(
        "ExchangedDocument/IssueDateTime/DateTimeString",
        "HeaderExchangedDocument/IssueDateTime/DateTimeString",
    ),
    seller=("SellerTradeParty/Name",),
    buyer=("BuyerTradeParty/Name",),
    seller_vat=("SellerTradeParty/SpecifiedTaxRegistration/ID",),
    iban=("PayeePartyCreditorFinancialAccount/IBANID",),
    currency=(
        "ApplicableHeaderTradeSettlement/InvoiceCurrencyCode",
        "ApplicableSupplyChainTradeSettlement/InvoiceCurrencyCode",
    ),
    net=("TaxBasisTotalAmount",),
    vat=("TaxTotalAmount",),
    gross=("GrandTotalAmount",),
    lines_total=("LineTotalAmount",),
)
UBL = dict(
    number=(),
    date=("IssueDate",),
    seller=(
        "AccountingSupplierParty/Party/PartyLegalEntity/RegistrationName",
        "AccountingSupplierParty/Party/PartyName/Name",
    ),
    buyer=(
        "AccountingCustomerParty/Party/PartyLegalEntity/RegistrationName",
        "AccountingCustomerParty/Party/PartyName/Name",
    ),
    seller_vat=("AccountingSupplierParty/Party/PartyTaxScheme/CompanyID",),
    iban=("PayeeFinancialAccount/ID",),
    currency=("DocumentCurrencyCode",),
    net=("LegalMonetaryTotal/TaxExclusiveAmount",),
    vat=("TaxTotal/TaxAmount",),
    gross=("LegalMonetaryTotal/TaxInclusiveAmount",),
    lines_total=("LegalMonetaryTotal/LineExtensionAmount",),
)
FATTURA_PA = dict(
    number=("DatiGeneraliDocumento/Numero",),
    date=("DatiGeneraliDocumento/Data",),
    seller=("CedentePrestatore/DatiAnagrafici/Anagrafica/Denominazione",),
    buyer=("CessionarioCommittente/DatiAnagrafici/Anagrafica/Denominazione",),
    seller_vat=("CedentePrestatore/DatiAnagrafici/IdFiscaleIVA/IdCodice",),
    iban=("DettaglioPagamento/IBAN",),
    currency=("DatiGeneraliDocumento/Divisa",),
    net=("DatiRiepilogo/ImponibileImporto",),
    vat=("DatiRiepilogo/Imposta",),
    gross=("DatiGeneraliDocumento/ImportoTotaleDocumento",),
    lines_total=(),
)

STANDARDS = {
    "CrossIndustryInvoice": "CII / Factur-X",
    "CrossIndustryDocument": "ZUGFeRD 1",
    "Invoice": "UBL / Peppol",
    "CreditNote": "UBL / Peppol",
    "FatturaElettronica": "FatturaPA (Italy)",
}


# ---- 1. Read the invoices


def tag(node):
    """Tag name without its namespace. Comments have no name."""
    return ET.QName(node).localname if isinstance(node.tag, str) else None


def find(root, path):
    """All the nodes at a path such as SellerTradeParty/Name, whatever their namespace."""
    steps = [f"*[local-name()='{name}']" for name in path.split("/")]
    return root.xpath(".//" + "/".join(steps))


def first_text(root, paths):
    for path in paths:
        nodes = find(root, path)
        if nodes and (nodes[0].text or "").strip():
            return nodes[0].text.strip()
    return None


def to_number(text):
    try:
        return float(text)
    except (TypeError, ValueError):
        return None


def standard(root):
    return STANDARDS.get(tag(root))


def is_cii(root):
    return standard(root) == "CII / Factur-X"


def read_xml(path):
    """The XML of an invoice, and whether it was attached inside a PDF."""
    name = path.name.lower()
    if name.endswith(".pdf"):
        for attachment, contents in pypdf.PdfReader(path).attachments.items():
            if attachment.lower().endswith(".xml"):
                return contents[0], "PDF with embedded XML"
    elif name.endswith((".xml", ".xml.sample")):
        return path.read_bytes(), "XML"
    return None, None


def read_fields(root):
    """One row of the table, with the same columns for every standard."""
    name = standard(root)
    if name == "UBL / Peppol":
        paths, line_tags = UBL, ["InvoiceLine", "CreditNoteLine"]
    elif name == "FatturaPA (Italy)":
        paths, line_tags = FATTURA_PA, ["DettaglioLinee"]
    else:
        paths, line_tags = CII, ["IncludedSupplyChainTradeLineItem"]

    row = {field: first_text(root, options) for field, options in paths.items()}
    if name == "UBL / Peppol":  # the number is an ID directly under the root
        row["number"] = next((node.text for node in root if tag(node) == "ID"), None)
    row["n_lines"] = sum(len(find(root, line)) for line in line_tags)
    for field in ("net", "vat", "gross", "lines_total"):
        row[field] = to_number(row[field])
    row["standard"] = name
    return row


paths = [*DATA.glob("corpus/**/*"), *RULES.glob("*/examples/*")]
documents, rows = [], []
already_read = set()
same_file_twice = unreadable = 0

for path in sorted({str(p) for p in paths if p.is_file()}):
    try:
        content, carrier = read_xml(Path(path))
        if content is None:
            continue
        fingerprint = hashlib.sha256(content).hexdigest()
        if fingerprint in already_read:
            same_file_twice += 1
            continue
        root = ET.fromstring(content, PARSER)
        namespace = ET.QName(root).namespace
        if not standard(root) or not namespace or "CBFBUY" in namespace:
            continue  # not an invoice
        fields = read_fields(root)
    except Exception:
        unreadable += 1  # the library contains broken files on purpose
        continue
    already_read.add(fingerprint)
    documents.append(root)
    rows.append({"file": str(Path(path).relative_to(DATA)), "carrier": carrier, **fields})

ledger = pd.DataFrame(rows)
print(len(ledger), "invoices read")


# ---- 2. Official validator of the European Commission

saxon = PySaxonProcessor(license=False)
compiler = saxon.new_xslt30_processor()
cii_rules = compiler.compile_stylesheet(stylesheet_file=str(RULES / "cii/xslt/EN16931-CII-validation.xslt"))
ubl_rules = compiler.compile_stylesheet(stylesheet_file=str(RULES / "ubl/xslt/EN16931-UBL-validation.xslt"))


def official_errors(root):
    """Names of the rules broken by an invoice. An empty list means that it is compliant."""
    rules = cii_rules if is_cii(root) else ubl_rules
    xml = saxon.parse_xml(xml_text=ET.tostring(root, encoding="unicode"))
    report = ET.fromstring(rules.transform_to_string(xdm_node=xml).encode(), PARSER)
    errors = report.xpath(".//*[local-name()='failed-assert'][@flag='fatal' or @role='fatal']")
    return sorted({error.get("id") for error in errors})


ledger["official_errors"] = None
for i in ledger.index[ledger.standard.isin(["CII / Factur-X", "UBL / Peppol"])]:
    try:
        ledger.at[i, "official_errors"] = official_errors(documents[i])
    except Exception:
        ledger.at[i, "official_errors"] = ["NOT PROCESSED"]
ledger["official_ok"] = ledger.official_errors.map(
    lambda errors: None if errors is None else len(errors) == 0
)
print("Official validation done")


# ---- 3. Set traps in compliant invoices

CII_PATHS = {
    "gross": "GrandTotalAmount",
    "iban": "PayeePartyCreditorFinancialAccount/IBANID",
    "currency": "ApplicableHeaderTradeSettlement/InvoiceCurrencyCode",
    "seller": "SellerTradeParty/Name",
    "vat": "ApplicableTradeTax/CalculatedAmount",
}
UBL_PATHS = {
    "gross": "LegalMonetaryTotal/TaxInclusiveAmount",
    "iban": "PayeeFinancialAccount/ID",
    "currency": "DocumentCurrencyCode",
    "seller": "AccountingSupplierParty/Party/PartyLegalEntity/RegistrationName",
    "vat": "TaxTotal/TaxSubtotal/TaxAmount",
}


def change(root, field, new_value):
    """Replace a field. Return False when the invoice does not have it."""
    nodes = find(root, (CII_PATHS if is_cii(root) else UBL_PATHS)[field])
    if not nodes:
        return False
    nodes[0].text = new_value(nodes[0].text)
    return True


def remove_seller(root):
    nodes = find(root, (CII_PATHS if is_cii(root) else UBL_PATHS)["seller"])
    for node in nodes:
        node.getparent().remove(node)
    return bool(nodes)


def fake_iban(_):
    """A French IBAN that does not exist, with a valid checksum."""
    account = "".join(random.choice("0123456789") for _ in range(23))
    checksum = 98 - int(account + "1527" + "00") % 97  # F = 15, R = 27
    return f"FR{checksum:02d}{account}"


def double_quantities(root):
    """Twice the quantity ordered. Every total is doubled too, so the invoice stays consistent."""
    for node in root.iter():
        name = tag(node)
        number = to_number(node.text) if name else None
        if number is None:
            continue
        parent = tag(node.getparent()) if node.getparent() is not None else None
        is_unit_price = name in ("ChargeAmount", "PriceAmount") or parent in (
            "AppliedTradeAllowanceCharge",
            "Price",
        )
        if name in ("BilledQuantity", "InvoicedQuantity", "CreditedQuantity"):
            node.text = f"{number * 2:.4f}".rstrip("0").rstrip(".")
        elif name.endswith("Amount") and not is_unit_price:
            node.text = f"{number * 2:.2f}"
    return True


# "file" traps break the format, "money" traps leave it intact
TRAPS = {
    "Total does not add up": ("file", lambda root: change(root, "gross", lambda v: f"{float(v) + 10:.2f}")),
    "VAT amount altered": ("file", lambda root: change(root, "vat", lambda v: f"{float(v) + 5:.2f}")),
    "Unknown currency code": ("file", lambda root: change(root, "currency", lambda v: "EURO")),
    "Supplier name missing": ("file", remove_seller),
    "Same invoice sent twice": ("money", lambda root: True),
    "Bank account replaced": ("money", lambda root: change(root, "iban", fake_iban)),
    "Double the quantity ordered": ("money", double_quantities),
}

# The invoices already approved: compliant, with an amount, one per supplier and number.
# Some have no bank account, so the bank account trap can only be set in the others.
usable = ledger.official_ok.eq(True) & (ledger.n_lines > 0) & (ledger.gross > 0)
approved = ledger[usable].drop_duplicates(["seller", "number"]).drop(columns="official_errors")
approved["invoice_id"] = approved.index

incoming = []
for i, number in approved.number.items():
    next_number = f"{number}-M2"
    for name, (kind, set_trap) in TRAPS.items():
        root = copy.deepcopy(documents[i])
        if not set_trap(root):
            continue
        fields = read_fields(root)
        if name != "Same invoice sent twice":
            fields["number"] = next_number
        compliant = not official_errors(root)
        incoming.append({"invoice_id": i, "fault": name, "kind": kind, "official_ok": compliant, **fields})
    # A genuine invoice from the same supplier, which must not be blocked
    fields = {**read_fields(documents[i]), "number": next_number}
    incoming.append({"invoice_id": i, "fault": "(genuine)", "kind": "clean", "official_ok": True, **fields})
incoming = pd.DataFrame(incoming)
print(len(approved), "approved invoices,", len(incoming), "invoices to check")


# ---- 4. Run the SQL controls and save the results

con = duckdb.connect()
con.register("approved", approved)
con.register("incoming", incoming)
con.execute((HERE / "controls.sql").read_text())
con.execute(f"copy (select * from verdict order by kind, fault, invoice_id) to '{HERE}/verdict.csv' (header)")
ledger.drop(columns="official_errors").to_csv(HERE / "ledger.csv", index=False)

score = con.sql("select * from score order by kind, fault").df()
genuine, blocked = con.execute(
    "select count(*), sum(blocked::int) from verdict where kind = 'clean'"
).fetchall()[0]
checked = ledger[ledger.official_ok.notna()]
broken_rules = checked.official_errors.explode().value_counts()

results = {
    "invoices_read": len(ledger),
    "found_inside_a_pdf": int((ledger.carrier != "XML").sum()),
    "same_file_twice": same_file_twice,
    "unreadable": unreadable,
    "by_standard": ledger.standard.value_counts().to_dict(),
    "checked_by_the_official_validator": len(checked),
    "refused_by_the_official_validator": int(checked.official_ok.eq(False).sum()),
    "most_broken_rules": broken_rules.head(6).to_dict(),
    "approved_invoices": len(approved),
    "genuine_invoices": [int(genuine), "blocked by mistake", int(blocked)],
    "traps": score.to_dict("records"),
}
(HERE / "results.json").write_text(json.dumps(results, indent=1, default=float))
print(score.to_string())
