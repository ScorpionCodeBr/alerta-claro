# Alerta Claro — Nota Técnica: Diseño, Evidencias y Límites

## 1. Propósito

Alerta Claro es un **revisor de alertas (linter) y constructor de
plantillas** para equipos de defensa civil — sobre todo para los
equipos municipales que no tienen personal de comunicación. Entra el
borrador de un alerta; salen una nota de completitud y una lista de
correcciones en lenguaje simple («su alerta no dice DÓNDE», «sin hora
de fin», «sin acción de protección»). Una biblioteca de plantillas
cubre los principales riesgos brasileños, y el borrador listo puede
exportarse a CAP, el Protocolo Común de Alertas.

**Alerta Claro no envía nada y no se integra con ningún sistema
oficial.** Hace que el alerta oficial sea comprensible *antes* de ser
enviado.

## 2. La evidencia: la distribución se resolvió, el contenido no

Brasil aprendió a *entregar* alertas: los programas de SMS y, más
recientemente, el Cell Broadcast ponen el mensaje en el celular de
quien está en la zona afectada. Lo que nadie resolvió es lo que el
mensaje *dice*.

- Un estudio de investigadores de la PUCPR sobre **73.701 alertas SMS
  de la defensa civil brasileña enviados entre 2018 y 2023** (divulgado
  en la prensa en noviembre de 2026) constató que solo el **1,83% de
  las alertas era completo**. Solo el **5,9%** decía un lugar
  específico, y solo el **9%** tenía hora de fin. La mayoría de las
  alertas dejaba al residente sin respuesta para las preguntas básicas:
  *¿dónde exactamente, hasta cuándo, y qué debo hacer?*
- Las inundaciones de mayo de 2024 en Rio Grande do Sul alcanzaron
  **478 municipios** y mataron a **183 personas** (balance oficial del
  Estado, 2024) — el mayor desastre climático de la historia brasileña,
  y un recordatorio permanente de que los minutos en que un alerta se
  entiende son los minutos que deciden quién logra salir.

Un alerta incompleto no es un fallo neutro. Un aviso que no dice dónde
produce dos errores a la vez: quien está fuera de la zona de riesgo
entra en pánico o aprende a ignorar las alertas, y quien está dentro no
hace nada porque nada le dijo que era sobre *su* calle.

## 3. El modelo: Warning Response Model

El motor de puntuación implementa los elementos del **Warning Response
Model** (Modelo de Respuesta a Alertas, de Mileti y Sorensen), el
marco más replicado de la ciencia de alertas: la persona pasa por oír,
entender, creer, personalizar («es conmigo»), decidir y actuar. Un
alerta sostiene esa cadena cuando contiene, explícitamente:

| Elemento | Peso | Pregunta que responde |
|---|---|---|
| Fuente | 12 | ¿Quién está hablando? |
| Peligro | 12 | ¿Cuál es el peligro? |
| Lugar | 16 | ¿Dónde — qué barrio, río, carretera? |
| Inicio | 10 | ¿Cuándo empieza? |
| Fin | 10 | ¿Cuándo termina — cuándo puedo volver? |
| Acción de protección | 20 | ¿Qué debo hacer exactamente? |
| Consecuencias | 12 | ¿Qué puede pasar si no hago nada? |
| Certeza | 8 | ¿Qué tan seguro es — ocurriendo, probable, posible? |

Los pesos suman 100. Hay crédito parcial donde la ciencia lo sostiene:
un lugar solo con el municipio vale la mitad de los puntos de lugar;
una acción vaga («esté atento») vale un cuarto de los puntos de acción;
una firma genérica («autoridades») vale la mitad de los puntos de
fuente. Cada elemento ausente o débil produce una corrección, escrita
en lenguaje simple, en portugués, inglés y español.

El revisor también cuenta caracteres: compone el mensaje que el
residente recibiría e informa los segmentos de SMS (GSM-7: 160/153
caracteres; UCS-2: 70/67) y las páginas de Cell Broadcast (360
caracteres por página), para que el equipo vea el costo de cada frase
extra *antes* de enviar.

## 4. Plantillas

Seis riesgos, tres idiomas, todos los elementos puntuados
pre-rellenados con espacios entre corchetes: **inundación,
deslizamiento, emergencia en presa, humo de incendios, ola de calor
extremo, tormenta fuerte**. Una plantilla rellenada obtiene 100 por
construcción — la suite de tests lo verifica en las 18 combinaciones.
Las plantillas traen acciones de protección que un lector no
especialista puede ejecutar («salga de casa y vaya a la Escuela
Municipal; no cruce calles inundadas; lleve documentos, medicamentos
y el celular»), no lenguaje burocrático.

## 5. Exportación CAP

El borrador listo se exporta a **CAP v1.2 XML** (estándar OASIS), el
formato usado por los sistemas de alerta en todo el mundo:
identificador, emisor, envío, estado, alcance y un bloque de
información con categoría, evento, urgencia, severidad, certeza,
inicio, fin, instrucción y área (con geocódigo IBGE opcional). El
exportador omite — nunca exporta roto — las marcas de tiempo que no
pueda interpretar como ISO 8601. Un validador estructural comprueba
cualquier documento CAP contra los elementos obligatorios y las
enumeraciones; la suite de tests valida todas las exportaciones y
rechaza documentos deliberadamente rotos.

