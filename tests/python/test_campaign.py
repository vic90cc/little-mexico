"""Experimento LA de 14 días (D-025): la campaña es válida, honesta y está sincronizada con sus entregables."""
import copy
import importlib.util
import json
import re
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("build_campaign", ROOT / "tools/campaign/build_campaign.py")
bc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bc)
C = bc.load()


def errors_with(mutate):
    c = copy.deepcopy(C)
    mutate(c)
    return bc.validate(c)


def test_campaign_is_valid():
    assert bc.validate(C) == []


def test_generated_files_are_in_sync():
    for name, text in bc.render(C).items():
        on_disk = (bc.DIR / name).read_text(encoding="utf-8")
        assert on_disk == (text if text.endswith("\n") else text + "\n"), f"ejecuta python3 tools/campaign/build_campaign.py ({name})"


def test_structure_matches_the_brief():
    assert len(C["ads"]) == 6 and sorted(a["angle"] for a in C["ads"]) == ["A", "A", "B", "B", "C", "C"]
    assert len(C["reels"]) == 3 and all(r["duration_s"] == 15 for r in C["reels"])
    assert [p["day"] for p in C["organic"]] == list(range(1, 15))
    assert {a["msg"] for a in C["angles"].values()} == {"roots", "spanish", "nofee"}


def test_budget_never_exceeds_600_mxn_even_with_vat():
    b = C["budget"]
    total = sum(s["budget_mxn"] for s in b["ad_sets"])
    assert total * (1 + b["vat_assumption"]) <= 600
    assert any("presupuesto" in e for e in errors_with(lambda c: c["budget"]["ad_sets"][0].update(budget_mxn=400)))


def test_campaign_is_not_published_and_spends_nothing():
    assert "LISTO PARA APROBAR" in C["_status"] and "$0" in C["_status"]
    # El dominio ya está configurado, pero la compuerta sigue cerrada: nada se publica ni se paga antes de G1–G8.
    assert C["landing"]["base_url"] == "https://playlittlemexico.netlify.app/"
    assert not bc.gate_status(C)[0]


@pytest.mark.parametrize("phrase", [
    "Miles de familias ya lo usan.", "Parents love it!", "Descárgala ya en Google Play.", "Solo hoy: oferta.",
    "Garantiza que aprendan español.", "Encuéntralo en Etsy.", "★★★★★ reseñas", "Available now on the App Store.",
])
def test_forbidden_claims_are_rejected(phrase):
    errs = errors_with(lambda c: c["ads"][0]["primary_text"].update(es=c["ads"][0]["primary_text"]["es"] + " " + phrase))
    assert errs, phrase


def test_every_ad_says_in_development_in_both_languages():
    errs = errors_with(lambda c: c["ads"][2]["primary_text"].update(en="First Spanish words with Milo."))
    assert any("en desarrollo" in e for e in errs)


def test_prices_come_from_the_catalog_and_are_marked_experimental():
    assert any("no está en catalog.json" in e for e in errors_with(
        lambda c: c["ads"][4]["primary_text"].update(es=c["ads"][4]["primary_text"]["es"].replace("US$4.99", "US$2.99"))))
    assert any("experimental" in e for e in errors_with(
        lambda c: c["ads"][4]["primary_text"].update(es="Cada mundo US$4.99. La app está en desarrollo.")))


def test_thirteen_worlds_are_described_as_planned():
    cat = json.loads((ROOT / "business/catalog/catalog.json").read_text(encoding="utf-8"))
    assert len(cat["worlds"]) == 13 and sum(w["status"] == "backlog" for w in cat["worlds"]) >= 11
    errs = errors_with(lambda c: c["ads"][5]["primary_text"].update(
        en="13 worlds of Mexican culture, US$4.99 each (experimental price). The app is in development."))
    assert any("planeados" in e for e in errs)


def test_targeting_is_adults_only_and_never_ethnic():
    t = C["targeting"]
    assert t["age_min"] >= 18 and t["same_audience_for_all_angles"]
    assert "Audience Network" in t["excluded_placements"]
    assert errors_with(lambda c: c["targeting"].update(age_min=13))
    assert errors_with(lambda c: c["targeting"]["detailed_targeting"].append({"value": "Hispanic affinity", "status": ""}))


