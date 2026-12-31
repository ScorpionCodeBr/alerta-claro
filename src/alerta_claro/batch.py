"""Batch mode (D1): lint a whole season archive at once and emit an HTML
season report per municipality.

A season archive is a single JSON file holding many alerts. Two shapes
are accepted:

1. An object::

       {
         "municipality": "Santa Aurora do Vale",
         "season": "2026 rainy season",
         "synthetic": true,
         "alerts": [
           {"id": "2026-01-10-flood", "alert": { ... Alert fields ... }},
           ...
         ]
       }

2. A bare list of entries, in the same entry shape as the corpus
   (``{"id": ..., "alert": {...}}``) or as bare alert objects.

Grouping is per municipality: an entry may carry its own
``municipality``; otherwise the archive-level municipality is used,
otherwise the alert's ``location`` field, otherwise ``unknown``.

The report is a standalone HTML file (no external assets, every value
HTML-escaped). It answers the season question a coordinator actually
asks — "what share of *our* alerts were complete, and what did the
rest keep missing?" — the local version of the study's headline
"only 1.83% of your alerts were complete".

Alerta Claro sends nothing and integrates with no official system.
A score of 100 means COMPLETE, never correct.
"""

from __future__ import annotations

import html
import json
import statistics
from collections import Counter, defaultdict

from .linter import lint
from .model import Alert

LANGS = ("pt", "en", "es")

LABELS = {
    "pt": {
        "title": "Relatório da temporada — Alerta Claro",
        "season": "Temporada",
        "municipality": "Município",
        "unknown": "(sem município)",
        "total": "Alertas",
        "complete": "Completos (100/100)",
        "complete_pct": "Completos",
        "mean": "Nota média",
        "median": "Nota mediana",
        "grades": "Por faixa",
        "failures": "Falhas por elemento",
        "alerts": "Alertas da temporada",
        "id": "ID",
        "hazard": "Perigo",
        "score": "Nota",
        "grade": "Faixa",
        "missing": "O que falta",
        "headline": "Título",
        "none_missing": "—",
        "synthetic": "Arquivo sintético de exemplo: alertas fictícios, município fictício. Não são dados reais de nenhum órgão.",
        "disclaimer": "Nota 100 significa COMPLETO, não correto: o revisor confere se o alerta diz onde, quando e o que fazer — não se a previsão estava certa. O Alerta Claro não envia nada e não se integra a nenhum sistema oficial.",
        "overall": "Geral (todos os municípios)",
        "per_municipality": "Por município",
        "per_hazard": "Por perigo",
    },
    "en": {
        "title": "Season report — Alerta Claro",
        "season": "Season",
        "municipality": "Municipality",
        "unknown": "(no municipality)",
        "total": "Alerts",
        "complete": "Complete (100/100)",
        "complete_pct": "Complete",
        "mean": "Mean score",
        "median": "Median score",
        "grades": "By grade",
        "failures": "Failures by element",
        "alerts": "Season alerts",
        "id": "ID",
        "hazard": "Hazard",
        "score": "Score",
        "grade": "Grade",
        "missing": "What is missing",
        "headline": "Headline",
        "none_missing": "—",
        "synthetic": "Synthetic example archive: fictional alerts, fictional municipality. Not real data from any body.",
        "disclaimer": "A score of 100 means COMPLETE, not correct: the linter checks that the alert says where, when and what to do — not that the forecast was right. Alerta Claro sends nothing and integrates with no official system.",
        "overall": "Overall (all municipalities)",
        "per_municipality": "By municipality",
        "per_hazard": "By hazard",
    },
    "es": {
        "title": "Informe de la temporada — Alerta Claro",
        "season": "Temporada",
        "municipality": "Municipio",
        "unknown": "(sin municipio)",
        "total": "Alertas",
        "complete": "Completos (100/100)",
        "complete_pct": "Completos",
        "mean": "Nota media",
        "median": "Nota mediana",
        "grades": "Por franja",
        "failures": "Fallos por elemento",
        "alerts": "Alertas de la temporada",
        "id": "ID",
        "hazard": "Peligro",
        "score": "Nota",
        "grade": "Franja",
        "missing": "Lo que falta",
        "headline": "Titular",
        "none_missing": "—",
        "synthetic": "Archivo sintético de ejemplo: alertas ficticias, municipio ficticio. No son datos reales de ningún organismo.",
        "disclaimer": "Una nota de 100 significa COMPLETO, no correcto: el revisor comprueba si el alerta dice dónde, cuándo y qué hacer — no si el pronóstico era correcto. Alerta Claro no envía nada y no se integra con ningún sistema oficial.",
        "overall": "General (todos los municipios)",
        "per_municipality": "Por municipio",
        "per_hazard": "Por peligro",
    },
}