## 6. El test de corpus

`examples/corpus.json` guarda siete alertas **sintéticas**, cada una
escrita para reflejar un modo de fallo medido por el estudio de la
PUCPR (lugar solo con el municipio, sin hora de fin, sin acción de
protección, sin firma, casi vacía) más un alerta completa. El revisor
detecta todos los modos reflejados, y solo el alerta completa obtiene
100 (1 de 7). El corpus es un espejo del cuadro *cualitativo* del
estudio, no una reproducción de sus estadísticas — las alertas son
ficticias y el municipio de los ejemplos (Santa Aurora do Vale) no
existe.

## 7. Límites honestos

- **No envía nada.** Nada de SMS, Cell Broadcast o sirenas. Enviar
  sigue siendo el trabajo — y la responsabilidad legal — del organismo
  oficial.
- **No se integra con ningún sistema oficial.** El archivo CAP es un
  artefacto de traspaso; cada sistema estatal/municipal lo ingiere (o
  no) según sus propias reglas.
- **Una nota de 100 significa completo, no correcto.** El revisor
  comprueba si el alerta *dice* dónde, cuándo y qué hacer. No comprueba
  si el pronóstico es correcto, si la regla del río se leyó bien o si
  el punto de apoyo citado en la acción está realmente abierto. Ese
  juicio queda en el equipo que firma el alerta.
- **El lenguaje simple es necesario, no suficiente.** La radio, el
  coche con altavoz, los líderes comunitarios y el aviso puerta a
  puerta siguen siendo insustituibles donde faltan celular, señal o
  lectura. Alerta Claro mejora el texto que alimenta todos esos
  canales; no sustituye a ninguno.
- **Las cifras del estudio son citadas, no remedidas.** El 1,83% /
  5,9% / 9% proviene del estudio de la PUCPR según lo divulgado en
  noviembre de 2026; las cifras de Rio Grande do Sul son el balance
  oficial de 2024. Si las fuentes primarias se revisan, esta nota debe
  revisarse con ellas.

## 8. Informes de temporada por lote

`alerta-claro batch temporada.json -o informe.html` revisa un
archivo de temporada entero de una vez: un único JSON con muchos
alertas, agrupados por municipio, y emite un informe HTML de la
temporada — total de alertas, cuántos estaban completos («solo el
X% de su ciudad»), nota media y mediana, fallos por elemento, notas
por peligro y la tabla itemizada por alerta. El informe no necesita
ningún recurso externo, funciona sin conexión, escapa todos los
valores y se genera en portugués, inglés o español (`--lang`).
También se acepta una lista en el formato del corpus; cada entrada
puede traer su propio municipio, con reserva al municipio del
archivo y después al lugar del alerta. El ejemplo incluido
(`examples/season-archive.json`) es **sintético**: alertas ficticias
del municipio ficticio de Santa Aurora do Vale — el espejo local del
1,83% del estudio, no datos reales de ningún organismo. Rigen los
mismos límites honestos: 100 significa completo, nunca correcto, y
la herramienta sigue sin enviar nada.

## 9. Perfil CAP brasileño

`docs/cap-profile.es.md` documenta el perfil brasileño recomendado:
un identificador de remitente estable
(`br.<uf>.<slug-del-municipio>.<slug-del-organismo>`, nunca una
persona, un teléfono ni una palabra genérica) y el uso del geocódigo
IBGE (`valueName` `IBGE`, el código real de 7 dígitos del municipio;
el comprobador verifica solo el formato, nunca el dígito verificador).
`alerta-claro profile` imprime un ejemplo sintético por peligro —
municipio ficticio, código marcador `0000000`, que reprueba la
comprobación del perfil a propósito — y genera y comprueba
identificadores y códigos. El perfil es una recomendación, no una
norma oficial: el sistema oficial que el equipo ya usa prevalece
donde difieran, y la herramienta sigue sin enviar nada.

## 10. Estudio de calibración

`docs/calibration.es.md` relata el estudio de calibración: el revisor
puntuó, de punta a punta, un dataset histórico documentado y público
— 482 alertas CAP reales del archivo IPAWS de FEMA (Estados Unidos,
semana del 2024-05-06, pruebas y demostraciones excluidas, recogidos
el 2027-01-01; `tools/fetch_ipaws_sample.py` regenera la muestra y
`alerta-claro calibrate` la puntúa de nuevo). El 82,16% de las
alertas CAP estructuradas estaba completo, contra el 1,83% que el
estudio de la PUCPR publicó para SMS brasileños de texto libre — una
distancia de formato, no de esfuerzo, con las salvedades documentadas
(el texto de área a nivel de condado hace de la cifra de lugar un
techo; el artefacto de mapeo del peligro va al revés). Veredicto del
estudio: **los pesos de puntuación quedan exactamente como están
publicados** — ningún elemento está sistemáticamente sobre o
infraponderado cuando se tienen en cuenta canal, formato y mapeo.
Las direcciones de correo de los remitentes del CAP bruto nunca se
guardan. Y 100 sigue significando completa, nunca correcta.

## 11. Para quién es

Para el coordinador municipal de defensa civil que es también el
conductor, la secretaria y la oficina de prensa. La herramienta no
presupone formación: si una corrección no puede ser entendida por ese
lector, la corrección es la que está mal, no el lector.
