"""Score a corpus of alerts and summarise the failure modes.

The documented corpus (examples/corpus.json) is SYNTHETIC: each alert was
written to mirror one failure mode measured by the PUCPR study of 73,701
Brazilian civil-defence SMS alerts (2018–2023), in which only 1.83% of
alerts were complete, only 5.9% named a specific location and only 9% had
an end time. The corpus proves the linter CATCHES those modes; it does not
reproduce the study.
"""

from __future__ import annotations

import json

from .linter import lint
from .model import Alert


def score_corpus(entries: list) -> dict:
    """entries: list of dicts {id, mirrors, alert}. Returns per-alert scores
    plus aggregate statistics: completeness rate and per-element failure
    counts."""
    results = []
    element_failures: dict = {}
    complete = 0
    for entry in entries:
        alert = Alert.from_dict(entry["alert"])
        report = lint(alert)
        if report.is_complete():
            complete += 1
        for finding in report.problems():
            element_failures[finding.element] = element_failures.get(finding.element, 0) + 1
        results.append({
            "id": entry.get("id", ""),
            "mirrors": entry.get("mirrors", ""),
            "score": report.score,
            "grade": report.grade,
            "complete": report.is_complete(),
            "missing": [f.element for f in report.problems()],
        })
    total = len(entries) or 1
    return {
        "alerts": results,
        "total": len(entries),
        "complete": complete,
        "complete_pct": round(100.0 * complete / total, 2),
        "element_failures": element_failures,
    }


def load_corpus(path: str) -> list:
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)
