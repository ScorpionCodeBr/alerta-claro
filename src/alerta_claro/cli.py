"""Command line: alerta-claro lint | template | cap | corpus | batch |
profile | calibrate.

  alerta-claro lint alerta.json [--lang pt|en|es] [--json]
  alerta-claro template flood [--lang pt|en|es]
  alerta-claro cap alerta.json [-o alerta.xml]
  alerta-claro corpus [corpus.json] [--json]
  alerta-claro batch season.json [-o report.html] [--lang pt|en|es] [--json]
  alerta-claro calibrate [ipaws-sample.json] [--json]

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
from .batch import load_archive, render_html_report, score_archive
from .calibration import load_sample, run_calibration
from .cap import to_cap, validate_cap
from .cap_profile import (profile_examples, sender_identifier,
                          validate_ibge_code, validate_sender_identifier)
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


BATCH_LABEL = {
    "pt": "Completos: {complete}/{total} = {pct}% · Nota média: {mean}",
    "en": "Complete: {complete}/{total} = {pct}% · Mean score: {mean}",
    "es": "Completos: {complete}/{total} = {pct}% · Nota media: {mean}",
}


def cmd_batch(args) -> int:
    try:
        summary = score_archive(load_archive(args.file))
    except (OSError, ValueError) as exc:
        print(f"batch error: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    if args.out:
        Path(args.out).write_text(
            render_html_report(summary, lang=args.lang), encoding="utf-8")
        print(f"HTML report written to {args.out}")
    overall = summary["overall"]
    for name, muni in summary["municipalities"].items():
        shown = name or "-"
        print(f"{shown}: " + BATCH_LABEL[args.lang].format(
            complete=muni["complete"], total=muni["total"],
            pct=muni["complete_pct"], mean=muni["mean_score"]))
    print("Overall: " + BATCH_LABEL[args.lang].format(
        complete=overall["complete"], total=overall["total"],
        pct=overall["complete_pct"], mean=overall["mean_score"]))
    return 0


CAL_LABEL = {
    "pt": "Completos: {complete}/{total} = {pct}% · Nota média: {mean}",
    "en": "Complete: {complete}/{total} = {pct}% · Mean score: {mean}",
    "es": "Completos: {complete}/{total} = {pct}% · Nota media: {mean}",
}
CAL_REF_LABEL = {
    "pt": "Referência PUCPR (SMS Brasil 2018–2023): completos {pct}%",
    "en": "PUCPR reference (Brazil SMS 2018–2023): complete {pct}%",
    "es": "Referencia PUCPR (SMS Brasil 2018–2023): completos {pct}%",
}


def cmd_calibrate(args) -> int:
    path = args.file
    if not path:
        path = str(Path(__file__).resolve().parent.parent.parent
                   / "examples" / "ipaws-2024-05-06.json")
    try:
        sample = load_sample(path)
        entries = sample["entries"] if isinstance(sample, dict) else sample
        summary = run_calibration(entries)
    except (OSError, ValueError, KeyError) as exc:
        print(f"calibrate error: {exc}", file=sys.stderr)
        return 1
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0
    print(CAL_LABEL[args.lang].format(
        complete=summary["complete"], total=summary["total"],
        pct=summary["complete_pct"], mean=summary["mean_score"]))
    for element, pct in summary["element_pass_pct"].items():
        print(f"{element}: {pct}%")
    print(CAL_REF_LABEL[args.lang].format(
        pct=summary["reference"]["complete_pct"]))
    print(summary["weights_verdict"])
    return 0


def cmd_profile(args) -> int:
    if args.municipality:
        if not args.uf:
            print("profile: --uf is required with --municipality", file=sys.stderr)
            return 1
        sender = sender_identifier(args.municipality, args.uf, args.body)
        print(sender)
        errors = validate_sender_identifier(sender)
        for err in errors:
            print(f"profile: {err}", file=sys.stderr)
        return 1 if errors else 0
    if args.check_ibge:
        errors = validate_ibge_code(args.check_ibge)
        for err in errors:
            print(f"profile: {err}", file=sys.stderr)
        if not errors:
            print(f"IBGE {args.check_ibge}: shape OK (check digit not verified)")
        return 1 if errors else 0
    examples = profile_examples()
    if args.json:
        print(json.dumps(examples, ensure_ascii=False, indent=2))
        return 0
    for ex in examples:
        print(f"{ex['hazard']}: sender={ex['sender']} "
              f"geocode IBGE={ex['geocode']['value']} "
              f"category={ex['category']} urgency={ex['urgency']} "
              f"severity={ex['severity']}")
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

    p = sub.add_parser("profile", help="Brazilian CAP profile: sender identifier and IBGE geocode conventions, with examples per hazard")
    p.add_argument("--json", action="store_true")
    p.add_argument("--municipality", default="", help="build the recommended sender identifier for this municipality")
    p.add_argument("--uf", default="", help="federation-unit sigla, e.g. SP (used with --municipality)")
    p.add_argument("--body", default="Defesa Civil", help="issuing body name (used with --municipality)")
    p.add_argument("--check-ibge", default="", help="check the shape of a 7-digit IBGE municipality code")
    p.set_defaults(func=cmd_profile)

    p = sub.add_parser("calibrate", help="score the documented IPAWS calibration sample end-to-end and compare with the published PUCPR figures")
    p.add_argument("file", nargs="?", default="")
    p.add_argument("--lang", choices=("pt", "en", "es"), default="pt")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_calibrate)

    p = sub.add_parser("batch", help="lint a whole season archive and emit an HTML season report per municipality")
    p.add_argument("file")
    p.add_argument("-o", "--out", help="write the HTML season report to this file")
    p.add_argument("--lang", choices=("pt", "en", "es"), default="pt")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_batch)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
