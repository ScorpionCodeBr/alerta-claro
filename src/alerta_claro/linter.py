"""The scoring engine: a draft alert in, a completeness score and a list of
plain-language fixes out.

The elements and weights implement the Warning Response Model
(Mileti & Sorensen): people act on a warning when it tells them WHO is
speaking, WHAT the hazard is, WHERE it will hit, WHEN it starts and ends,
WHAT CAN HAPPEN, and WHAT TO DO — in language whose certainty is clear.

Every finding carries its fix in Portuguese, English and Spanish, written
for a reader with no communications training: not "location specificity
deficient" but "your alert does not say WHERE".
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .model import CERTAINTIES, HAZARDS, Alert

LANGS = ("pt", "en", "es")

# element -> (weight, {problem: {lang: fix message}})
FIXES = {
    "source": (12, {
        "missing": {
            "pt": "Seu alerta não diz QUEM está falando. Assine com o órgão e o município: ex. “Defesa Civil de [Município]”. Alerta sem autor não gera confiança.",
            "en": "Your alert does not say WHO is speaking. Sign it with the body and the municipality: e.g. “Civil Defence of [Municipality]”. An unsigned alert does not build trust.",
            "es": "Su alerta no dice QUIÉN está hablando. Fírmelo con el organismo y el municipio: ej. «Defensa Civil de [Municipio]». Un alerta sin autor no genera confianza.",
        },
        "generic": {
            "pt": "A assinatura está genérica demais. Diga o órgão E o município (“Defesa Civil de [Município]”), não só “Defesa Civil” ou “autoridades”.",
            "en": "The signature is too generic. Name the body AND the municipality (“Civil Defence of [Municipality]”), not just “Civil Defence” or “authorities”.",
            "es": "La firma es demasiado genérica. Diga el organismo Y el municipio («Defensa Civil de [Municipio]»), no solo «Defensa Civil» o «autoridades».",
        },
    }),
    "hazard": (12, {
        "missing": {
            "pt": "Seu alerta não diz QUAL é o perigo. Nomeie o risco: enchente, deslizamento, rompimento de barragem, fumaça, onda de calor, tempestade.",
            "en": "Your alert does not say WHAT the hazard is. Name it: flood, landslide, dam failure, smoke, heat wave, storm.",
            "es": "Su alerta no dice CUÁL es el peligro. Nómbrelo: inundación, deslizamiento, rotura de presa, humo, ola de calor, tormenta.",
        },
    }),
    "location": (16, {
        "missing": {
            "pt": "Seu alerta não diz ONDE. Sem local, ninguém sabe se precisa agir.",
            "en": "Your alert does not say WHERE. Without a location, nobody knows whether they need to act.",
            "es": "Su alerta no dice DÓNDE. Sin lugar, nadie sabe si necesita actuar.",
        },
        "not_specific": {
            "pt": "O local está genérico: só o município. Diga a parte específica — bairro, rio, rua, trecho da estrada. Foi o erro mais comum nos alertas brasileiros estudados: só 5,9% diziam o local específico.",
            "en": "The location is generic: only the municipality. Name the specific part — neighbourhood, river, street, road stretch. This was the most common flaw in the Brazilian alerts studied: only 5.9% named a specific location.",
            "es": "El lugar es genérico: solo el municipio. Diga la parte específica — barrio, río, calle, tramo de la carretera. Fue el error más común en las alertas brasileñas estudiadas: solo el 5,9% decía el lugar específico.",
        },
    }),
    "onset": (10, {
        "missing": {
            "pt": "Seu alerta não diz QUANDO começa. Diga o início esperado: “a partir das 18h de hoje”.",
            "en": "Your alert does not say WHEN it starts. Give the expected start: “from 6 p.m. today”.",
            "es": "Su alerta no dice CUÁNDO empieza. Diga el inicio esperado: «a partir de las 18 h de hoy».",
        },
    }),
    "expires": (10, {
        "missing": {
            "pt": "Seu alerta não diz QUANDO TERMINA. Diga o fim: “válido até as 6h de amanhã”. Sem hora de fim, a pessoa não sabe quando pode voltar. Só 9% dos alertas estudados tinham hora de fim.",
            "en": "Your alert does not say WHEN IT ENDS. Give the end: “valid until 6 a.m. tomorrow”. Without an end time, people do not know when they can return. Only 9% of the alerts studied had an end time.",
            "es": "Su alerta no dice CUÁNDO TERMINA. Diga el fin: «válido hasta las 6 h de mañana». Sin hora de fin, la persona no sabe cuándo puede volver. Solo el 9% de las alertas estudiadas tenía hora de fin.",
        },
    }),
    "action": (20, {
        "missing": {
            "pt": "Seu alerta não diz O QUE FAZER. Diga a ação concreta: “saia de casa e vá para a escola municipal”, “não atravesse rua alagada”. Alerta sem ação vira só susto.",
            "en": "Your alert does not say WHAT TO DO. Give the concrete action: “leave home and go to the municipal school”, “do not cross flooded streets”. An alert with no action is only a scare.",
            "es": "Su alerta no dice QUÉ HACER. Diga la acción concreta: «salga de casa y vaya a la escuela municipal», «no cruce calles inundadas». Un alerta sin acción es solo un susto.",
        },
        "vague": {
            "pt": "A ação está vaga (“fique atento”, “tenha cuidado”). Troque por uma ação concreta e observável: para onde ir, o que levar, o que não fazer.",
            "en": "The action is vague (“stay alert”, “be careful”). Replace it with a concrete, observable action: where to go, what to take, what not to do.",
            "es": "La acción es vaga («esté atento», «tenga cuidado»). Cámbiela por una acción concreta y observable: adónde ir, qué llevar, qué no hacer.",
        },
    }),
    "consequences": (12, {
        "missing": {
            "pt": "Seu alerta não diz O QUE PODE ACONTECER. Diga a consequência em palavras simples: “a água pode chegar a 1 metro dentro das casas”. É isso que faz a pessoa levar o alerta a sério.",
            "en": "Your alert does not say WHAT CAN HAPPEN. State the consequence in simple words: “water may reach 1 metre inside homes”. That is what makes people take the alert seriously.",
            "es": "Su alerta no dice QUÉ PUEDE PASAR. Diga la consecuencia en palabras simples: «el agua puede llegar a 1 metro dentro de las casas». Eso es lo que hace que la persona se tome el alerta en serio.",
        },
    }),
    "certainty": (8, {
        "missing": {
            "pt": "Seu alerta não diz QUÃO CERTO é o risco. Diga se o evento já está acontecendo (“observado”), se é provável ou só possível. Certeza escondida gera boato.",
            "en": "Your alert does not say HOW CERTAIN the risk is. Say whether the event is already happening (“observed”), likely, or only possible. Hidden certainty breeds rumours.",
            "es": "Su alerta no dice QUÉ TAN SEGURO es el riesgo. Diga si el evento ya está ocurriendo («observado»), si es probable o solo posible. La certeza oculta genera rumores.",
        },
        "invalid": {
            "pt": "A certeza informada não é um valor reconhecido. Use: observado, provável, possível, improvável.",
            "en": "The stated certainty is not a recognised value. Use: observed, likely, possible, unlikely.",
            "es": "La certeza indicada no es un valor reconocido. Use: observado, probable, posible, improbable.",
        },
    }),
}

GENERIC_SOURCES = {"defesa civil", "autoridades", "prefeitura", "civil defence", "authorities", "defensa civil", "gobierno", "government"}
SPECIFIC_MARKERS = (
    "bairro", "rua", "avenida", "av.", "rio", "córrego", "corrego", "ponte",
    "km", "distrito", "comunidade", "trecho", "próximo", "proximo", "margem",
    "neighbourhood", "neighborhood", "street", "river", "road", "bridge",
    "barrio", "calle", "río", "carretera", "puente",
)
VAGUE_ACTIONS = (
    "fique atento", "fiquem atentos", "tenha cuidado", "tenham cuidado",
    "fique alerta", "stay alert", "be careful", "esté atento", "este atento",
    "tenga cuidado", "mantenha-se informado", "stay informed", "manténgase informado",
)

# GSM-7 basic set approximation: printable ASCII plus common Latin accents.
_GSM_EXTRA = set("áàâãéêíóôõúüçÁÀÂÃÉÊÍÓÔÕÚÜÇñÑ¡¿€")


def _is_gsm7(text: str) -> bool:
    return all(ord(c) < 128 or c in _GSM_EXTRA for c in text)


def channel_report(alert: Alert) -> dict:
    """Character-count awareness for the composed message text."""
    text = alert.message_text()
    n = len(text)
    if _is_gsm7(text):
        segments = 1 if n <= 160 else -(-n // 153)
        sms = {"encoding": "GSM-7", "single_limit": 160, "segment_size": 153,
               "segments": segments}
    else:
        segments = 1 if n <= 70 else -(-n // 67)
        sms = {"encoding": "UCS-2", "single_limit": 70, "segment_size": 67,
               "segments": segments}
    return {
        "characters": n,
        "sms": sms,
        "cell_broadcast": {"page_limit": 360, "pages": max(1, -(-n // 360)),
                           "fits_one_page": n <= 360},
        "channel": alert.channel,
        "over_sms_single": n > sms["single_limit"],
        "over_cb_page": n > 360,
    }


@dataclass
class Finding:
    element: str
    ok: bool
    points: int
    max_points: int
    problem: str = ""          # "" when ok
    fix: dict = field(default_factory=dict)  # lang -> message

    def fix_in(self, lang: str) -> str:
        return self.fix.get(lang, self.fix.get("pt", ""))


@dataclass
class LintReport:
    score: int
    grade: str
    findings: list
    channel: dict

    def problems(self) -> list:
        return [f for f in self.findings if not f.ok]

    def is_complete(self) -> bool:
        return self.score == 100

    def to_dict(self) -> dict:
        return {
            "score": self.score,
            "grade": self.grade,
            "complete": self.is_complete(),
            "findings": [
                {"element": f.element, "ok": f.ok, "points": f.points,
                 "max_points": f.max_points, "problem": f.problem,
                 "fix": f.fix}
                for f in self.findings
            ],
            "channel": self.channel,
        }


def _grade(score: int) -> str:
    if score >= 90:
        return "complete"
    if score >= 70:
        return "good"
    if score >= 40:
        return "incomplete"
    return "critical"


def lint(alert: Alert) -> LintReport:
    findings = []

    def add(element, ok, points, problem=""):
        weight, fixes = FIXES[element]
        findings.append(Finding(
            element=element, ok=ok, points=points, max_points=weight,
            problem=problem,
            fix=fixes.get(problem, {}) if problem else {}))

    # 1. Source — who is speaking
    src = alert.source.strip()
    if not src:
        add("source", False, 0, "missing")
    elif src.lower() in GENERIC_SOURCES:
        add("source", False, FIXES["source"][0] // 2, "generic")
    else:
        add("source", True, FIXES["source"][0])

    # 2. Hazard — what the danger is
    if alert.hazard in HAZARDS and alert.hazard != "other":
        add("hazard", True, FIXES["hazard"][0])
    elif alert.hazard == "other" and alert.headline.strip():
        add("hazard", True, FIXES["hazard"][0] // 2)
    else:
        add("hazard", False, 0, "missing")

    # 3. Location — where, and how specifically
    loc = (alert.location or "").strip()
    detail = (alert.location_detail or "").strip()
    blob = (loc + " " + detail).lower()
    specific = bool(detail) or any(m in blob for m in SPECIFIC_MARKERS)
    if not loc and not detail:
        add("location", False, 0, "missing")
    elif specific:
        add("location", True, FIXES["location"][0])
    else:
        add("location", False, FIXES["location"][0] // 2, "not_specific")

    # 4/5. Timing — start and end
    add("onset", bool(alert.onset.strip()),
        FIXES["onset"][0] if alert.onset.strip() else 0,
        "" if alert.onset.strip() else "missing")
    add("expires", bool(alert.expires.strip()),
        FIXES["expires"][0] if alert.expires.strip() else 0,
        "" if alert.expires.strip() else "missing")

    # 6. Protective action — what to do
    act = alert.action.strip()
    if not act:
        add("action", False, 0, "missing")
    elif act.lower() in VAGUE_ACTIONS or (
            any(v in act.lower() for v in VAGUE_ACTIONS) and len(act) < 60):
        add("action", False, FIXES["action"][0] // 4, "vague")
    else:
        add("action", True, FIXES["action"][0])

    # 7. Consequences — what can happen
    add("consequences", bool(alert.consequences.strip()),
        FIXES["consequences"][0] if alert.consequences.strip() else 0,
        "" if alert.consequences.strip() else "missing")

    # 8. Certainty — how sure
    cert = alert.certainty.strip().lower()
    if not cert:
        add("certainty", False, 0, "missing")
    elif cert not in CERTAINTIES:
        add("certainty", False, 0, "invalid")
    else:
        add("certainty", True, FIXES["certainty"][0])

    score = sum(f.points for f in findings)
    return LintReport(score=score, grade=_grade(score), findings=findings,
                      channel=channel_report(alert))
