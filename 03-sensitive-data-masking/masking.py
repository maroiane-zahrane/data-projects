"""Replace the sensitive data of a text by codes before it is sent to an AI, and put it back in the answer.

text, codes = mask("Please pay FR76 3000 6000 0112 3456 7890 189")
answer = unmask(answer_of_the_ai, codes)
"""

import re

COMPANY = (
    r"(?:GmbH(?: & Co\.? KG)?|AG|KG|e\.?K\.?|SAS|SARL|SA|S\.r\.l\.?|SpA|S\.p\.A\.?|Ltd\.?|Limited"
    r"|BV|B\.V\.|NV|AS|ASA|AB|Oy|Inc\.?|mbH|OHG|UG|PLC)"
)
COUNTRIES = "BE|DE|DK|FI|FR|HU|IT|LU|NL|NO|PL|SE|ES|GB|CZ|PT|SK|SI|RO|BG|HR|EE|LT|LV|IE|EL|MT|CY"

EMAIL = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"
IBAN = r"\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]){11,30}\b"
VAT = rf"\b(?:ATU\d{{8}}|(?:{COUNTRIES}) ?(?=[A-Z0-9]*\d{{6}})[A-Z0-9]{{8,12}}(?:MVA)?)\b"
TAX_ID = r"(?<![\w/])\d{2,3}/\d{3}/\d{4,5}(?![\w/])"
PHONE = "|".join(
    [
        r"(?<![\w.,/-])(?:\+|00)\d{1,3}[ ()/.-]*\d(?:[ ()/.-]{0,2}\d){5,12}(?![\w])",  # +33 1 23 45 67 89
        r"(?<![\w.,/-])\(?0\d{1,5}\)?[ /-]{1,3}\d(?:[ /-]?\d){4,10}(?![\w.,])",  # (030) 123 456
        r"(?<![\w.,/-])0[1-9]\d{8,9}(?![\w.,])",  # 0123456789
    ]
)
COMPANY_NAME = rf"(?m)(?<=: )[^:\n]*?\b{COMPANY}(?=\W|$)"
PERSON_NAME = r"(?m)(?<=: )(?:Herrn?|Frau|Mr\.?|Mrs\.?|M\.|Mme) ?[A-ZÄÖÜ][^\n]+"

# The order matters. An IBAN contains numbers that look like a phone number, so it goes first.
RULES = [
    ("EMAIL", EMAIL),
    ("IBAN", IBAN),
    ("VAT", VAT),
    ("TAXID", TAX_ID),
    ("PHONE", PHONE),
    ("NAME", COMPANY_NAME),
    ("NAME", PERSON_NAME),
]


def looks_like_an_iban(text):
    """The checksum is not tested, because a mistyped account number is still sensitive."""
    text = re.sub(r"\s", "", text)
    return 15 <= len(text) <= 34 and sum(c.isdigit() for c in text) >= 10


def mask(text, known_names=()):
    """Return the text without its sensitive data, and the dictionary {code: real value}."""
    codes = {}
    count = {}

    def code_for(kind, value):
        for code, known_value in codes.items():
            if known_value == value:
                return code  # the same value always gets the same code
        count[kind] = count.get(kind, 0) + 1
        code = f"[{kind}_{count[kind]}]"
        codes[code] = value
        return code

    # Customers and suppliers of the ERP first, longest name first
    for name in sorted(known_names, key=len, reverse=True):
        pattern = rf"(?<!\w){re.escape(name)}(?!\w)"
        text = re.sub(pattern, lambda match: code_for("NAME", match[0]), text)

    for kind, pattern in RULES:

        def replace(match):
            if kind == "IBAN" and not looks_like_an_iban(match[0]):
                return match[0]
            return code_for(kind, match[0])

        text = re.sub(pattern, replace, text)
    return text, codes


def unmask(text, codes):
    for code, value in codes.items():
        text = text.replace(code, value)
    return text