def test_no_personal_data_in_public_text():
    assert any("datos personales" in e for e in errors_with(
        lambda c: c["organic"][0].update(caption_es="Escríbenos a familia@example.com")))


def test_urls_carry_angle_message_offer_and_ad_level_attribution():
    exp = json.loads((ROOT / "business/experiments/experiments.json").read_text(encoding="utf-8"))
    for a in C["ads"]:
        u = bc.ad_url(C, a)
        assert f"msg={C['angles'][a['angle']]['msg']}" in u and "offer=single" in u and "lang=" not in u
        assert f"utm_content={a['id']}" in u and "utm_source=meta" in u
        assert C["angles"][a["angle"]]["msg"] in exp["messages"]


def test_organic_captions_get_the_disclaimer_and_hashtags():
    for p in C["organic"]:
        cap = bc.full_caption(C, p)
        assert "App en desarrollo" in cap and "In development" in cap and "#LittleMexico" in cap


def test_ad_age_range_matches_landing_d033():
    """D-033: anuncios, landing, videos y kit de Muse anuncian la misma edad (3 a 5 años)."""
    app = (ROOT / "apps/landing/app.js").read_text(encoding="utf-8")
    assert "peques de 3 a 5 años" in app and "ages 3 to 5" in app
    texts = json.dumps(C, ensure_ascii=False)
    assert "3–5" in texts or "3 a 5" in texts
    for f in ["apps/landing/app.js", "apps/landing/index.html", "business/experiments/experiments.json",
              "tools/video/ad.html", "tools/muse/build_kit.py", "business/campaigns/la-14d/campaign.json"]:
        t = (ROOT / f).read_text(encoding="utf-8")
        assert not re.search(r"3 a 6 años|3 to 6|3[–-]6\b", t), f"edad 3–6 residual en {f}"


def test_language_versions_without_more_ad_sets_or_budget():
    """Prelaunch Readiness: versiones ES y EN independientes + bilingüe, mismos 3 conjuntos y presupuesto."""
    assert len(C["budget"]["ad_sets"]) == 3 and {s["budget_mxn"] for s in C["budget"]["ad_sets"]} == {172}
    assert len(C["ads"]) == 6
    for a in C["ads"]:
        cbl = a["creative_by_lang"]
        assert cbl["bilingual"] == a["creative"] and cbl["es"] != cbl["en"]
        for f in cbl.values():
            assert (ROOT / f).is_file(), f
    assert "multiple languages" in C["language_strategy"]["recommended"]
    assert any("creativo es" in e or "creative_by_lang" in e for e in errors_with(
        lambda c: c["ads"][0]["creative_by_lang"].update(es="content/ads/no-existe.png")))


def test_single_source_d035_no_duplicated_figures_and_config_generated():
    """D-035: campaign.json es la única fuente; PLAN y VALIDATION_PLAN no repiten cifras; CONFIG.md está al día."""
    assert bc.validate_single_source(C) == []
    cfg = (ROOT / "business/campaigns/la-14d/CONFIG.md").read_text(encoding="utf-8")
    assert cfg.strip() == bc.render_config(C).strip(), "CONFIG.md desactualizado: corre build_campaign.py"
    for r in C["stop_rules"]:
        assert r["id"] in cfg
    bad = json.loads(json.dumps(C))
    bad["budget"]["ad_sets"][0]["budget_mxn"] = 300
    assert any("IVA" in e or "mismo presupuesto" in e for e in bc.validate_single_source(bad))


def test_launch_gate_closed_until_every_item_has_evidence():
    ok, lines = bc.gate_status(C)
    assert not ok and len(lines) == len(C["launch_gate"]["items"])
    bad = json.loads(json.dumps(C))
    bad["launch_gate"]["items"][0]["done"] = True
    assert any("requiere date y evidence" in e for e in bc.validate_single_source(bad))
    for g in bad["launch_gate"]["items"]:
        g.update(done=True, date="2027-01-10", evidence="captura")
    assert bc.gate_status(bad)[0]
    assert bc.main(["--gate"]) == 1


def test_ads_do_not_use_printables_as_incentive_d034():
    bad = json.loads(json.dumps(C))
    bad["ads"][0]["primary_text"]["en"] += " Get our free printable lotería!"
    assert any("D-034" in e for e in bc.validate_single_source(bad))
