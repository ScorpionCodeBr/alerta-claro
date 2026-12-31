"""Export to CAP — the Common Alerting Protocol (OASIS CAP v1.2).

CAP is the international standard format for emergency alerts: the same
structure behind cell-broadcast and siren systems worldwide. Alerta Claro
exports a draft alert as CAP XML so a civil-defence team can hand the file
to whatever official system it already uses. Alerta Claro itself sends
nothing and integrates with no official system.

`validate_cap` checks an XML document against the CAP structure (required
elements, enumerations, ISO timestamps) using only the standard library.
"""

from __future__ import annotations

import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone

from .model import Alert

CAP_NS = "urn:oasis:names:tc:emergency:cap:1.2"
ET.register_namespace("", CAP_NS)

CATEGORY_BY_HAZARD = {
    "flood": "Met",
    "landslide": "Geo",
    "dam": "Geo",
    "wildfire_smoke": "Fire",
    "extreme_heat": "Health",
    "storm": "Met",
    "other": "Other",
}
URGENCY_BY_HAZARD = {
    "flood": "Expected",
    "landslide": "Expected",
    "dam": "Immediate",
    "wildfire_smoke": "Expected",
    "extreme_heat": "Expected",
    "storm": "Expected",
    "other": "Unknown",
}
SEVERITY_BY_HAZARD = {
    "flood": "Severe",
    "landslide": "Severe",
    "dam": "Extreme",
    "wildfire_smoke": "Moderate",
    "extreme_heat": "Severe",
    "storm": "Severe",
    "other": "Unknown",
}
CERTAINTY_CAP = {
    "observed": "Observed",
    "likely": "Likely",
    "possible": "Possible",
    "unlikely": "Unlikely",
    "unknown": "Unknown",
}

CAP_CATEGORIES = {"Geo", "Met", "Safety", "Security", "Rescue", "Fire",
                  "Health", "Env", "Transport", "Infra", "CBRNE", "Other"}
CAP_URGENCY = {"Immediate", "Expected", "Future", "Past", "Unknown"}
CAP_SEVERITY = {"Extreme", "Severe", "Moderate", "Minor", "Unknown"}
CAP_CERTAINTY = {"Observed", "Likely", "Possible", "Unlikely", "Unknown"}
CAP_STATUS = {"Actual", "Exercise", "System", "Test", "Draft"}
CAP_MSGTYPE = {"Alert", "Update", "Cancel", "Ack", "Error"}
CAP_SCOPE = {"Public", "Restricted", "Private"}


def _q(tag: str) -> str:
    return f"{{{CAP_NS}}}{tag}"


def _iso(value: str) -> str:
    """Best-effort ISO 8601: keep values that already parse; pass others
    through only if they look like datetimes, else return '' (omitted)."""
    value = (value or "").strip()
    if not value:
        return ""
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
        return value
    except ValueError:
        return ""


