"""Measure what the filter catches, on public invoices.

Each invoice is an XML file. Its values are turned into plain text, which is all the filter sees.
The XML tags tell which values are really an IBAN, an email or a name, and give the score.
"""

import hashlib
import json
import re
from pathlib import Path

import lxml.etree as ET
import pypdf

from masking import mask, unmask

HERE = Path(__file__).parent
DATA = HERE.parent / "data"
PARSER = ET.XMLParser(resolve_entities=False, no_network=True)

SIMPLE_TAGS = {
    "IBANID": "IBAN",
    "IBAN": "IBAN",
    "ElectronicMail": "EMAIL",
    "Telephone": "PHONE",
    "PersonName": "NAME",
    "RegistrationName": "NAME",
    "Denominazione": "NAME",
}


def tag(node):
    return ET.QName(node).localname if node is not None else ""


def kind_of(node):
    """The kind of sensitive data held by an XML node, or None."""
    name, parent = tag(node), tag(node.getparent())
    if name in SIMPLE_TAGS:
        return SIMPLE_TAGS[name]
    if name == "Name" and (parent.endswith("TradeParty") or parent in ("PartyName", "Contact")):
        return "NAME"
    if name == "ID" and parent == "SpecifiedTaxRegistration" and node.get("schemeID") == "VA":
        return "VAT"
    if name == "CompanyID" and parent == "PartyTaxScheme":
        return "VAT"
    if name == "CompleteNumber" and "Telephone" in parent:
        return "PHONE"
    if name == "URIID" and "Email" in parent:
        return "EMAIL"
    if name == "ID" and parent == "PayeeFinancialAccount" and re.match(r"[A-Z]{2}\d\d", node.text or ""):
        return "IBAN"
    return None


def read_xml(path):
    """The XML of an invoice, sometimes attached inside a PDF."""
    name = path.name.lower()
    if name.endswith(".pdf"):
        for attachment, contents in pypdf.PdfReader(path).attachments.items():
            if attachment.lower().endswith(".xml"):
                return contents[0]
    elif name.endswith((".xml", ".xml.sample")):
        return path.read_bytes()
    return None


def load_invoices():
    paths = [*DATA.glob("corpus/**/*"), *DATA.glob("eInvoicing-EN16931/*/examples/*")]
    already_read = set()
    invoices = []
    for path in sorted(str(p) for p in paths if p.is_file()):
        try:
            content = read_xml(Path(path))
            root = ET.fromstring(content, PARSER) if content else None
        except Exception:
            continue  # broken files are part of the public library
        if root is None or hashlib.sha256(content).hexdigest() in already_read:
            continue
        already_read.add(hashlib.sha256(content).hexdigest())

        lines, sensitive = [], set()
        first_name = None
        for node in root.iter():
            if not isinstance(node.tag, str) or len(node) or not (node.text or "").strip():
                continue
            value = re.sub(r"\s+", " ", node.text.strip())
            if len(value) > 2000:
                continue  # attached file
            lines.append(f"Field: {value}")
            kind = kind_of(node)
            if kind in ("IBAN", "VAT") and sum(c.isdigit() for c in value) < 6:
                continue  # example text such as "Seller VAT number"
            if kind and len(value) > 2:
                sensitive.add((kind, value))
                first_name = first_name or (value if kind == "NAME" else None)
        if sensitive:
            supplier = first_name or str(Path(path).relative_to(HERE.parent))
            invoices.append({"text": "\n".join(lines), "sensitive": sorted(sensitive), "supplier": supplier})
    return invoices


def used_for_tuning(invoice):
    """Half of the suppliers were used to write the rules, the other half only to measure them."""
    return int(hashlib.md5(invoice["supplier"].encode()).hexdigest(), 16) % 2 == 1


def measure(invoices, with_erp):
    found, total = {}, {}
    nothing_left = restored = amounts = amounts_kept = 0
    amount = r"(?m)^Field: (-?\d+\.\d{2})$"
    for invoice in invoices:
        # With the ERP, every customer and supplier of the invoice is supposed to be known
        names = {v for kind, v in invoice["sensitive"] if kind == "NAME" and len(v) > 3} if with_erp else ()
        masked, codes = mask(invoice["text"], names)
        missed = 0
        for kind, value in invoice["sensitive"]:
            hidden = not re.search(rf"(?<!\w){re.escape(value)}(?!\w)", masked)
            total[kind] = total.get(kind, 0) + 1
            found[kind] = found.get(kind, 0) + hidden
            missed += not hidden
        nothing_left += missed == 0
        restored += unmask(masked, codes) == invoice["text"]
        amounts += len(re.findall(amount, invoice["text"]))
        amounts_kept += len(re.findall(amount, masked))
    return {
        "documents": len(invoices),
        "documents_with_nothing_left": nothing_left,
        "documents_restored": restored,
        "found": {kind: [found[kind], total[kind]] for kind in sorted(total)},
        "amounts": amounts,
        "amounts_kept": amounts_kept,
    }


invoices = load_invoices()
test = [invoice for invoice in invoices if not used_for_tuning(invoice)]
results = {
    "invoices_read": len(invoices),
    "rules_only": measure(test, with_erp=False),
    "rules_and_erp": measure(test, with_erp=True),
}
(HERE / "results.json").write_text(json.dumps(results, indent=1))
print(json.dumps(results, indent=1))