def load_archive(path: str) -> dict:
    """Load a season archive JSON file and normalise it to
    ``{"municipality", "season", "synthetic", "entries"}`` where each
    entry is ``{"id", "municipality", "alert": Alert}``."""
    with open(path, encoding="utf-8") as fh:
        raw = json.load(fh)
    if isinstance(raw, list):
        meta = {"municipality": "", "season": "", "synthetic": False}
        raw_entries = raw
    elif isinstance(raw, dict):
        meta = {
            "municipality": str(raw.get("municipality", "") or ""),
            "season": str(raw.get("season", "") or ""),
            "synthetic": bool(raw.get("synthetic", False)),
        }
        raw_entries = raw.get("alerts", [])
        if not isinstance(raw_entries, list):
            raise ValueError("archive 'alerts' must be a list")
    else:
        raise ValueError("archive must be a JSON object or a list")

    entries = []
    for i, item in enumerate(raw_entries):
        if not isinstance(item, dict):
            raise ValueError(f"archive entry {i} is not an object")
        if "alert" in item and isinstance(item["alert"], dict):
            alert = Alert.from_dict(item["alert"])
            entry_id = str(item.get("id", "") or f"alert-{i + 1}")
            municipality = str(item.get("municipality", "") or "")
        else:
            # Bare alert object (corpus/alert shape).
            alert = Alert.from_dict(item)
            entry_id = str(item.get("id", "") or f"alert-{i + 1}")
            municipality = ""
        municipality = municipality or meta["municipality"] or alert.location or ""
        entries.append({"id": entry_id, "municipality": municipality, "alert": alert})
    return {**meta, "entries": entries}


def _summarise(rows: list) -> dict:
    total = len(rows)
    scores = [r["score"] for r in rows]
    complete = sum(1 for r in rows if r["complete"])
    failures: Counter = Counter()
    grades: Counter = Counter()
    for r in rows:
        failures.update(r["missing"])
        grades[r["grade"]] += 1
    return {
        "total": total,
        "complete": complete,
        "complete_pct": round(100.0 * complete / total, 2) if total else 0.0,
        "mean_score": round(statistics.fmean(scores), 2) if scores else 0.0,
        "median_score": statistics.median(scores) if scores else 0,
        "element_failures": dict(sorted(failures.items())),
        "grades": dict(sorted(grades.items())),
    }


def score_archive(archive: dict) -> dict:
    """Score every entry in a loaded archive. Returns the overall
    summary, per-municipality summaries, per-hazard summaries and the
    per-alert rows."""
    rows = []
    for entry in archive["entries"]:
        report = lint(entry["alert"])
        rows.append({
            "id": entry["id"],
            "municipality": entry["municipality"],
            "hazard": entry["alert"].hazard,
            "headline": entry["alert"].headline,
            "score": report.score,
            "grade": report.grade,
            "complete": report.is_complete(),
            "missing": [f.element for f in report.problems()],
        })
    by_muni: dict = defaultdict(list)
    by_hazard: dict = defaultdict(list)
    for r in rows:
        by_muni[r["municipality"]].append(r)
        by_hazard[r["hazard"] or "other"].append(r)
    return {
        "municipality": archive.get("municipality", ""),
        "season": archive.get("season", ""),
        "synthetic": bool(archive.get("synthetic", False)),
        "overall": _summarise(rows),
        "municipalities": {
            name: {**_summarise(group), "alerts": group}
            for name, group in sorted(by_muni.items())
        },
        "hazards": {
            name: _summarise(group) for name, group in sorted(by_hazard.items())
        },
        "alerts": rows,
    }


def _esc(value) -> str:
    return html.escape(str(value), quote=True)


