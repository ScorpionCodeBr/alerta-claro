"""Tests for Alerta Claro: scoring rules, templates, CAP export validity,
and the corpus of documented failure modes."""

import json
import re
from pathlib import Path

import pytest

from alerta_claro import __version__
from alerta_claro.cap import to_cap, validate_cap
from alerta_claro.corpus import load_corpus, score_corpus
from alerta_claro.linter import lint
from alerta_claro.model import Alert
from alerta_claro.templates import TEMPLATES, fill_template, get_template

ROOT = Path(__file__).resolve().parent.parent
EXAMPLES = ROOT / "examples"


def load_example(name):
    return Alert.from_json((EXAMPLES / name).read_text(encoding="utf-8"))


def problems(report):
    return {f.element: f for f in report.findings if not f.ok}


# ---------- scoring rules ----------

def test_complete_example_scores_100():
    report = lint(load_example("alerta-completo.json"))
    assert report.score == 100
    assert report.is_complete()
    assert report.problems() == []


def test_bad_example_is_critical_and_itemised():
    report = lint(load_example("alerta-ruim.json"))
    assert report.score < 40
    assert report.grade == "critical"
    missing = problems(report)
    for element in ("hazard", "location", "onset", "expires",
                    "consequences", "certainty"):
        assert element in missing, element
    # the generic signature is flagged; there is no action at all
    assert missing["source"].problem == "generic"
    assert missing["action"].problem == "missing"


def test_missing_end_time_is_caught():
    alert = load_example("alerta-completo.json")
    alert.expires = ""
    report = lint(alert)
    assert report.score == 90
    assert problems(report)["expires"].problem == "missing"


def test_city_only_location_is_half_credit_and_flagged():
    alert = load_example("alerta-completo.json")
    alert.location_detail = ""
    alert.location = "Santa Aurora do Vale"
    report = lint(alert)
    finding = problems(report)["location"]
    assert finding.problem == "not_specific"
    assert finding.points == finding.max_points // 2


def test_specific_location_markers_pass():
    alert = load_example("alerta-completo.json")
    alert.location_detail = ""
    alert.location = "Santa Aurora do Vale, bairro Beira-Rio"
    assert "location" not in problems(lint(alert))


def test_missing_source_and_invalid_certainty():
    alert = load_example("alerta-completo.json")
    alert.source = ""
    alert.certainty = "garantido"
    report = lint(alert)
    assert problems(report)["source"].problem == "missing"
    assert problems(report)["certainty"].problem == "invalid"


def test_vague_action_quarter_credit():
    alert = load_example("alerta-completo.json")
    alert.action = "Fique atento"
    finding = problems(lint(alert))["action"]
    assert finding.problem == "vague"
    assert finding.points == finding.max_points // 4


def test_weights_sum_to_100():
    report = lint(load_example("alerta-completo.json"))
    assert sum(f.max_points for f in report.findings) == 100


def test_fixes_exist_in_three_languages():
    report = lint(load_example("alerta-ruim.json"))
    for finding in report.problems():
        for lang in ("pt", "en", "es"):
            assert finding.fix_in(lang), (finding.element, lang)
    # the signature study statistic is quoted in the end-time fix
    expires_fix = lint(Alert(hazard="flood")).problems()
    fix_pt = [f for f in expires_fix if f.element == "expires"][0].fix_in("pt")
    assert "9%" in fix_pt


def test_channel_report_counts_characters_and_segments():
    report = lint(load_example("alerta-completo.json"))
    ch = report.channel
    assert ch["characters"] > 160           # long alert: multiple SMS segments
    assert ch["sms"]["segments"] >= 2
    assert ch["cell_broadcast"]["page_limit"] == 360
    short = lint(Alert(source="Defesa Civil de X", hazard="storm",
                       headline="Chuva."))
    assert short.channel["sms"]["segments"] == 1


# ---------- templates ----------

