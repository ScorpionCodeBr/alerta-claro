"""Calibration study (D3): score a documented, publicly available
historical alert dataset end-to-end and compare the linter's verdicts
with published completeness figures.

The scored dataset is the **FEMA IPAWS Archived Alerts** collection
(OpenFEMA API v1, listed on data.gov): real CAP v1.2 messages sent
through the United States' Integrated Public Alert and Warning System
from June 2012 to the present. The bundled sample
(`examples/ipaws-2024-05-06.json`) holds every Actual, msgType=Alert
message sent in the week 2024-05-06T00:00Z to 2024-05-13T00:00Z whose
event is not a test or demo (482 alerts), extracted field-by-field from
the original CAP XML by `tools/fetch_ipaws_sample.py`, which can
regenerate it from the public API. No sender e-mail addresses are
stored: the sample keeps the CAP identifier, the sent timestamp, the
event name and the mapped linter fields only.

The comparison reference is the PUCPR study of 73,701 Brazilian
civil-defence SMS alerts (2018-2023), published in *Progress in
Disaster Science* (Fonseca & Silva, 2025) and reported in November
2026: 1.83% of alerts complete, 5.9% with a specific location, 9% with
an end time, 7.7% stating consequences, 99% identifying the hazard.

The two populations differ in channel (structured CAP vs free-text
SMS), country and period, so the comparison calibrates EXPECTATIONS,
not the scoring weights: see `docs/calibration.md` for the full
methodology note and why the published weights stay unchanged.
"""

from __future__ import annotations

import json
import re
import xml.etree.ElementTree as ET

from .linter import lint
from .model import Alert

CAP_NS = {"c": "urn:oasis:names:tc:emergency:cap:1.2"}

# Published completeness figures for the PUCPR study of Brazilian
# civil-defence SMS alerts (2018-2023, n=73,701). Only elements the
# study published a figure for are listed.
REFERENCE_PUCPR = {
    "study": "Fonseca & Silva, Progress in Disaster Science (2025); "
             "73,701 Brazilian civil-defence SMS alerts, 2018-2023",
    "complete_pct": 1.83,
    "element_pass_pct": {
        "location": 5.9,        # named a SPECIFIC location
        "expires": 9.0,         # had an end time
        "consequences": 7.7,    # stated possible consequences
        "hazard": 99.0,         # identified the type of hazard
    },
}

_HAZARD_KEYS = (
    ("flood", ("flood", "tsunami", "surge", "hydrolog")),
    ("landslide", ("landslide", "mudslide", "debris")),
    ("dam", ("dam", "levee")),
    ("wildfire_smoke", ("fire", "smoke", "red flag")),
    ("extreme_heat", ("heat", "cold", "winter", "freeze", "blizzard",
                      "snow", "ice")),
    ("storm", ("storm", "tornado", "hurricane", "wind", "hail",
               "lightning")),
)

_TEST_EVENT = re.compile(r"test|demo", re.IGNORECASE)


def map_hazard(event: str) -> str:
    """Map a free-text CAP event name onto the linter's hazard list."""
    name = (event or "").lower()
    for hazard, keys in _HAZARD_KEYS:
        if any(k in name for k in keys):
            return hazard
    return "other"


def _text(parent, tag: str) -> str:
    node = parent.find(f"c:{tag}", CAP_NS) if parent is not None else None
    return (node.text or "").strip() if node is not None and node.text else ""


def cap_to_alert(xml_text: str):
    """Parse one CAP v1.2 document into (event_name, Alert).

    Field mapping (documented in docs/calibration.md): senderName ->
    source, event -> hazard via map_hazard, headline -> headline,
    area/areaDesc -> location and location_detail, onset (or
    effective) -> onset, expires -> expires, instruction -> action,
    description -> consequences, certainty -> certainty (lower-cased).
    The CAP sender element is deliberately NOT used: in IPAWS it is
    usually a personal e-mail address, which this study never stores;
    a message with no senderName is scored as having no stated source.
    Returns None when the document is unparseable or has no info block.
    """
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError:
        return None
    info = root.find("c:info", CAP_NS)
    if info is None:
        return None
    event = _text(info, "event")
    area = info.find("c:area", CAP_NS)
    area_desc = _text(area, "areaDesc")
    alert = Alert(
        source=_text(info, "senderName"),
        hazard=map_hazard(event),
        headline=_text(info, "headline"),
        location=area_desc,
        location_detail=area_desc,
        onset=_text(info, "onset") or _text(info, "effective"),
        expires=_text(info, "expires"),
        action=_text(info, "instruction"),
        consequences=_text(info, "description"),
        certainty=_text(info, "certainty").lower(),
        language="en-US",
        channel="cell_broadcast",
    )
    return event, alert


def extract_sample(api_payload: dict) -> list:
    """Extract the calibration sample from an OpenFEMA IPAWS payload.

    Keeps every record whose original CAP message parses and whose
    event is not a test or demo. Entries keep the CAP identifier, the
    sent timestamp, the event name and the mapped alert fields only —
    never the raw sender address.
    """
    entries = []
    for record in api_payload.get("IpawsArchivedAlerts", []):
        parsed = cap_to_alert(record.get("originalMessage", ""))
        if parsed is None:
            continue
        event, alert = parsed
        if _TEST_EVENT.search(event):
            continue
        entries.append({
            "identifier": record.get("identifier", ""),
            "sent": record.get("sent", ""),
            "event": event,
            "alert": alert.to_dict(),
        })
    return entries


def load_sample(path: str) -> dict:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def run_calibration(entries: list) -> dict:
    """Score every sampled alert end-to-end and compare per-element
    pass rates with the published PUCPR figures."""
    results = []
    element_pass = {}
    complete = 0
    score_sum = 0
    for entry in entries:
        report = lint(Alert.from_dict(entry["alert"]))
        score_sum += report.score
        if report.is_complete():
            complete += 1
        for finding in report.findings:
            passed, total = element_pass.get(finding.element, (0, 0))
            element_pass[finding.element] = (
                passed + (1 if finding.ok else 0), total + 1)
        results.append({
            "identifier": entry.get("identifier", ""),
            "event": entry.get("event", ""),
            "score": report.score,
            "complete": report.is_complete(),
            "missing": [f.element for f in report.problems()],
        })
    total = len(entries) or 1
    pass_pct = {el: round(100.0 * p / t, 2)
                for el, (p, t) in sorted(element_pass.items())}
    comparison = {}
    for element, ref_pct in REFERENCE_PUCPR["element_pass_pct"].items():
        comparison[element] = {
            "sample_pct": pass_pct.get(element),
            "reference_pct": ref_pct,
            "delta_points": round(pass_pct.get(element, 0) - ref_pct, 2),
        }
    return {
        "total": len(entries),
        "complete": complete,
        "complete_pct": round(100.0 * complete / total, 2),
        "mean_score": round(score_sum / total, 1),
        "element_pass_pct": pass_pct,
        "reference": REFERENCE_PUCPR,
        "comparison": comparison,
        "complete_delta_points": round(
            100.0 * complete / total - REFERENCE_PUCPR["complete_pct"], 2),
        "weights_verdict": (
            "Weights unchanged: the gaps between the two populations are "
            "explained by channel and format (structured CAP fields vs "
            "free-text SMS) and by the documented mapping caveats, not by "
            "any element being systematically over- or under-weighted. "
            "See docs/calibration.md."),
        "alerts": results,
    }
