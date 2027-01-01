# Roadmap and ruler — Alerta Claro

The v1.0 ruler counts **only work achievable with code and documents**
("só nós e código"): no sub-milestone depends on hardware, on any organ or
company, on calendar time, or on adoption by anyone. Version stayed in the
0.1.x line until the ruler reached 17/17; it is now 1.0.0.

## Sub-milestones (17)

### A — Design and documents
- [x] A1. Technical note (evidence, Warning Response Model, limits) in PT/EN/ES
- [x] A2. Manifesto and READMEs in PT/EN/ES, with the open-implementation note

### B — Engine
- [x] B1. Alert model (structured fields) with JSON input/output
- [x] B2. Scoring engine: the 8 Warning Response Model elements, weights summing to 100, partial credit for weak elements
- [x] B3. Itemised fixes in plain language, in PT/EN/ES, for every failure mode
- [x] B4. Character-count awareness: SMS segments (GSM-7/UCS-2) and Cell Broadcast pages
- [x] B5. Template library: 6 hazards × 3 languages, every scored element pre-filled
- [x] B6. CAP v1.2 export (with IBGE geocode support; unparseable timestamps omitted, never exported broken)
- [x] B7. CAP structural validator (required elements, enumerations, ISO timestamps)
- [x] B8. Corpus of synthetic alerts mirroring the documented failure modes, with aggregate scoring report
- [x] B9. CLI: `lint`, `template`, `cap`, `corpus`, `batch` (lint exits 1 on an incomplete alert)

### C — Proof of work
- [x] C1. Synthetic examples (one complete alert, one typically bad alert, the 7-alert corpus), clearly labelled, fictional municipality
- [x] C2. Automated test suite: scoring rules, partial credit, trilingual fixes, channel counting, template completeness (18/18 = 100), CAP export validity and rejection of broken CAP, corpus catches every mirrored failure mode
- [x] C3. CI in GitHub Actions (tests + CLI smoke on the synthetic examples)
- [x] C4. Trilingual GitHub Pages site generated from the Markdown sources

### D — Depth (remaining)
- [x] D1. Batch mode: lint a whole season archive of alerts at once and emit an HTML season report per municipality (the "1.83% of your city" report)
- [x] D2. Brazilian CAP profile: documented sender-identifier conventions and IBGE geocode usage for municipal teams, with examples per hazard
- [x] D3. Calibration study: score a documented, publicly available historical alert dataset end-to-end and publish the methodology note comparing linter verdicts with the published completeness figures

## Current state

**17/17 sub-milestones = 100% of v1.0** (version 1.0.0). D3 landed
last: 482 real CAP alerts from FEMA's public IPAWS archive scored
end-to-end (82.16% complete vs the PUCPR study's published 1.83% for
Brazilian free-text SMS), methodology note in PT/EN/ES
(`docs/calibration.md`), and the documented verdict that the scoring
weights stay exactly as published. Sending alerts and integrating
with official systems are **not** on this roadmap at any version:
they are the official bodies' job, by design and by law.
