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


# ---------- batch season archives (D1) ----------

def test_batch_scores_season_archive_per_municipality():
    from alerta_claro.batch import load_archive, score_archive
    summary = score_archive(load_archive(str(EXAMPLES / "season-archive.json")))
    assert summary["synthetic"] is True
    assert summary["overall"]["total"] == 8
    # the corpus's one complete alert plus the extra complete storm alert
    assert summary["overall"]["complete"] == 2
    assert summary["overall"]["complete_pct"] == 25.0
    assert set(summary["municipalities"]) == {"Santa Aurora do Vale"}
    muni = summary["municipalities"]["Santa Aurora do Vale"]
    assert muni["total"] == 8 and muni["complete"] == 2
    assert summary["overall"]["element_failures"]["expires"] >= 2
    assert "flood" in summary["hazards"] and "storm" in summary["hazards"]


def test_batch_accepts_bare_corpus_list_and_groups_by_location():
    from alerta_claro.batch import load_archive, score_archive
    summary = score_archive(load_archive(str(EXAMPLES / "corpus.json")))
    assert summary["overall"]["total"] == 7
    assert summary["overall"]["complete"] == 1
    assert "Santa Aurora do Vale" in summary["municipalities"]


def test_batch_html_report_is_standalone_escaped_and_trilingual():
    from alerta_claro.batch import load_archive, render_html_report, score_archive
    archive = load_archive(str(EXAMPLES / "season-archive.json"))
    archive["entries"][0]["alert"].headline = "<script>alert(1)</script>"
    summary = score_archive(archive)
    for lang, needle in (("pt", "Relatório da temporada"),
                         ("en", "Season report"),
                         ("es", "Informe de la temporada")):
        page = render_html_report(summary, lang=lang)
        assert page.startswith("<!DOCTYPE html>")
        assert needle in page
        assert "Santa Aurora do Vale" in page
        assert "25.0%" in page
        assert "<script>alert(1)</script>" not in page
        assert "&lt;script&gt;" in page
        # honest limits ride along in every language version
        assert "COMPLETE" in page or "COMPLETO" in page


