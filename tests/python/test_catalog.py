"""Contrato del catálogo comercial v2 (fuente única) y su uso en landing y manifiestos."""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parents[2]
CATALOG = json.loads((ROOT / "business/catalog/catalog.json").read_text(encoding="utf-8"))
EXPERIMENTS = json.loads((ROOT / "business/experiments/experiments.json").read_text(encoding="utf-8"))
PREMIUM = {w["world_id"] for w in CATALOG["worlds"] if w["tier"] == "premium"}


def test_catalog_js_matches_sources():
    js = (ROOT / "apps/landing/catalog.js").read_text(encoding="utf-8")
    cat = json.loads(re.search(r"window\.CATALOG = (\{.*?\});\nwindow\.EXPERIMENTS", js, re.S).group(1))
    exp = json.loads(re.search(r"window\.EXPERIMENTS = (\{.*\});", js, re.S).group(1))
    for w in cat["worlds"]:  # la ruta la agrega el build desde el manifiesto de recursos (D-022)
        w.pop("art")
    assert cat == CATALOG and exp == EXPERIMENTS, "ejecuta tools/landing/build_catalog_js.py"


def test_strategic_update_v2_prices():
    t = CATALOG["price_tiers"]
    assert t["single"] == {"USD": 4.99, "MXN": 89}
    assert t["explorer_bundle"] == {"USD": 8.99, "MXN": 159}
    assert t["family_bundle"] == {"USD": 12.99, "MXN": 229}
    assert t["adventures_collection"] == {"USD": 22.99, "MXN": 399}
    assert t["grand_collection"] == {"USD": 39.99, "MXN": 699}


def test_bundle_sizes_match_tiers():
    size = {"explorer_bundle": 2, "family_bundle": 3, "adventures_collection": 6, "grand_collection": 12}
    for p in CATALOG["products"]:
        if p["kind"] == "bundle":
            assert len(p["world_ids"]) == size[p["price_tier"]], p["product_id"]


def test_bundles_cost_less_than_singles():
    single = CATALOG["price_tiers"]["single"]
    for p in CATALOG["products"]:
        if p["kind"] == "bundle":
            for cur in ("USD", "MXN"):
                assert CATALOG["price_tiers"][p["price_tier"]][cur] < single[cur] * len(p["world_ids"]), p["product_id"]


def test_one_time_model_no_subscriptions_no_consumables():
    assert CATALOG["model"] == "one_time_purchases"
    assert CATALOG["rules"]["subscriptions_enabled"] is False
    assert CATALOG["rules"]["child_area_commerce"] is False
    assert CATALOG["subscription_experiment"]["exposed_in_app"] is False
    for p in CATALOG["products"]:
        assert p["type"] == "non_consumable" and p["kind"] in ("world", "bundle")


def test_nothing_is_released_so_nothing_is_sellable_today():
    for w in CATALOG["worlds"]:
        assert w["status"] != "released", "Fase 0: ningún mundo existe como contenido terminado"


def test_free_world_is_magical_village_and_never_sold():
    free = [w["world_id"] for w in CATALOG["worlds"] if w["tier"] == "free"]
    assert free == ["magical_village"]
    assert all("magical_village" not in p["world_ids"] for p in CATALOG["products"])


def test_every_premium_world_has_single_product_and_grand_has_all():
    singles = {p["world_ids"][0] for p in CATALOG["products"] if p["kind"] == "world"}
    assert singles == PREMIUM
    grand = next(p for p in CATALOG["products"] if p["price_tier"] == "grand_collection")
    assert set(grand["world_ids"]) == PREMIUM


def test_world_art_exists():
    js = (ROOT / "apps/landing/catalog.js").read_text(encoding="utf-8")
    cat = json.loads(re.search(r"window\.CATALOG = (\{.*?\});\nwindow\.EXPERIMENTS", js, re.S).group(1))
    for w in cat["worlds"]:
        assert w["art_id"] == f"world.{w['world_id']}.icon"
        assert (ROOT / "apps/landing" / w["art"]).exists(), w["art"]


def test_reservation_still_disabled_for_real_money():
    r = CATALOG["reservation"]
    assert r["enabled"] is False and r["requires_founder_approval"] is True and r["test_mode_only"] is True


def test_content_manifests_consistent_with_catalog():
    """Los manifiestos de contenido del prototipo deben corresponder al catálogo."""
    products = {p["product_id"]: p for p in CATALOG["products"]}
    tiers = {w["world_id"]: w["tier"] for w in CATALOG["worlds"]}
    manifests = list((ROOT / "apps/mobile/content/worlds").glob("*/world.json"))
    assert manifests
    for m in manifests:
        j = json.loads(m.read_text(encoding="utf-8"))
        wid = j["world_id"]
        assert wid in tiers, f"{wid} no está en el catálogo"
        assert j["access_type"] == tiers[wid]
        assert re.match(r"^\d+\.\d+\.\d+$", j["version"])
        titles = {w["world_id"]: w["title"] for w in CATALOG["worlds"]}
        assert j["title"] == titles[wid], f"título de {wid} difiere del catálogo"
        if j.get("product_id"):  # campo heredado: debe vender exactamente ese mundo
            assert products[j["product_id"]]["world_ids"] == [wid]


def test_experiments_cover_A_to_E():
    ids = [e["id"] for e in EXPERIMENTS["experiments"]]
    assert ids == ["EXP-A", "EXP-B", "EXP-C", "EXP-D", "EXP-E"]
    for m in EXPERIMENTS["messages"].values():
        assert set(m) == {"es", "en"} and all(set(v) == {"headline", "lead"} for v in m.values())
    assert EXPERIMENTS["offers"]["subopt"]["show_subscription_experiment"] is True


def test_messages_have_no_forbidden_claims():
    text = json.dumps(EXPERIMENTS, ensure_ascii=False).lower()
    for bad in ["garantiza", "guarantee", "para siempre", "forever", "100% privado", "mejora el aprendizaje",
                "últimas horas", "last chance", "solo hoy", "today only"]:
        assert bad not in text, bad