def to_cap(alert: Alert, sent: str = "") -> str:
    """Serialise an Alert to a CAP 1.2 XML string."""
    sent = sent or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S+00:00")
    if not alert.identifier:
        import hashlib
        digest = hashlib.sha256(
            (alert.source + "|" + alert.headline + "|" + sent).encode("utf-8")
        ).hexdigest()[:12]
        identifier = f"alerta-claro-{digest}"
    else:
        identifier = alert.identifier
    sender = alert.source or "defesa-civil"

    root = ET.Element(_q("alert"))
    for tag, value in (
        ("identifier", identifier),
        ("sender", sender),
        ("sent", sent),
        ("status", "Actual"),
        ("msgType", "Alert"),
        ("source", alert.source),
        ("scope", "Public"),
    ):
        el = ET.SubElement(root, _q(tag))
        el.text = value

    info = ET.SubElement(root, _q("info"))
    area_where = alert.location
    if alert.location_detail:
        area_where = (area_where + " — " + alert.location_detail) if area_where else alert.location_detail
    description = alert.consequences or alert.headline
    fields = [
        ("language", alert.language or "pt-BR"),
        ("category", CATEGORY_BY_HAZARD.get(alert.hazard, "Other")),
        ("event", alert.headline or alert.hazard),
        ("responseType", "Prepare" if alert.hazard != "dam" else "Evacuate"),
        ("urgency", URGENCY_BY_HAZARD.get(alert.hazard, "Unknown")),
        ("severity", SEVERITY_BY_HAZARD.get(alert.hazard, "Unknown")),
        ("certainty", CERTAINTY_CAP.get(alert.certainty.lower(), "Unknown")),
        ("senderName", alert.source),
        ("headline", alert.headline),
        ("description", description),
        ("instruction", alert.action),
    ]
    onset = _iso(alert.onset)
    if onset:
        fields.append(("onset", onset))
    expires = _iso(alert.expires)
    if expires:
        fields.append(("expires", expires))
    if alert.info_url:
        fields.append(("web", alert.info_url))
    if alert.contact:
        fields.append(("contact", alert.contact))
    for tag, value in fields:
        el = ET.SubElement(info, _q(tag))
        el.text = value

    area = ET.SubElement(info, _q("area"))
    desc = ET.SubElement(area, _q("areaDesc"))
    desc.text = area_where
    if alert.geocode_ibge:
        geo = ET.SubElement(area, _q("geocode"))
        name = ET.SubElement(geo, _q("valueName"))
        name.text = "IBGE"
        val = ET.SubElement(geo, _q("value"))
        val.text = alert.geocode_ibge

    return '<?xml version="1.0" encoding="UTF-8"?>\n' + ET.tostring(
        root, encoding="unicode")


_ISO_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}([+-]\d{2}:\d{2}|Z)?$")


def validate_cap(xml_text: str) -> list:
    """Return a list of structural errors; empty list means valid CAP."""
    errors = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        return [f"XML does not parse: {exc}"]
    if root.tag != _q("alert"):
        return [f"root element must be <alert> in the CAP 1.2 namespace, got <{root.tag}>"]

    def child(parent, tag):
        return parent.find(_q(tag)) if parent is not None else None

    def require(parent, tag, where="alert"):
        el = child(parent, tag)
        if el is None or not (el.text or "").strip():
            errors.append(f"missing required <{tag}> in <{where}>")
            return None
        return el

    require(root, "identifier")
    require(root, "sender")
    sent = require(root, "sent")
    if sent is not None and not _ISO_RE.match(sent.text.strip()):
        errors.append("<sent> is not an ISO 8601 datetime")
    for tag, allowed in (("status", CAP_STATUS), ("msgType", CAP_MSGTYPE),
                         ("scope", CAP_SCOPE)):
        el = require(root, tag)
        if el is not None and el.text.strip() not in allowed:
            errors.append(f"<{tag}> value '{el.text.strip()}' not in {sorted(allowed)}")

    info = child(root, "info")
    if info is None:
        errors.append("missing required <info> in <alert>")
        return errors
    require(info, "language", "info")
    cat = require(info, "category", "info")
    if cat is not None and cat.text.strip() not in CAP_CATEGORIES:
        errors.append(f"<category> value '{cat.text.strip()}' not in CAP categories")
    require(info, "event", "info")
    for tag, allowed in (("urgency", CAP_URGENCY), ("severity", CAP_SEVERITY),
                         ("certainty", CAP_CERTAINTY)):
        el = require(info, tag, "info")
        if el is not None and el.text.strip() not in allowed:
            errors.append(f"<{tag}> value '{el.text.strip()}' not in {sorted(allowed)}")
    require(info, "headline", "info")
    require(info, "description", "info")
    require(info, "instruction", "info")
    for tag in ("onset", "expires"):
        el = child(info, tag)
        if el is not None and el.text and not _ISO_RE.match(el.text.strip()):
            errors.append(f"<{tag}> is not an ISO 8601 datetime")
    area = child(info, "area")
    if area is None:
        errors.append("missing required <area> in <info>")
    else:
        require(area, "areaDesc", "area")
    return errors