@pytest.mark.parametrize("hazard", sorted(TEMPLATES))
@pytest.mark.parametrize("lang", ["pt", "en", "es"])
def test_every_template_scores_100_when_filled(hazard, lang):
    template = get_template(hazard, lang)
    filled = fill_template(template, {})
    # replace every remaining [PLACEHOLDER] with a sample value
    data = {k: (re.sub(r"\[[^\]]*\]", "Exemplo", v) if isinstance(v, str) else v)
            for k, v in filled.to_dict().items()}
    report = lint(Alert.from_dict(data))
    assert report.score == 100, (hazard, lang, report.to_dict())


def test_template_unknown_hazard_raises():
    with pytest.raises(ValueError):
        get_template("meteor")


# ---------- CAP export ----------

def test_cap_export_is_valid_and_carries_the_fields():
    alert = load_example("alerta-completo.json")
    xml = to_cap(alert, sent="2026-01-10T17:00:00-03:00")
    assert validate_cap(xml) == []
    for needle in ("Santa Aurora do Vale", "Beira-Rio",
                   "Escola Municipal", "Likely", "Severe", "Met",
                   "2026-01-10T18:00:00-03:00", "2026-01-11T06:00:00-03:00",
                   "0000000"):
        assert needle in xml, needle


def test_cap_export_omits_unparseable_times():
    alert = load_example("alerta-completo.json")
    alert.onset = "a partir das 18h de hoje"
    xml = to_cap(alert, sent="2026-01-10T17:00:00-03:00")
    assert validate_cap(xml) == []
    assert "a partir das 18h" not in xml  # onset omitted, not exported broken


def test_cap_validator_rejects_broken_documents():
    assert validate_cap("<alert></alert>") != []
    assert validate_cap("not xml at all") != []
    xml = to_cap(load_example("alerta-completo.json"),
                 sent="2026-01-10T17:00:00-03:00")
    broken = xml.replace("<certainty>Likely</certainty>",
                         "<certainty>Definitely</certainty>")
    assert any("certainty" in e for e in validate_cap(broken))
    broken2 = xml.replace("<instruction>", "<x>").replace(
        "</instruction>", "</x>")
    assert any("instruction" in e for e in validate_cap(broken2))


# ---------- corpus of documented failure modes ----------

def test_corpus_catches_the_documented_failure_modes():
    entries = load_corpus(str(EXAMPLES / "corpus.json"))
    summary = score_corpus(entries)
    by_id = {row["id"]: row for row in summary["alerts"]}
    assert by_id["completo"]["complete"] is True
    assert by_id["completo"]["score"] == 100
    assert "expires" in by_id["sem-hora-de-fim"]["missing"]
    assert "location" in by_id["sem-local-especifico"]["missing"]
    assert "location" in by_id["so-o-municipio"]["missing"]
    assert "action" in by_id["sem-acao"]["missing"]
    assert "source" in by_id["sem-fonte"]["missing"]
    assert by_id["generico-total"]["score"] < 40
    # only the deliberately complete alert is complete: 1 of 7, the same
    # qualitative picture as the study's 1.83% (synthetic mirror, not a
    # reproduction of the study)
    assert summary["complete"] == 1
    assert summary["total"] == 7
    assert summary["element_failures"]["expires"] >= 2


# ---------- CLI ----------

def test_cli_lint_exit_codes(capsys):
    from alerta_claro.cli import main
    assert main(["lint", str(EXAMPLES / "alerta-completo.json")]) == 0
    assert main(["lint", str(EXAMPLES / "alerta-ruim.json")]) == 1
    out = capsys.readouterr().out
    assert "100/100" in out


def test_cli_template_cap_and_corpus(capsys):
    from alerta_claro.cli import main
    assert main(["template", "flood", "--lang", "pt"]) == 0
    tpl = json.loads(capsys.readouterr().out)
    assert tpl["hazard"] == "flood" and tpl["certainty"] == "likely"
    assert main(["cap", str(EXAMPLES / "alerta-completo.json"),
                 "--sent", "2026-01-10T17:00:00-03:00"]) == 0
    xml = capsys.readouterr().out
    assert validate_cap(xml) == []
    assert main(["corpus", str(EXAMPLES / "corpus.json")]) == 0
    out = capsys.readouterr().out
    assert "Complete: 1/7" in out


def test_version():
    assert __version__ == "0.1.0"
