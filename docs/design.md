# Alerta Claro — Technical Note: Design, Evidence and Limits

## 1. Purpose

Alerta Claro is an **alert linter and template builder** for civil-defence
teams — above all for the municipal teams that have no communications
staff. A draft alert goes in; a completeness score and a list of
plain-language fixes come out ("your alert does not say WHERE", "no end
time", "no protective action"). A template library covers the main
Brazilian hazards, and a finished draft can be exported to CAP, the
Common Alerting Protocol.

**Alerta Claro sends nothing and integrates with no official system.** It
makes the official alert understandable *before* it is sent.

## 2. The evidence: distribution was fixed, content was not

Brazil learned to *deliver* alerts: SMS programmes and, more recently,
Cell Broadcast put a message on the phone in the affected area. What
nobody fixed is what the message *says*.

- A study by PUCPR researchers of **73,701 Brazilian civil-defence SMS
  alerts sent between 2018 and 2023** (reported in the press in November
  2026) found that only **1.83% of the alerts were complete**. Only
  **5.9%** named a specific location, and only **9%** had an end time.
  Most alerts left the resident unable to answer the basic questions:
  *where exactly, until when, and what should I do?*
- The May 2024 floods in Rio Grande do Sul hit **478 municipalities**
  and killed **183 people** (official state balance, 2024) — the largest
  climate disaster in Brazilian history, and a permanent reminder that
  the minutes in which a warning is understood are the minutes that
  decide who gets out.

An incomplete alert is not a neutral failure. A warning that does not
say where produces two errors at once: people outside the risk area
panic or learn to ignore alerts, and people inside it do nothing
because nothing told them it was about *their* street.

## 3. The model: Warning Response Model

The scoring engine implements the elements of the **Warning Response
Model** (Mileti & Sorensen), the most replicated framework in warning
science: people move through hearing, understanding, believing,
personalising ("this is about me"), deciding and acting. An alert
supports that chain when it contains, explicitly:

| Element | Weight | Question it answers |
|---|---|---|
| Source | 12 | Who is speaking? |
| Hazard | 12 | What is the danger? |
| Location | 16 | Where — which neighbourhood, river, road? |
| Start (onset) | 10 | When does it start? |
| End (expiry) | 10 | When does it end — when can I go back? |
| Protective action | 20 | What exactly should I do? |
| Consequences | 12 | What can happen if I do nothing? |
| Certainty | 8 | How sure is this — happening, likely, possible? |

Weights sum to 100. Partial credit exists where the science supports it:
a city-only location earns half the location points; a vague action
("stay alert") earns a quarter of the action points; a generic signature
("authorities") earns half the source points. Every missing or weak
element produces one fix, written in plain language, in Portuguese,
English and Spanish.

The linter also counts characters: it composes the message a resident
would receive and reports SMS segments (GSM-7: 160/153 characters;
UCS-2: 70/67) and Cell Broadcast pages (360 characters per page), so a
team sees the cost of every extra sentence *before* sending.

## 4. Templates

Six hazards, three languages, every scored element pre-filled with
bracketed placeholders: **flood, landslide, dam emergency, wildfire
smoke, extreme heat, severe storm**. A filled template scores 100 by
construction — the test suite verifies this for all 18 combinations.
The templates encode protective actions a lay reader can execute
("leave home and go to the Municipal School; do not cross flooded
streets; take documents, medication and your phone"), not bureaucratic
language.

## 5. CAP export

A finished draft exports to **CAP v1.2 XML** (OASIS standard), the
format used by alerting systems worldwide: identifier, sender, sent,
status, scope, and an info block with category, event, urgency,
severity, certainty, onset, expires, instruction and area (with an
optional IBGE geocode). The exporter omits — never exports broken —
timestamps it cannot parse as ISO 8601. A structural validator checks
any CAP document against the required elements and enumerations; the
test suite validates every export and rejects deliberately broken
documents.

## 6. The corpus test

`examples/corpus.json` holds seven **synthetic** alerts, each written to
mirror one failure mode the PUCPR study measured (city-only location,
no end time, no protective action, unsigned, near-empty) plus one
complete alert. The linter catches every mirrored mode, and only the
complete alert scores 100 (1 of 7). The corpus is a mirror of the
study's *qualitative* picture, not a reproduction of its statistics —
the alerts are fictional and the municipality in the examples
(Santa Aurora do Vale) does not exist.

## 7. Honest limits

- **It sends nothing.** No SMS, no Cell Broadcast, no siren. Sending
  remains the job — and the legal responsibility — of the official body.
- **It integrates with no official system.** The CAP file is a hand-off
  artefact; each state/municipal system ingests it (or not) by its own
  rules.
- **A score of 100 means complete, not correct.** The linter checks
  that the alert *says* where, when and what to do. It cannot check
  that the forecast is right, that the river gauge was read correctly,
  or that the support point named in the action is actually open. That
  judgement stays with the team that signs the alert.
- **Plain language is necessary, not sufficient.** Radio, loudspeaker
  cars, community leaders and door-to-door warning remain irreplaceable
  where phones, signal or literacy fail. Alerta Claro improves the text
  that feeds all of those channels; it replaces none of them.
- **The study numbers are cited, not re-measured.** The 1.83% / 5.9% /
  9% figures come from the PUCPR study as reported in November 2026;
  the Rio Grande do Sul figures are the official 2024 balance. If the
  primary sources are revised, this note must be revised with them.

## 8. Batch season reports

`alerta-claro batch season.json -o report.html` lints a whole season
archive at once: one JSON file holding many alerts, grouped per
municipality, and emits a standalone HTML season report — total
alerts, how many were complete ("only X% of your city"), mean and
median score, failures by element, scores by hazard, and the
itemised per-alert table. The report needs no external assets, works
offline, escapes every value, and is generated in Portuguese, English
or Spanish (`--lang`). A bare corpus-style list is also accepted;
entries may carry their own municipality, falling back to the
archive-level municipality and then to the alert's location. The
bundled example (`examples/season-archive.json`) is **synthetic**:
fictional alerts for the fictional municipality of Santa Aurora do
Vale — the local mirror of the study's 1.83% headline, not real data
from any body. The same honest limits apply: 100 means complete,
never correct, and the tool still sends nothing.

## 9. Brazilian CAP profile

`docs/cap-profile.md` documents the recommended Brazilian profile:
a stable sender identifier (`br.<uf>.<municipality-slug>.<body-slug>`,
never a person, a phone number or a generic word) and IBGE geocode
usage (`valueName` `IBGE`, the municipality's real 7-digit code;
the checker validates the shape only, never the check digit).
`alerta-claro profile` prints one synthetic example per hazard —
fictional municipality, placeholder code `0000000`, which fails the
profile check on purpose — and builds/checks identifiers and codes.
The profile is a recommendation, not an official standard: the
official system a team already uses wins where they differ, and the
tool still sends nothing.

## 10. Calibration study

`docs/calibration.md` reports the calibration study: the linter
scored, end-to-end, a documented and publicly available historical
dataset — 482 real CAP alerts from FEMA's IPAWS archive (United
States, week of 2024-05-06, tests and demos excluded, retrieved
2027-01-01; `tools/fetch_ipaws_sample.py` regenerates the sample and
`alerta-claro calibrate` re-scores it). 82.16% of the structured CAP
alerts were complete, against the 1.83% the PUCPR study published for
Brazilian free-text SMS — a format gap, not an effort gap, with the
documented caveats (county-level area text makes the location figure
an upper bound; the hazard mapping artefact runs the other way). The
study's verdict: **the scoring weights stay exactly as published** —
no element is systematically over- or under-weighted once channel,
format and mapping are accounted for. Sender e-mail addresses from
the raw CAP are never stored. And 100 still means complete, never
correct.

## 11. Who it is for

The municipal civil-defence coordinator who is also the driver, the
secretary and the press office. The tool assumes no training: if a fix
cannot be understood by that reader, the fix is wrong, not the reader.