def _summary_table(summary: dict, labels: dict) -> str:
    failures = ", ".join(
        f"{_esc(k)}: {v}" for k, v in summary["element_failures"].items()) or labels["none_missing"]
    grades = ", ".join(
        f"{_esc(k)}: {v}" for k, v in summary["grades"].items()) or labels["none_missing"]
    return (
        "<table><tbody>"
        f"<tr><th>{_esc(labels['total'])}</th><td>{summary['total']}</td></tr>"
        f"<tr><th>{_esc(labels['complete'])}</th><td>{summary['complete']} "
        f"({summary['complete_pct']}%)</td></tr>"
        f"<tr><th>{_esc(labels['mean'])}</th><td>{summary['mean_score']}</td></tr>"
        f"<tr><th>{_esc(labels['median'])}</th><td>{summary['median_score']}</td></tr>"
        f"<tr><th>{_esc(labels['grades'])}</th><td>{grades}</td></tr>"
        f"<tr><th>{_esc(labels['failures'])}</th><td>{failures}</td></tr>"
        "</tbody></table>"
    )


def render_html_report(summary: dict, lang: str = "pt") -> str:
    """Render a scored archive as a standalone HTML season report.
    Every dynamic value is HTML-escaped; the page needs no external
    assets and works offline."""
    if lang not in LABELS:
        raise ValueError(f"unknown lang: {lang}")
    labels = LABELS[lang]
    html_lang = {"pt": "pt-BR", "en": "en", "es": "es"}[lang]
    parts = [
        "<!DOCTYPE html>",
        f'<html lang="{html_lang}">',
        "<head>",
        '<meta charset="utf-8">',
        '<meta name="viewport" content="width=device-width, initial-scale=1">',
        f"<title>{_esc(labels['title'])}</title>",
        "<style>body{font-family:system-ui,sans-serif;margin:2rem auto;max-width:60rem;"
        "padding:0 1rem;line-height:1.5}table{border-collapse:collapse;margin:1rem 0}"
        "th,td{border:1px solid #888;padding:.35rem .6rem;text-align:left}"
        ".note{border:1px solid #888;padding:.75rem 1rem}</style>",
        "</head>",
        "<body>",
        f"<h1>{_esc(labels['title'])}</h1>",
    ]
    if summary.get("season"):
        parts.append(f"<p><strong>{_esc(labels['season'])}:</strong> {_esc(summary['season'])}</p>")
    if summary.get("synthetic"):
        parts.append(f'<p class="note">{_esc(labels["synthetic"])}</p>')
    parts.append(f"<h2>{_esc(labels['overall'])}</h2>")
    parts.append(_summary_table(summary["overall"], labels))

    parts.append(f"<h2>{_esc(labels['per_municipality'])}</h2>")
    for name, muni in summary["municipalities"].items():
        shown = name or labels["unknown"]
        parts.append(f"<h3>{_esc(labels['municipality'])}: {_esc(shown)}</h3>")
        parts.append(_summary_table(muni, labels))
        parts.append(
            "<table><thead><tr>"
            f"<th>{_esc(labels['id'])}</th><th>{_esc(labels['hazard'])}</th>"
            f"<th>{_esc(labels['headline'])}</th><th>{_esc(labels['score'])}</th>"
            f"<th>{_esc(labels['grade'])}</th><th>{_esc(labels['missing'])}</th>"
            "</tr></thead><tbody>"
        )
        for r in muni["alerts"]:
            missing = ", ".join(r["missing"]) or labels["none_missing"]
            parts.append(
                "<tr>"
                f"<td>{_esc(r['id'])}</td><td>{_esc(r['hazard'])}</td>"
                f"<td>{_esc(r['headline'])}</td><td>{r['score']}/100</td>"
                f"<td>{_esc(r['grade'])}</td><td>{_esc(missing)}</td>"
                "</tr>"
            )
        parts.append("</tbody></table>")

    parts.append(f"<h2>{_esc(labels['per_hazard'])}</h2>")
    parts.append(
        "<table><thead><tr>"
        f"<th>{_esc(labels['hazard'])}</th><th>{_esc(labels['total'])}</th>"
        f"<th>{_esc(labels['complete_pct'])}</th><th>{_esc(labels['mean'])}</th>"
        "</tr></thead><tbody>"
    )
    for name, hz in summary["hazards"].items():
        parts.append(
            f"<tr><td>{_esc(name)}</td><td>{hz['total']}</td>"
            f"<td>{hz['complete_pct']}%</td><td>{hz['mean_score']}</td></tr>"
        )
    parts.append("</tbody></table>")
    parts.append(f'<p class="note">{_esc(labels["disclaimer"])}</p>')
    parts.append("</body>")
    parts.append("</html>")
    return "\n".join(parts) + "\n"
