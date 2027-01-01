# Perfil CAP brasileño — remitente y geocódigo IBGE (D2)

Este perfil es una **convención recomendada por este proyecto** para
equipos municipales — **no es una norma oficial** y Alerta Claro no se
integra con ningún sistema oficial. Responde a las dos preguntas que el
equipo encuentra en su primera exportación CAP.

## 1. El identificador del remitente (`<sender>`)

CAP exige un identificador estable del organismo emisor. La convención
recomendada es un identificador con puntos, minúsculas y solo ASCII:

```
br.<uf>.<slug-del-municipio>.<slug-del-organismo>
```

Ejemplo (municipio ficticio): `br.xx.santa-aurora-do-vale.defesa-civil`.

Reglas:

- **Estable:** el mismo identificador en todas las alertas del
  organismo, para que sistemas receptores y archivos agrupen por emisor.
- **Nunca** un nombre de persona, un número de teléfono ni una palabra
  genérica como «autoridades» — el revisor ya marca la firma genérica
  en la nota, y el perfil hace lo mismo con el identificador.
- La UF es la sigla real del equipo; la `xx` del ejemplo solo existe
  porque el municipio de ejemplo es ficticio.
- Genérelo y compruébelo con `alerta-claro profile --municipality "Nombre" --uf UF`.

## 2. El geocódigo IBGE (`<area><geocode>`)

- `valueName` es siempre `IBGE`; `value` es el código de 7 dígitos del
  municipio (2 dígitos de la unidad federativa + 4 del municipio + 1
  dígito verificador), copiado de la tabla de municipios del IBGE.
- El comprobador del perfil (`alerta-claro profile --check-ibge 3550308`)
  comprueba solo el **formato** (7 dígitos, prefijo de UF conocido).
  **No** comprueba el dígito verificador ni que el código sea del
  municipio del equipo — esa comprobación es del equipo, en la tabla
  del IBGE.
- El código `0000000` de los ejemplos es un **marcador ficticio**:
  reprueba a propósito en la comprobación del perfil. Nunca exporte un
  marcador como si fuera un código real; ante la duda, omita el
  geocódigo.
- Una alerta puede tener más de un área; repita el bloque `<area>` por
  municipio afectado, cada uno con su geocódigo.

## 3. Ejemplos por peligro (sintéticos, municipio ficticio)

| Peligro | category | urgency | severity | sender | geocode |
|---|---|---|---|---|---|
| flood | Met | Expected | Severe | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (marcador) |
| landslide | Geo | Expected | Severe | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (marcador) |
| dam | Geo | Immediate | Extreme | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (marcador) |
| wildfire_smoke | Fire | Expected | Moderate | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (marcador) |
| extreme_heat | Health | Expected | Severe | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (marcador) |
| storm | Met | Expected | Severe | br.xx.santa-aurora-do-vale.defesa-civil | IBGE 0000000 (marcador) |

`alerta-claro profile [--json]` imprime esta tabla desde el código,
para que documento y herramienta nunca diverjan.

## 4. Límites honestos

- Perfil **recomendado**, no oficial: el sistema oficial que el equipo
  ya usa puede exigir otra convención — vale la suya.
- El perfil no envía nada y no se integra con nada; solo organiza el
  archivo de traspaso.
- Un geocódigo correcto no hace correcta la alerta: 100 sigue
  significando **completo, nunca correcto**.
