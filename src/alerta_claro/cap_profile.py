"""Brazilian CAP profile (D2): sender identifiers and IBGE geocodes.

This is a *recommended local convention*, documented by this project for
municipal teams — it is **not** an official mandate and Alerta Claro
integrates with no official system. It answers two questions a team hits
the first time it exports CAP:

1. What should ``<sender>`` be? CAP requires a stable identifier for the
   issuing body. This profile recommends a dotted, lower-case, ASCII
   identifier: ``br.<uf>.<municipality-slug>.<body-slug>`` — e.g.
   ``br.xx.santa-aurora-do-vale.defesa-civil`` for the fictional example
   municipality. It must be stable across alerts (never a person's name,
   never a phone number, never a generic word like "autoridades"), so
   receiving systems and archives can group alerts by issuer.

2. What goes in ``<area><geocode>``? The IBGE municipality code:
   ``valueName`` is ``IBGE`` and ``value`` is the municipality's 7-digit
   code (2-digit federation-unit prefix + 4-digit municipality + 1 check
   digit). Teams copy their real code from the IBGE municipality table;
   this module validates the *shape* (7 digits, known UF prefix) only —
   it does not verify the check digit or that the code names the team's
   own municipality. The fictional example code ``0000000`` deliberately
   fails this profile check: it is a placeholder, not a real code.

Every profile example is synthetic, uses the fictional municipality
Santa Aurora do Vale, and sends nothing.
"""

from __future__ import annotations

import re
import unicodedata

from .cap import CATEGORY_BY_HAZARD, SEVERITY_BY_HAZARD, URGENCY_BY_HAZARD
from .model import HAZARDS

# IBGE federation-unit prefixes (first two digits of the municipality code).
UF_CODES = {
    "11": "RO", "12": "AC", "13": "AM", "14": "RR", "15": "PA",
    "16": "AP", "17": "TO", "21": "MA", "22": "PI", "23": "CE",
    "24": "RN", "25": "PB", "26": "PE", "27": "AL", "28": "SE",
    "29": "BA", "31": "MG", "32": "ES", "33": "RJ", "35": "SP",
    "41": "PR", "42": "SC", "43": "RS", "50": "MS", "51": "MT",
    "52": "GO", "53": "DF",
}
UF_BY_SIGLA = {sigla: code for code, sigla in UF_CODES.items()}

GENERIC_SENDERS = {"autoridades", "authorities", "autoridad", "defesa-civil",
                   "civil-defence", "defensa-civil", "prefeitura", "alerta"}

_SENDER_RE = re.compile(r"^br\.[a-z]{2}\.[a-z0-9]+(-[a-z0-9]+)*\.[a-z0-9]+(-[a-z0-9]+)*$")


def slugify(text: str) -> str:
    """Lower-case ASCII slug: accents stripped, non-alphanumerics -> '-'."""
    norm = unicodedata.normalize("NFKD", text or "")
    ascii_text = norm.encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_text.lower()).strip("-")
    return re.sub(r"-{2,}", "-", slug)


def sender_identifier(municipality: str, uf: str, body: str = "Defesa Civil") -> str:
    """Build the recommended sender identifier for a municipal body.

    >>> sender_identifier("Santa Aurora do Vale", "XX")  # fictional UF
    'br.xx.santa-aurora-do-vale.defesa-civil'
    """
    uf_slug = slugify(uf)[:2]
    return f"br.{uf_slug}.{slugify(municipality)}.{slugify(body)}"


def validate_sender_identifier(sender: str) -> list:
    """Return profile errors for a sender identifier; [] means it follows
    the recommended convention."""
    sender = (sender or "").strip()
    if not sender:
        return ["sender identifier is empty"]
    errors = []
    if sender != sender.lower() or not sender.isascii():
        errors.append("sender identifier must be lower-case ASCII")
    if sender in GENERIC_SENDERS or " " in sender:
        errors.append("sender identifier is generic or contains spaces; "
                      "use br.<uf>.<municipality>.<body>")
    elif not _SENDER_RE.match(sender):
        errors.append("sender identifier must match "
                      "br.<uf>.<municipality-slug>.<body-slug>")
    else:
        uf = sender.split(".")[1].upper()
        if uf not in UF_BY_SIGLA:
            errors.append(f"sender identifier UF '{uf}' is not a Brazilian "
                          "federation-unit sigla (the fictional example "
                          "municipality aside, use the team's real UF)")
    return errors


def validate_ibge_code(code: str) -> list:
    """Return profile errors for an IBGE municipality code; [] means the
    shape is valid (7 digits, known UF prefix). The check digit and the
    code's ownership are NOT verified — see the module docstring."""
    code = (code or "").strip()
    if not code:
        return ["IBGE code is empty"]
    errors = []
    if not re.fullmatch(r"\d{7}", code):
        errors.append("IBGE code must be exactly 7 digits")
    elif code[:2] not in UF_CODES:
        errors.append(f"IBGE code prefix '{code[:2]}' is not a known "
                      "federation-unit code")
    return errors


def profile_example(hazard: str) -> dict:
    """One synthetic profile example per hazard, for the fictional
    municipality Santa Aurora do Vale."""
    if hazard not in HAZARDS:
        raise ValueError(f"unknown hazard: {hazard}")
    return {
        "hazard": hazard,
        "synthetic": True,
        "municipality": "Santa Aurora do Vale (fictional)",
        "sender": "br.xx.santa-aurora-do-vale.defesa-civil",
        "senderName": "Defesa Civil de Santa Aurora do Vale",
        "geocode": {"valueName": "IBGE", "value": "0000000",
                    "note": "placeholder shape only — replace with the "
                            "municipality's real 7-digit IBGE code"},
        "category": CATEGORY_BY_HAZARD.get(hazard, "Other"),
        "urgency": URGENCY_BY_HAZARD.get(hazard, "Unknown"),
        "severity": SEVERITY_BY_HAZARD.get(hazard, "Unknown"),
    }


def profile_examples() -> list:
    """Profile examples for every hazard the template library covers."""
    return [profile_example(h) for h in HAZARDS if h != "other"]
