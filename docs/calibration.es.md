# Estudio de Calibración — Puntuando un Dataset Real e Histórico de Alertas

## Qué se puntuó

El dataset **FEMA IPAWS Archived Alerts** (OpenFEMA API v1, catalogado
en data.gov como "IPAWS Archived Alerts"): mensajes CAP v1.2 reales
enviados por el Integrated Public Alert and Warning System de los
Estados Unidos, disponible públicamente desde junio de 2012 hasta hoy.
La muestra es todo registro con `sent` entre **2024-05-06T00:00Z y
2024-05-13T00:00Z**, `status = Actual`, `msgType = Alert` — 581
registros — menos los eventos de prueba y demostración (99), quedando
**482 alertas reales**, recogidos el 2027-01-01. El script
`tools/fetch_ipaws_sample.py` regenera la muestra desde la API
pública; `alerta-claro calibrate` la puntúa de nuevo, de punta a punta.

La muestra está concentrada en tornados (342 de 482 son Tornado
Warnings — esa semana hubo un gran brote en EE. UU.), lo que se
declara aquí para que nadie la lea como un retrato representativo de
todas las alertas.

## Mapeo de campos (CAP → revisor)

| Campo del revisor | Origen en el CAP |
|---|---|
| fuente | `info/senderName` |
| peligro | `info/event`, mapeado por palabra clave a los 6 peligros + `other` |
| titular | `info/headline` |
| lugar, detalle del lugar | `info/area/areaDesc` |
| inicio | `info/onset`, con repliegue a `info/effective` |
| fin | `info/expires` |
| acción | `info/instruction` |
| consecuencias | `info/description` |
| certeza | `info/certainty`, en minúsculas |

El elemento `sender` del CAP **nunca** se usa ni se guarda: en IPAWS
suele ser un correo electrónico personal. Un mensaje sin `senderName`
se puntúa como sin fuente declarada. Ninguna dirección de correo
aparece en la muestra archivada.

## Resultados

| Elemento | Muestra IPAWS (n=482) | Referencia PUCPR (n=73.701) |
|---|---|---|
| **Completas (nota 100)** | **82,16%** | **1,83%** |
| Fuente | 99,59% | — (no publicado) |
| Peligro | 96,27% | 99% |
| Lugar (específico) | 100% | 5,9% |
| Inicio | 94,61% | — (no publicado) |
| Hora de fin | 100% | 9% |
| Acción protectora | 88,38% | — (no publicado) |
| Consecuencias | 91,91% | 7,7% |
| Certeza | 100% | — (no publicado) |

Nota media de la muestra: **94,9/100**. La referencia es el estudio de
la PUCPR sobre alertas SMS de la defensa civil brasileña, 2018–2023
(Fonseca & Silva, *Progress in Disaster Science*, 2025): solo se
comparan las cifras que el estudio publicó; los demás elementos del
revisor no tienen contrapartida publicada y se informan solo para la
muestra.

## Qué muestra la comparación — y qué no

La distancia es de **formato, no de esfuerzo**. Un mensaje CAP no es
aceptado por IPAWS sin `expires`, `certainty` y un área — la propia
estructura fuerza la completitud, y el revisor lo confirma (100%,
100%, 100%). Un SMS de texto libre con máximo 160 caracteres no fuerza
nada, y el estudio brasileño midió el resultado: 1,83% completas. Los
dos elementos que se escapan incluso en el CAP estructurado son los
dos que son prosa libre en ambos mundos: la acción protectora
(ausente en el 11,62% de los mensajes CAP) y las consecuencias
(ausentes en el 8,09%).

Tres salvedades mantienen la honestidad:

1. **El lugar es un techo, no un piso.** El `areaDesc` se mapea al
   lugar y a su detalle, y el texto de área del CAP suele ser a nivel
   de condado. La heurística de especificidad del revisor no puede
   juzgar precisión submunicipal solo con el `areaDesc`; el 100% de
   la muestra no es comparable punto por punto con el 5,9% codificado
   por humanos en el estudio.
2. **El peligro va al revés.** La muestra marca 96,27% contra el 99%
   del estudio: el mapeo por palabras clave archiva eventos como "Law
   Enforcement Warning" en `other`, que el revisor solo acredita con
   titular. Es un artefacto de mapeo de este estudio, no evidencia de
   que las alertas estadounidenses escondan el peligro.
3. **Poblaciones diferentes.** Alertas CAP de EE. UU. de una semana de
   2024 contra SMS brasileños de 2018–2023: canales, países, peligros
   y épocas diferentes. La comparación calibra expectativas sobre lo
   que la estructura compra; no es un ranking de autoridades de alerta.

## Veredicto sobre los pesos

**Los pesos de puntuación quedan exactamente como están publicados.**
Nada en este estudio muestra un elemento sistemáticamente sobre o
infraponderado: las grandes diferencias se explican por canal y
formato, la única diferencia negativa (peligro) es un artefacto de
mapeo documentado, y los elementos que más fallan en AMBAS
poblaciones — acción y consecuencias — ya son los que un lector
querría ver enfatizados (la acción lleva el mayor peso, 20). Cambiar
los pesos con esta evidencia sería ajustar la regla a la muestra, no
calibrarla.

Y el límite de siempre vale para todas las cifras anteriores: **100
significa completa, nunca correcta** — este estudio verificó que las
alertas reales *dicen* dónde, cuándo y qué hacer, no que alguna
previsión fuera acertada.
