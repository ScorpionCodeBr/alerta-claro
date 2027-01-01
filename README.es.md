# Alerta Claro — Revisor de Alertas y Constructor de Plantillas para Defensa Civil

**Su alerta no dice dónde. No dice cuándo termina. No dice qué hacer.
Alerta Claro dice las tres cosas — antes de que el alerta salga.**

Alerta Claro es un revisor (linter) de alertas de emergencia: entra el
borrador, salen una nota de completitud (0–100) y una lista de
correcciones en lenguaje simple. Implementa el Warning Response Model
(Modelo de Respuesta a Alertas, de Mileti y Sorensen), trae una
biblioteca de plantillas para los principales riesgos brasileños —
inundación, deslizamiento, emergencia en presa, humo de incendios, ola
de calor extremo, tormenta fuerte — en portugués, inglés y español,
cuenta caracteres para SMS y Cell Broadcast, y exporta el borrador
listo a CAP (Protocolo Común de Alertas) en XML.

**No envía nada y no se integra con ningún sistema oficial.** Hace que
el alerta oficial sea comprensible *antes* de ser enviado.

> Las ideas, la arquitectura y los métodos aquí publicados son abiertos: **cualquier país,
> gobierno, órgano público o regulador, institución o empresa puede aplicarlos e
> implementarlos — en todo o en parte, en lo que corresponda a su competencia y a su
> ordenamiento jurídico — adaptándolos a su realidad, sin necesidad de autorización.**

Read in [English](README.md) · Leia em [Português](README.pt-BR.md)

## El problema

Brasil resolvió la *distribución* de las alertas — los programas de
SMS y el Cell Broadcast llegan al celular. Nadie resolvió el
*contenido*:

- Un estudio de la PUCPR sobre **73.701 alertas SMS de la defensa
  civil brasileña (2018–2023)**, divulgado en noviembre de 2026,
  encontró solo el **1,83%** de las alertas completas: solo el **5,9%**
  decía un lugar específico y solo el **9%** tenía hora de fin.
- Las inundaciones de mayo de 2024 en Rio Grande do Sul alcanzaron
  **478 municipios** y mataron a **183 personas** (balance oficial del
  Estado, 2024).

Un aviso que no dice *dónde exactamente, hasta cuándo, y qué hacer*
falla dos veces: quien está fuera de la zona de riesgo aprende a
ignorar las alertas, y quien está dentro no hace nada — nada le dijo
que era sobre su calle.

## Qué hace Alerta Claro

1. **Puntúa** el borrador en los 8 elementos del Warning Response
   Model — fuente, peligro, lugar, inicio, fin, acción de protección,
   consecuencias, certeza — con pesos que suman 100 y crédito parcial
   para elementos débiles (lugar solo con el municipio: la mitad;
   «esté atento»: un cuarto).
2. **Lista las correcciones en lenguaje simple**, en PT/EN/ES: no
   «especificidad de lugar deficiente», sino *«su alerta no dice
   DÓNDE — diga el barrio, el río, la carretera».*
3. **Ofrece plantillas** para 6 riesgos × 3 idiomas con todos los
   elementos pre-rellenados y espacios entre corchetes. Una plantilla
   rellenada obtiene 100 por construcción (los tests lo prueban,
   18/18).
4. **Cuenta caracteres** para el canal: segmentos de SMS (GSM-7 y
   UCS-2) y páginas de Cell Broadcast de 360 caracteres.
5. **Exporta a CAP v1.2 XML** y valida estructuralmente la
   exportación, listo para entregar al sistema oficial que el equipo
   ya usa.
6. **Revisa una temporada entera por lote**: entra un JSON de archivo,
   sale un informe HTML de la temporada por municipio — «solo el X%
   de su ciudad estaba completo», fallos por elemento, notas por
   peligro.
7. **Documenta un perfil CAP brasileño**: convención recomendada de
   identificador de remitente estable y uso del geocódigo IBGE, con un
   ejemplo sintético por peligro (`docs/cap-profile.es.md`,
   `alerta-claro profile`). Una recomendación, no una norma oficial.
8. **Está calibrado con alertas reales**: el revisor puntuó 482
   alertas CAP históricos reales del archivo público IPAWS de FEMA,
   de punta a punta — 82,16% completas, contra el 1,83% del estudio
   de la PUCPR para SMS brasileños de texto libre — y la nota de
   metodología publicada (`docs/calibration.es.md`,
   `alerta-claro calibrate`) explica por qué los pesos de puntuación
   quedan exactamente como están publicados.

## Inicio rápido

```bash
pip install -e .            # o use solo PYTHONPATH=src

alerta-claro lint examples/alerta-ruim.json        # nota + correcciones (sale 1)
alerta-claro lint examples/alerta-completo.json    # 100/100 (sale 0)
alerta-claro template flood --lang pt              # una plantilla de inundación (JSON)
alerta-claro cap examples/alerta-completo.json -o alerta.xml
alerta-claro corpus                                # puntúa el corpus de modos de fallo
alerta-claro batch examples/season-archive.json -o temporada.html  # informe de la temporada
alerta-claro calibrate                             # puntúa 482 alertas IPAWS reales vs el estudio
```

Un alerta es un objeto JSON pequeño — fuente, peligro, título, lugar,
detalle del lugar, inicio, fin, consecuencias, acción, certeza. Vea
`examples/` para un alerta completo, uno típicamente malo y el corpus.

## El corpus

`examples/corpus.json` guarda siete alertas **sintéticas** que
reflejan los modos de fallo medidos por el estudio de la PUCPR, más un
alerta completa. El revisor detecta todos los modos reflejados; solo
el alerta completa obtiene 100. El corpus refleja el cuadro cualitativo
del estudio — no reproduce sus estadísticas, y el municipio de los
ejemplos es ficticio.

## Límites honestos

- **No envía nada.** Enviar sigue siendo el trabajo y la
  responsabilidad legal del organismo oficial.
- **100 significa completo, no correcto.** El revisor comprueba si el
  alerta *dice* dónde, cuándo y qué hacer — no si el pronóstico es
  correcto o si el refugio citado está abierto.
- **El lenguaje simple es necesario, no suficiente.** La radio, el
  coche con altavoz y el aviso puerta a puerta siguen siendo
  insustituibles. La herramienta mejora el texto que alimenta todos
  los canales; no sustituye a ninguno.

Diseño completo, evidencias y límites: [docs/design.es.md](docs/design.es.md).
Hoja de ruta y regla: [docs/ROADMAP.md](docs/ROADMAP.md).

## Para quién es

Equipos municipales de defensa civil sin personal de comunicación —
el coordinador que es también el conductor, la secretaria y la oficina
de prensa. Si una corrección no puede ser entendida por ese lector, la
corrección es la que está mal, no el lector.

## Licencia

AGPLv3. No se reivindica autoría sobre las ideas, que están abiertas
para implementación por cualquiera, como se declara arriba.
