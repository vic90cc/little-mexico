import csv
import importlib.util
import json
import pathlib
import re
import zipfile
from urllib.parse import parse_qs, urlparse

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("kit", ROOT / "tools/muse/build_kit.py")
kit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kit)
EXP = json.loads((ROOT / "business/experiments/experiments.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="module")
def built():
    kit.main()
    return ROOT / "dist/MUSE_CAMPAIGN_KIT"


def test_kit_contains_required_files(built):
    for f in ["README.md", "MUSE_NEXT_PROMPT.md", "01_BRIEF.md", "02_PRODUCT_FACTS.md", "03_URLS.csv", "04_COPY_RULES.md",
              "05_EXISTING_AD_DRAFTS.md", "06_LANDING_MESSAGES.md", "assets/videos/A1-plaza-es.mp4", "assets/videos/B1-palabras-en.mp4",
              "assets/images/og-1200x630.png", "assets/art/characters/milo.svg", "templates/campaign_results.csv"]:
        assert (built / f).is_file(), f
    with zipfile.ZipFile(ROOT / "dist/MUSE_CAMPAIGN_KIT.zip") as z:
        names = z.namelist()
    assert "MUSE_CAMPAIGN_KIT/MUSE_NEXT_PROMPT.md" in names and len(names) >= 45


def test_urls_are_valid_experiments_without_pii(built):
    rows = list(csv.DictReader((built / "03_URLS.csv").open(encoding="utf-8")))
    assert rows
    for r in rows:
        assert (built / r["archivo"]).is_file(), r["archivo"]
        q = {k: v[0] for k, v in parse_qs(urlparse(r["url"].replace("{DOMINIO}", "x.example")).query).items()}
        assert q["msg"] in EXP["messages"] and q["offer"] in EXP["offers"] and q["lang"] in ("es", "en")
        expected = kit.T1_FINAL_CAMPAIGN[r["creative_id"]] if r["uso"] == "T1 final" else f"lm_val_la_{q['msg']}_{q['offer']}"
        assert q["utm_campaign"] == expected and q["utm_content"] == r["creative_id"]
        assert not set(q) - {"msg", "offer", "lang", "utm_source", "utm_medium", "utm_campaign", "utm_content"}


def test_product_facts_are_honest_and_match_catalog(built):
    facts = (built / "02_PRODUCT_FACTS.md").read_text(encoding="utf-8")
    assert "no existe" in facts and "Nada está a la venta" in facts
    assert "| Un mundo | 1 | 4.99 | 89 |" in facts and "| Paquete Familiar | 3 | 12.99 | 229 |" in facts


def test_no_personal_data_or_forbidden_claims(built):
    text = "\n".join(p.read_text(encoding="utf-8") for p in built.rglob("*") if p.suffix in (".md", ".csv", ".json"))
    emails = set(re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", text))
    assert all(e.endswith(("example.com", "example.org", "example.net")) for e in emails), emails
    prompt = (built / "MUSE_NEXT_PROMPT.md").read_text(encoding="utf-8")
    for must in ("no existe todavía", "nada está a la venta", "Prohibido", "evidence_type", "requires_founder_approval: true"):
        assert must in prompt, must


@pytest.mark.parametrize("name", ["S-roots-es", "S-roots-en", "S-spanish-es", "S-spanish-en", "S-nofee-es", "S-nofee-en", "B2-colores-es"])
def test_ad_stills_exist_and_are_square(name):
    data = (ROOT / f"content/ads/{name}-1080x1080.png").read_bytes()
    w, h = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
    assert (w, h) == (1080, 1080)



def test_t1_final_rows_follow_muse_review(built):
    rows = list(csv.DictReader((built / "03_URLS.csv").open(encoding="utf-8")))
    final = [r for r in rows if r["uso"] == "T1 final"]
    assert {r["creative_id"] for r in final} == {"A2-roots-en", "B2-words-en"}
    for r in final:
        assert r["lang"] == "en" and r["offer"] == "single"
        assert "offer=single" in r["url"] and "lang=en" in r["url"] and "utm_campaign=lm_play_LA_" in r["url"]
        assert (built / r["archivo"]).is_file()
    assert (built / "07_REVISION_T1.md").is_file() and (built / "08_RESPUESTA_A_MUSE.md").is_file()
    # Las URLs del copy final en la revisión coinciden con las del CSV
    review = (built / "07_REVISION_T1.md").read_text(encoding="utf-8")
    for r in final:
        assert r["url"] in review
