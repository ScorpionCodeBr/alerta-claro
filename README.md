# Alerta Claro — Alert Linter and Template Builder for Civil Defence

**Your alert does not say where. It does not say when it ends. It does
not say what to do. Alerta Claro says all three — before the alert goes
out.**

Alerta Claro is a linter for emergency alerts: a draft goes in, a
completeness score (0–100) and a list of plain-language fixes come out.
It implements the Warning Response Model (Mileti & Sorensen), ships a
template library for the main Brazilian hazards — flood, landslide,
dam emergency, wildfire smoke, extreme heat, severe storm — in
Portuguese, English and Spanish, counts characters for SMS and Cell
Broadcast, and exports the finished draft to CAP (Common Alerting
Protocol) XML.

**It sends nothing and integrates with no official system.** It makes
the official alert understandable *before* it is sent.

> The ideas, architecture and methods published here are open: **any country,
> government, public body or regulator, institution or company may apply and
> implement them — in whole or in part, as applicable to its competence and
> legal order — adapting them to its own reality, without any need for
> authorization.**

Leia em [Português](README.pt-BR.md) · Leer en [Español](README.es.md)

## The problem

Brazil fixed alert *distribution* — SMS programmes and Cell Broadcast
reach the phone. Nobody fixed alert *content*:

- A PUCPR study of **73,701 Brazilian civil-defence SMS alerts
  (2018–2023)**, reported in November 2026, found only **1.83%** of
  alerts complete: only **5.9%** named a specific location and only
  **9%** had an end time.
- The May 2024 Rio Grande do Sul floods hit **478 municipalities** and
  killed **183 people** (official state balance, 2024).

A warning that does not say *where exactly, until when, and what to
do* fails twice: people outside the risk area learn to ignore alerts,
and people inside it do nothing — nothing told them it was about their
street.

## What Alerta Claro does

1. **Scores** a draft alert on the 8 Warning Response Model elements —
   source, hazard, location, start, end, protective action,
   consequences, certainty — with weights summing to 100 and partial
   credit for weak elements (city-only location: half; "stay alert":
   a quarter).
2. **Itemises the fixes in plain language**, in PT/EN/ES: not
   "location specificity deficient" but *"your alert does not say
   WHERE — name the neighbourhood, the river, the road."*
3. **Provides templates** for 6 hazards × 3 languages with every
   element pre-filled and bracketed placeholders. A filled template
   scores 100 by construction (the tests prove it, 18/18).
4. **Counts characters** for the channel: SMS segments (GSM-7 and
   UCS-2) and Cell Broadcast pages of 360 characters.
5. **Exports to CAP v1.2 XML** and structurally validates the export,
   ready to hand to whatever official system the team already uses.
6. **Lints a whole season in batch**: one archive JSON in, a standalone
   HTML season report per municipality out — "only X% of your city
   were complete", failures by element, scores by hazard.
7. **Documents a Brazilian CAP profile**: a recommended stable sender
   identifier convention and IBGE geocode usage, with one synthetic
   example per hazard (`docs/cap-profile.md`, `alerta-claro profile`).
   A recommendation, not an official standard.
8. **Is calibrated on real alerts**: the linter scored 482 real
   historical CAP alerts from FEMA's public IPAWS archive end-to-end —
   82.16% complete, against the PUCPR study's 1.83% for Brazilian
   free-text SMS — and the published methodology note
   (`docs/calibration.md`, `alerta-claro calibrate`) explains why the
   scoring weights stay exactly as published.

## Quick start

```bash
pip install -e .            # or just use PYTHONPATH=src

alerta-claro lint examples/alerta-ruim.json        # score + fixes (exit 1)
alerta-claro lint examples/alerta-completo.json    # 100/100 (exit 0)
alerta-claro template flood --lang pt              # a flood template (JSON)
alerta-claro cap examples/alerta-completo.json -o alerta.xml
alerta-claro corpus                                # score the failure-mode corpus
alerta-claro batch examples/season-archive.json -o season.html   # season report
alerta-claro calibrate                             # score 482 real IPAWS alerts vs the study
```

An alert is a small JSON object — source, hazard, headline, location,
location detail, onset, expires, consequences, action, certainty. See
`examples/` for a complete alert, a typically bad one, and the corpus.

## The corpus

`examples/corpus.json` holds seven **synthetic** alerts mirroring the
failure modes the PUCPR study measured, plus one complete alert. The
linter catches every mirrored mode; only the complete alert scores 100.
The corpus mirrors the study's qualitative picture — it does not
reproduce its statistics, and the example municipality is fictional.

## Honest limits

- **Sends nothing.** Sending remains the official body's job and legal
  responsibility.
- **100 means complete, not correct.** The linter checks that the
  alert *says* where, when and what to do — not that the forecast is
  right or that the named shelter is open.
- **Plain language is necessary, not sufficient.** Radio, loudspeaker
  cars and door-to-door warning remain irreplaceable. This tool
  improves the text that feeds every channel; it replaces none.

Full design, evidence and limits: [docs/design.md](docs/design.md).
Roadmap and ruler: [docs/ROADMAP.md](docs/ROADMAP.md).

## Who it is for

Municipal civil-defence teams with no communications staff — the
coordinator who is also the driver, the secretary and the press
office. If a fix cannot be understood by that reader, the fix is
wrong, not the reader.

## License

AGPLv3. No authorship is claimed over the ideas, which are open for
implementation by anyone, as stated above.
