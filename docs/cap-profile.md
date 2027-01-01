# Brazilian CAP profile — sender and IBGE geocode (D2)

This profile is a **convention recommended by this project** for
municipal teams — it is **not an official standard** and Alerta Claro
integrates with no official system. It answers the two questions a team
meets on its first CAP export.

## 1. The sender identifier (`<sender>`)

CAP requires a stable identifier for the issuing body. The recommended
convention is a dotted, lower-case, ASCII-only identifier:

```
br.<uf>.<municipality-slug>.<body-slug>
```

Example (fictional municipality): `br.xx.santa-aurora-do-vale.defesa-civil`.

Rules:

- **Stable:** the same identifier on every alert from the body, so
  receiving systems and archives can group by issuer.
- **Never** a person's name, a phone number or a generic word such as
  "authorities" — the linter already flags a generic signature in the
  score, and the profile does the same for the identifier.
- The UF is the team's real sigla; the example's `xx` exists only
  because the example municipality is fictional.
- Build and check it with `alerta-claro profile --municipality "Name" --uf UF`.

## 2. The IBGE geocode (`<area><geocode>`)

- `valueName` is always `IBGE`; `value` is the municipality's 7-digit
  code (2-digit federation-unit prefix + 4-digit municipality + 1 check
  digit), copied from the IBGE municipality table.
- The profile checker (`alerta-claro profile --check-ibge 3550308`)
  validates the **shape only** (7 digits, known UF prefix). It does
  **not** verify the check digit or that the code belongs to the team's
  municipality — that check is the team's, against the IBGE table.
- The examples' `0000000` code is a **fictional placeholder**: it fails
  the profile check on purpose. Never export a placeholder as if it
  were a real code; when in doubt, omit the geocode.
- An alert may have more than one area; repeat the `<area>` block per
  affected municipality, each with its own geocode.

## 3. Examples per hazard (synthetic, fictional municipality)

| Hazard | category | urgency | severity | sender | geocode |
|---|---|---|---|---|---|
| flood | Met | Expected | Severe | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (placeholder) |
| landslide | Geo | Expected | Severe | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (placeholder) |
| dam | Geo | Immediate | Extreme | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (placeholder) |
| wildfire_smoke | Fire | Expected | Moderate | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (placeholder) |
| extreme_heat | Health | Expected | Severe | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (placeholder) |
| storm | Met | Expected | Severe | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (placeholder) |

`alerta-claro profile [--json]` prints this table from the code, so the
document and the tool can never drift apart.

## 4. Honest limits

- A **recommended** profile, not an official one: the official system
  the team already uses may require another convention — its rules win.
- The profile sends nothing and integrates with nothing; it only
  organises the hand-off file.
- A correct geocode does not make an alert correct: 100 still means
  **complete, never correct**.