def test_cli_batch_writes_html_and_json(capsys, tmp_path):
    from alerta_claro.cli import main
    out = tmp_path / "season.html"
    assert main(["batch", str(EXAMPLES / "season-archive.json"),
                 "-o", str(out), "--lang", "pt"]) == 0
    text = out.read_text(encoding="utf-8")
    assert "Santa Aurora do Vale" in text and "25.0%" in text
    printed = capsys.readouterr().out
    assert "Completos: 2/8" in printed
    assert main(["batch", str(EXAMPLES / "season-archive.json"), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["overall"]["total"] == 8


# ---------- Brazilian CAP profile (D2) ----------

def test_profile_sender_identifier_convention():
    from alerta_claro.cap_profile import (sender_identifier, slugify,
                                          validate_sender_identifier)
    assert slugify("São Paulo") == "sao-paulo"
    assert sender_identifier("São Paulo", "SP") == "br.sp.sao-paulo.defesa-civil"
    assert validate_sender_identifier("br.sp.sao-paulo.defesa-civil") == []
    # generic, personal-style and malformed senders are rejected
    assert validate_sender_identifier("autoridades") != []
    assert validate_sender_identifier("Defesa Civil de São Paulo") != []
    assert validate_sender_identifier("br.sp.sao-paulo") != []
    assert validate_sender_identifier("") != []
    # the fictional example follows the shape but its UF is fictional
    errs = validate_sender_identifier("br.xx.santa-aurora-do-vale.defesa-civil")
    assert errs and "UF" in errs[0]


def test_profile_ibge_code_shape_only():
    from alerta_claro.cap_profile import validate_ibge_code
    assert validate_ibge_code("3550308") == []   # São Paulo: shape + UF prefix
    assert validate_ibge_code("5208707") == []   # Goiânia (GO = 52)
    # the fictional placeholder fails on purpose; wrong shapes fail too
    assert validate_ibge_code("0000000") != []
    assert validate_ibge_code("355030") != []
    assert validate_ibge_code("35503O8") != []
    assert validate_ibge_code("") != []


def test_profile_examples_cover_every_hazard_and_stay_synthetic():
    from alerta_claro.cap_profile import profile_examples
    examples = profile_examples()
    assert {e["hazard"] for e in examples} == {
        "flood", "landslide", "dam", "wildfire_smoke", "extreme_heat", "storm"}
    for ex in examples:
        assert ex["synthetic"] is True
        assert "fictional" in ex["municipality"]
        assert ex["geocode"]["valueName"] == "IBGE"
        assert ex["geocode"]["value"] == "0000000"
        assert ex["sender"].endswith(".defesa-civil")


def test_cli_profile(capsys):
    from alerta_claro.cli import main
    assert main(["profile", "--municipality", "São Paulo", "--uf", "SP"]) == 0
    assert capsys.readouterr().out.strip() == "br.sp.sao-paulo.defesa-civil"
    assert main(["profile", "--check-ibge", "3550308"]) == 0
    capsys.readouterr()
    assert main(["profile", "--check-ibge", "0000000"]) == 1
    capsys.readouterr()
    assert main(["profile", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert len(data) == 6 and all(d["synthetic"] for d in data)


def test_cap_export_still_validates_with_profile_sender():
    # a profile-conformant sender flows into CAP and the export validates
    alert = load_example("alerta-completo.json")
    alert.source = "br.sp.sao-paulo.defesa-civil"
    xml = to_cap(alert, sent="2026-01-10T17:00:00-03:00")
    assert validate_cap(xml) == []
    assert "br.sp.sao-paulo.defesa-civil" in xml


def test_version():
    assert __version__ == "1.0.0"


# ---------- calibration study (D3) ----------

SAMPLE_XML = """<alert xmlns="urn:oasis:names:tc:emergency:cap:1.2">
<identifier>TEST-1</identifier><sender>person@example.gov</sender>
<sent>2024-05-06T01:00:00-00:00</sent><status>Actual</status>
<msgType>Alert</msgType><scope>Public</scope>
<info><language>en-US</language><category>Met</category>
<event>Flash Flood Warning</event><urgency>Immediate</urgency>
<severity>Severe</severity><certainty>Likely</certainty>
<effective>2024-05-06T01:00:00-00:00</effective>
<expires>2024-05-06T04:00:00-00:00</expires>
<senderName>National Weather Service</senderName>
<headline>Flash Flood Warning issued</headline>
<description>Water may rise rapidly in low areas.</description>
<instruction>Move to higher ground now.</instruction>
<area><areaDesc>Central County, river valley</areaDesc></area>
</info></alert>"""


def test_calibration_cap_mapping_and_privacy_rule():
    from alerta_claro.calibration import cap_to_alert
    event, alert = cap_to_alert(SAMPLE_XML)
    assert event == "Flash Flood Warning"
    assert alert.hazard == "flood"
    assert alert.source == "National Weather Service"
    # the CAP sender (a personal-style e-mail) is never used or stored
    assert "person@example.gov" not in alert.to_dict().values()
    assert alert.expires == "2024-05-06T04:00:00-00:00"
    assert lint(alert).score == 100
    assert cap_to_alert("not xml") is None
    assert cap_to_alert("<alert/>") is None


def test_calibration_extract_excludes_tests_and_demos():
    from alerta_claro.calibration import extract_sample
    demo = SAMPLE_XML.replace("Flash Flood Warning", "Demo Warning")
    payload = {"IpawsArchivedAlerts": [
        {"identifier": "A", "sent": "2024-05-06T01:00:00.000Z",
         "originalMessage": SAMPLE_XML},
        {"identifier": "B", "sent": "2024-05-06T02:00:00.000Z",
         "originalMessage": demo},
    ]}
    entries = extract_sample(payload)
    assert [e["identifier"] for e in entries] == ["A"]


def test_calibration_on_the_bundled_ipaws_sample():
    from alerta_claro.calibration import load_sample, run_calibration
    sample = load_sample(str(EXAMPLES / "ipaws-2024-05-06.json"))
    assert sample["synthetic"] is False
    assert "IPAWS" in sample["dataset"]
    summary = run_calibration(sample["entries"])
    # the documented week (2024-05-06 to 2024-05-13), tests/demos out
    assert summary["total"] == 482
    assert summary["complete"] == 396
    assert summary["complete_pct"] == 82.16
    assert summary["mean_score"] == 94.9
    # structured CAP beats the free-text SMS reference on the elements
    # the PUCPR study published, except hazard identification
    comp = summary["comparison"]
    assert comp["location"]["reference_pct"] == 5.9
    assert comp["location"]["sample_pct"] == 100.0
    assert comp["expires"]["sample_pct"] == 100.0
    assert comp["consequences"]["delta_points"] > 80
    assert comp["hazard"]["sample_pct"] < comp["hazard"]["reference_pct"]
    assert summary["complete_delta_points"] == 80.33
    assert "Weights unchanged" in summary["weights_verdict"]
    # no e-mail address is stored anywhere in the sample
    raw = (EXAMPLES / "ipaws-2024-05-06.json").read_text(encoding="utf-8")
    assert not re.search(r"[\w.+-]+@[\w-]+\.[\w.]+", raw)


def test_cli_calibrate(capsys):
    from alerta_claro.cli import main
    assert main(["calibrate", "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["total"] == 482 and data["complete_pct"] == 82.16
    assert main(["calibrate"]) == 0
    out = capsys.readouterr().out
    assert "Completos: 396/482" in out and "1.83%" in out
