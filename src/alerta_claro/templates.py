"""Template library: one ready skeleton per main Brazilian hazard, in
Portuguese, English and Spanish.

Every template pre-fills ALL elements the linter scores — source, hazard,
specific location, start, end, consequences, a concrete protective action
and certainty — leaving only bracketed placeholders for the team to fill:
[MUNICIPIO], [LOCAL], [INICIO], [FIM]... A filled template scores 100 by
construction; the test suite proves it for every hazard and language.
"""

from __future__ import annotations

from .model import Alert

# hazard -> lang -> fields
TEMPLATES: dict = {
    "flood": {
        "pt": dict(
            headline="Risco de enchente e alagamento",
            location="[MUNICIPIO/UF]",
            location_detail="bairros [BAIRROS] e margens do rio [RIO]",
            onset="[INICIO — ex.: a partir das 18h de hoje]",
            expires="[FIM — ex.: até as 6h de amanhã]",
            consequences="A água pode invadir casas, interromper ruas e deixar famílias isoladas.",
            action="Saia das áreas baixas e vá para [PONTO DE APOIO — ex.: a Escola Municipal]. Não atravesse rua ou ponte com água corrente. Leve documentos, remédios e o celular.",
            certainty="likely",
        ),
        "en": dict(
            headline="Risk of flooding",
            location="[MUNICIPALITY/STATE]",
            location_detail="the [NEIGHBOURHOODS] neighbourhoods and the banks of the [RIVER] river",
            onset="[START — e.g. from 6 p.m. today]",
            expires="[END — e.g. until 6 a.m. tomorrow]",
            consequences="Water may enter homes, block streets and leave families cut off.",
            action="Leave low-lying areas and go to [SUPPORT POINT — e.g. the Municipal School]. Do not cross streets or bridges with running water. Take documents, medication and your phone.",
            certainty="likely",
        ),
        "es": dict(
            headline="Riesgo de inundación",
            location="[MUNICIPIO/ESTADO]",
            location_detail="los barrios [BARRIOS] y las márgenes del río [RÍO]",
            onset="[INICIO — ej.: a partir de las 18 h de hoy]",
            expires="[FIN — ej.: hasta las 6 h de mañana]",
            consequences="El agua puede invadir casas, interrumpir calles y dejar familias aisladas.",
            action="Salga de las zonas bajas y vaya a [PUNTO DE APOYO — ej.: la Escuela Municipal]. No cruce calles ni puentes con agua corriente. Lleve documentos, medicamentos y el celular.",
            certainty="likely",
        ),
    },
    "landslide": {
        "pt": dict(
            headline="Risco de deslizamento de encosta",
            location="[MUNICIPIO/UF]",
            location_detail="encostas dos bairros [BAIRROS]",
            onset="[INICIO]",
            expires="[FIM]",
            consequences="A terra pode descer sobre casas e vias; rachaduras novas e água brotando do barranco são sinais de perigo imediato.",
            action="Saia de casa ao primeiro sinal (rachadura, estalo, água barrenta) e vá para [PONTO DE APOIO]. Não volte para buscar objetos. Avise os vizinhos.",
            certainty="likely",
        ),
        "en": dict(
            headline="Risk of landslide",
            location="[MUNICIPALITY/STATE]",
            location_detail="the slopes of the [NEIGHBOURHOODS] neighbourhoods",
            onset="[START]",
            expires="[END]",
            consequences="Soil may slide onto homes and roads; new cracks and water springing from the slope are signs of immediate danger.",
            action="Leave home at the first sign (cracks, cracking sounds, muddy water) and go to [SUPPORT POINT]. Do not go back for belongings. Warn your neighbours.",
            certainty="likely",
        ),
        "es": dict(
            headline="Riesgo de deslizamiento de ladera",
            location="[MUNICIPIO/ESTADO]",
            location_detail="las laderas de los barrios [BARRIOS]",
            onset="[INICIO]",
            expires="[FIN]",
            consequences="La tierra puede bajar sobre casas y vías; grietas nuevas y agua brotando de la ladera son señales de peligro inmediato.",
            action="Salga de casa a la primera señal (grieta, crujido, agua barrosa) y vaya a [PUNTO DE APOYO]. No vuelva a buscar objetos. Avise a los vecinos.",
            certainty="likely",
        ),
    },
    "dam": {
        "pt": dict(
            headline="Alerta de emergência em barragem — risco de rompimento",
            location="[MUNICIPIO/UF]",
            location_detail="comunidades [COMUNIDADES] abaixo da barragem [NOME DA BARRAGEM]",
            onset="[INICIO — IMEDIATO, se já houver rompimento]",
            expires="[FIM — até novo aviso da Defesa Civil]",
            consequences="Em caso de rompimento, a onda de água e rejeitos pode atingir as comunidades em poucos minutos.",
            action="Saia AGORA em direção ao ponto alto indicado no plano de emergência: [PONTO DE ENCONTRO]. Não espere para ver a água. Não use estradas do vale.",
            certainty="possible",
        ),
        "en": dict(
            headline="Dam emergency alert — risk of failure",
            location="[MUNICIPALITY/STATE]",
            location_detail="the [COMMUNITIES] communities below the [DAM NAME] dam",
            onset="[START — IMMEDIATE if failure has already occurred]",
            expires="[END — until Civil Defence says otherwise]",
            consequences="If the dam fails, a wave of water and tailings may reach the communities within minutes.",
            action="Leave NOW towards the high ground in the emergency plan: [MEETING POINT]. Do not wait to see the water. Do not use valley roads.",
            certainty="possible",
        ),
        "es": dict(
            headline="Alerta de emergencia en presa — riesgo de rotura",
            location="[MUNICIPIO/ESTADO]",
            location_detail="las comunidades [COMUNIDADES] aguas abajo de la presa [NOMBRE DE LA PRESA]",
            onset="[INICIO — INMEDIATO, si ya hubo rotura]",
            expires="[FIN — hasta nuevo aviso de Defensa Civil]",
            consequences="En caso de rotura, la ola de agua y relaves puede alcanzar las comunidades en pocos minutos.",
            action="Salga AHORA hacia el punto alto indicado en el plan de emergencia: [PUNTO DE ENCUENTRO]. No espere a ver el agua. No use carreteras del valle.",
            certainty="possible",
        ),
    },
    "wildfire_smoke": {
        "pt": dict(
            headline="Fumaça de queimadas — qualidade do ar muito ruim",
            location="[MUNICIPIO/UF]",
            location_detail="toda a zona urbana, principalmente os bairros [BAIRROS]",
            onset="[INICIO]",
            expires="[FIM]",
            consequences="A fumaça pode causar falta de ar, irritação nos olhos e crises em crianças, idosos e pessoas com asma ou doença do coração.",
            action="Feche portas e janelas, evite exercício ao ar livre e beba água. Quem tiver falta de ar deve procurar [UNIDADE DE SAÚDE]. Use máscara ao sair, se tiver.",
            certainty="observed",
        ),
        "en": dict(
            headline="Wildfire smoke — very poor air quality",
            location="[MUNICIPALITY/STATE]",
            location_detail="the whole urban area, especially the [NEIGHBOURHOODS] neighbourhoods",
            onset="[START]",
            expires="[END]",
            consequences="Smoke may cause shortness of breath, eye irritation and crises in children, older people and people with asthma or heart disease.",
            action="Close doors and windows, avoid outdoor exercise and drink water. Anyone with shortness of breath should go to [HEALTH UNIT]. Wear a mask if you go out, if you have one.",
            certainty="observed",
        ),
        "es": dict(
            headline="Humo de incendios — calidad del aire muy mala",
            location="[MUNICIPIO/ESTADO]",
            location_detail="toda la zona urbana, principalmente los barrios [BARRIOS]",
            onset="[INICIO]",
            expires="[FIN]",
            consequences="El humo puede causar falta de aire, irritación en los ojos y crisis en niños, ancianos y personas con asma o enfermedad del corazón.",
            action="Cierre puertas y ventanas, evite el ejercicio al aire libre y beba agua. Quien tenga falta de aire debe acudir a [UNIDAD DE SALUD]. Use mascarilla al salir, si tiene.",
            certainty="observed",
        ),
    },
    "extreme_heat": {
        "pt": dict(
            headline="Onda de calor extremo",
            location="[MUNICIPIO/UF]",
            location_detail="toda a cidade, com maior risco nos bairros [BAIRROS]",
            onset="[INICIO]",
            expires="[FIM]",
            consequences="O calor pode causar desidratação, insolação e morte, principalmente em idosos, crianças, gestantes e quem trabalha ao ar livre.",
            action="Beba água a cada hora, mesmo sem sede. Evite sol entre 10h e 16h. Procure o ponto de hidratação em [LOCAL]. Cuide dos vizinhos idosos. Sinais de insolação (confusão, pele quente e seca): procure [UNIDADE DE SAÚDE] ou ligue 192.",
            certainty="likely",
        ),
        "en": dict(
            headline="Extreme heat wave",
            location="[MUNICIPALITY/STATE]",
            location_detail="the whole city, with highest risk in the [NEIGHBOURHOODS] neighbourhoods",
            onset="[START]",
            expires="[END]",
            consequences="Heat may cause dehydration, heatstroke and death, especially in older people, children, pregnant people and outdoor workers.",
            action="Drink water every hour, even without thirst. Avoid sun between 10 a.m. and 4 p.m. Use the hydration point at [PLACE]. Check on elderly neighbours. Signs of heatstroke (confusion, hot dry skin): go to [HEALTH UNIT] or call emergency services.",
            certainty="likely",
        ),
        "es": dict(
            headline="Ola de calor extremo",
            location="[MUNICIPIO/ESTADO]",
            location_detail="toda la ciudad, con mayor riesgo en los barrios [BARRIOS]",
            onset="[INICIO]",
            expires="[FIN]",
            consequences="El calor puede causar deshidratación, insolación y muerte, principalmente en ancianos, niños, embarazadas y quienes trabajan al aire libre.",
            action="Beba agua cada hora, aunque no tenga sed. Evite el sol entre las 10 h y las 16 h. Acuda al punto de hidratación en [LUGAR]. Cuide a los vecinos ancianos. Señales de insolación (confusión, piel caliente y seca): acuda a [UNIDAD DE SALUD] o llame al servicio de emergencias.",
            certainty="likely",
        ),
    },
    "storm": {
        "pt": dict(
            headline="Tempestade forte com vento, raios e granizo",
            location="[MUNICIPIO/UF]",
            location_detail="toda a cidade, principalmente os bairros [BAIRROS] e as margens do rio [RIO]",
            onset="[INICIO]",
            expires="[FIM]",
            consequences="O vento pode derrubar árvores e telhados; raios podem matar; o granizo pode ferir quem estiver na rua.",
            action="Fique dentro de casa, longe de janelas. Não se abrigue debaixo de árvores nem fique em área aberta durante os raios. Não atravesse pontos de alagamento. Emergência: ligue 193.",
            certainty="likely",
        ),
        "en": dict(
            headline="Severe storm with wind, lightning and hail",
            location="[MUNICIPALITY/STATE]",
            location_detail="the whole city, especially the [NEIGHBOURHOODS] neighbourhoods and the banks of the [RIVER] river",
            onset="[START]",
            expires="[END]",
            consequences="Wind may bring down trees and roofs; lightning can kill; hail can injure anyone outdoors.",
            action="Stay indoors, away from windows. Do not shelter under trees or stay in open areas during lightning. Do not cross flooded spots. Emergency: call your local emergency number.",
            certainty="likely",
        ),
        "es": dict(
            headline="Tormenta fuerte con viento, rayos y granizo",
            location="[MUNICIPIO/ESTADO]",
            location_detail="toda la ciudad, principalmente los barrios [BARRIOS] y las márgenes del río [RÍO]",
            onset="[INICIO]",
            expires="[FIN]",
            consequences="El viento puede derribar árboles y tejados; los rayos pueden matar; el granizo puede herir a quien esté en la calle.",
            action="Quédese dentro de casa, lejos de las ventanas. No se refugie bajo árboles ni permanezca en zonas abiertas durante los rayos. No cruce puntos inundados. Emergencia: llame al número local de emergencias.",
            certainty="likely",
        ),
    },
}

LANG_OF = {"pt": "pt-BR", "en": "en", "es": "es"}


def get_template(hazard: str, lang: str = "pt", source: str = "") -> Alert:
    """Return the template for a hazard/language as an Alert with placeholders."""
    if hazard not in TEMPLATES:
        raise ValueError(f"unknown hazard: {hazard} (known: {', '.join(TEMPLATES)})")
    if lang not in LANG_OF:
        raise ValueError(f"unknown language: {lang} (known: pt, en, es)")
    fields = dict(TEMPLATES[hazard][lang])
    default_source = {
        "pt": "Defesa Civil de [MUNICIPIO]",
        "en": "Civil Defence of [MUNICIPALITY]",
        "es": "Defensa Civil de [MUNICIPIO]",
    }[lang]
    return Alert(source=source or default_source, hazard=hazard,
                 language=LANG_OF[lang], channel="cell_broadcast", **fields)


def fill_template(alert: Alert, values: dict) -> Alert:
    """Replace [PLACEHOLDERS] in every field with the given values."""
    data = alert.to_dict()
    for key, value in data.items():
        if isinstance(value, str):
            for name, replacement in values.items():
                value = value.replace("[" + name + "]", replacement)
            data[key] = value
    return Alert.from_dict(data)
