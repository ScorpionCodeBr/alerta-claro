# Calibration Study — Scoring a Real Historical Alert Dataset

## What was scored

The **FEMA IPAWS Archived Alerts** dataset (OpenFEMA API v1, catalogued
at data.gov as "IPAWS Archived Alerts"): real CAP v1.2 messages sent
through the United States' Integrated Public Alert and Warning System,
publicly available from June 2012 to the present. The sample is every
record with `sent` in **2024-05-06T00:00Z to 2024-05-13T00:00Z**,
`status = Actual`, `msgType = Alert` — 581 records — minus test and
demo events (99), leaving **482 real alerts**, retrieved on 2027-01-01.
`tools/fetch_ipaws_sample.py` regenerates the sample from the public
API; `alerta-claro calibrate` re-scores it end-to-end.

The sample is tornado-heavy (342 of 482 are Tornado Warnings — that
week had a major US outbreak), which is stated here so nobody reads it
as a representative cross-section of all alerting.

## Field mapping (CAP → linter)

| Linter field | CAP source |
|---|---|
| source | `info/senderName` |
| hazard | `info/event`, keyword-mapped to the 6 hazards + `other` |
| headline | `info/headline` |
| location, location_detail | `info/area/areaDesc` |
| onset | `info/onset`, falling back to `info/effective` |
| expires | `info/expires` |
| action | `info/instruction` |
| consequences | `info/description` |
| certainty | `info/certainty`, lower-cased |

The CAP `sender` element is **never** used or stored: in IPAWS it is
usually a personal e-mail address. A message with no `senderName` is
scored as having no stated source. No e-mail address appears anywhere
in the bundled sample.

## Results

| Element | IPAWS sample (n=482) | PUCPR reference (n=73,701) |
|---|---|---|
| **Complete (score 100)** | **82.16%** | **1.83%** |
| Source | 99.59% | — (not published) |
| Hazard | 96.27% | 99% |
| Location (specific) | 100% | 5.9% |
| Onset | 94.61% | — (not published) |
| End time | 100% | 9% |
| Protective action | 88.38% | — (not published) |
| Consequences | 91.91% | 7.7% |
| Certainty | 100% | — (not published) |

Mean score of the sample: **94.9/100**. The reference is the PUCPR
study of Brazilian civil-defence SMS alerts, 2018–2023 (Fonseca &
Silva, *Progress in Disaster Science*, 2025): only the figures the
study published are compared; the linter's other elements have no
published counterpart and are reported for the sample only.

## What the comparison does and does not show

The gap is a **format gap, not an effort gap**. A CAP message cannot
be ingested by IPAWS without `expires`, `certainty` and an area —
the structure itself forces completeness, and the linter confirms it
(100%, 100%, 100%). A free-text SMS of at most 160 characters forces
nothing, and the Brazilian study measured the result: 1.83% complete.
The two elements where even structured CAP leaks are the two that are
free prose in both worlds: the protective action (missing in 11.62%
of CAP messages) and the consequences (missing in 8.09%).

Three caveats keep this honest:

1. **Location is an upper bound.** `areaDesc` is mapped to both the
   location and its detail, and CAP area text is often county-level.
   The linter's specificity heuristic cannot judge sub-municipal
   precision from `areaDesc` alone, so the sample's 100% is not
   comparable point-for-point with the study's human-coded 5.9%.
2. **Hazard runs the other way.** The sample scores 96.27% against
   the study's 99%: keyword mapping files events such as "Law
   Enforcement Warning" under `other`, which the linter only credits
   with a headline. That is a mapping artefact of this study, not
   evidence that US alerts hide their hazard.
3. **Different populations.** US CAP alerts of one week in 2024 vs
   Brazilian SMS of 2018–2023: different channels, countries, hazards
   and eras. The comparison calibrates expectations about what
   structure buys; it is not a league table of alerting authorities.

## Verdict on the weights

**The scoring weights stay exactly as published.** Nothing in this
study shows an element systematically over- or under-weighted: the
large deltas are explained by channel and format, the one negative
delta (hazard) is a documented mapping artefact, and the elements
that fail most in BOTH populations — action and consequences — are
already the ones a reader would want emphasised (action carries the
largest weight, 20). Changing weights on this evidence would be
fitting the ruler to the sample, not calibrating it.

And the standing limit still applies to every number above: **100
means complete, never correct** — this study checked that real alerts
*say* where, when and what to do, not that any forecast was right.
