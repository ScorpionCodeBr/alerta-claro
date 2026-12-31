"""Command line: alerta-claro lint | template | cap | corpus.

  alerta-claro lint alerta.json [--lang pt|en|es] [--json]
  alerta-claro template flood [--lang pt|en|es]
  alerta-claro cap alerta.json [-o alerta.xml]
  alerta-claro corpus [corpus.json] [--json]

Exit code of `lint` is 0 when the alert is complete (score 100) and 1
otherwise, so a team can gate a draft in a script. `cap` exits 1 if the
exported XML fails structural validation.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .cap import to_cap, validate_cap
from .corpus import load_corpus, score_corpus
from .linter import lint
from .model import Alert
from .templates import TEMPLATES, get_template

GRADE_LABEL = {
    "pt": {"complete": "COMPLETO", "good": "BOM, MAS CORRIJA", "incomplete": "INCOMPLETO", "critical": "CRÍTICO"},
    "en": {"complete": "COMPLETE", "good": "GOOD, BUT FIX", "incomplete": "INCOMPLETE", "critical": "CRITICAL"},
    "es": {"complete": "COMPLETO", "good": "BUENO, PERO CORRIJA", "incomplete": "INCOMPLETO", "critical": "CRÍTICO"},
}
SCORE_LABEL = {"pt": "Nota de completude", "en": "Completeness score", "es": "Nota de completitud"}
CHANNEL_LABEL = {
    "pt": "Caracteres: {n} · SMS: {seg} segmento(s) ({enc}) · Cell Broadcast: {pages} página(s) de 360",
    "en": "Characters: {n} · SMS: {seg} segment(s) ({enc}) · Cell Broadcast: {pages} page(s) of 360",
    "es": "Caracteres: {n} · SMS: {seg} segmento(s) ({enc}) · Cell Broadcast: {pages} página(s) de 360",
}


def _load_alert(path: str) -> Alert:
    return Alert.from_json(Path(path).read_text(encoding="utf-8"))


def cmd_lint(args) -> int:
    alert = _load_alert(args.file)
    report = lint(alert)
    if args.json:
        print(json.dumps(report.to_dict(), ensure_ascii=False, indent=2))
        return 0 if report.is_complete() else 1
    lang = args.lang
    print(f"{SCORE_LABEL[lang]}: {report.score}/100 — {GRADE_LABEL[lang][report.grade]}")
    for finding in report.findings:
        mark = "OK  " if finding.ok else "FALTA"
        line = f"[{mark}] {finding.element}: {finding.points}/{finding.max_points}"
        print(line)
        if not finding.ok:
            print(f"       -> {finding.fix_in(lang)}")
    ch = report.channel
    print(CHANNEL_LABEL[lang].format(
        n=ch["characters"], seg=ch["sms"]["segments"], enc=ch["sms"]["encoding"],
        pages=ch["cell_broadcast"]["pages"]))
    return 0 if report.is_complete() else 1


def cmd_template(args) -> int:
    alert = get_template(args.hazard, args.lang)
    print(json.dumps(alert.to_dict(), ensure_ascii=False, indent=2))
    return 0


def cmd_cap(args) -> int:
    alert = _load_alert(args.file)
    xml = to_cap(alert, sent=args.sent)
    errors = validate_cap(xml)
    if errors:
        for err in errors:
            print(f"CAP error: {err}", file=sys.stderr)
        return 1
    if args.out:
        Path(args.out).write_text(xml, encoding="utf-8")
        print(f"CAP written to {args.out} (validation: OK)")
    else:
        print(xml)
    return 0


def cmd_corpus(args) -> int:
    path = args.file
    if not path:
        path = str(Path(__file__).resolve().parent.parent.parent / "examples" / "corpus.json")
    summary = score_corpus(load_corpus(path))
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    for row in summary["alerts"]:
        missing = ", ".join(row["missing"]) or "-"
        print(f"{row['id']}: {row['score']}/100 ({row['grade']}) missing: {missing}")
    print(f"Complete: {summary['complete']}/{summary['total']} = {summary['complete_pct']}%")
    print("Failures by element:", json.dumps(summary["element_failures"], ensure_ascii=False))
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="alerta-claro",
        description="Alert linter and template builder for civil-defence teams. Sends nothing.")
    parser.add_argument("--version", action="version", version=f"alerta-claro {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("lint", help="score a draft alert (JSON) and list plain-language fixes")
    p.add_argument("file")
    p.add_argument("--lang", choices=("pt", "en", "es"), default="pt")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_lint)

    p = sub.add_parser("template", help="print a template for a hazard as JSON")
    p.add_argument("hazard", choices=sorted(TEMPLATES))
    p.add_argument("--lang", choices=("pt", "en", "es"), default="pt")
    p.set_defaults(func=cmd_template)

    p = sub.add_parser("cap", help="export a draft alert (JSON) to CAP XML and validate it")
    p.add_argument("file")
    p.add_argument("-o", "--out")
    p.add_argument("--sent", default="", help="ISO 8601 sent timestamp (default: now, UTC)")
    p.set_defaults(func=cmd_cap)

    p = sub.add_parser("corpus", help="score a corpus of alerts and summarise failure modes")
    p.add_argument("file", nargs="?", default="")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_corpus)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
