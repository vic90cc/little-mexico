import importlib.util
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("pr", ROOT / "business/prioritization/prioritize.py")
pr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pr)


def test_weights_match_brief():
    assert pr.weights() == {"willingness_to_pay": 0.25, "observed_demand": 0.20, "differentiation": 0.15,
                            "addon_potential": 0.15, "engine_reuse": 0.10, "dev_cost_inverse": 0.10, "seasonality": 0.05}


def test_every_premium_world_is_ranked_once():
    cat = json.loads((ROOT / "business/catalog/catalog.json").read_text(encoding="utf-8"))
    premium = {w["world_id"] for w in cat["worlds"] if w["tier"] == "premium"}
    ids = [r["world_id"] for r in pr.rank()]
    assert sorted(ids) == sorted(premium) and len(ids) == len(set(ids))


def test_scores_in_range_and_sorted():
    s = [r["score"] for r in pr.rank()]
    assert all(0 <= x <= 100 for x in s) and s == sorted(s, reverse=True)


def test_no_demand_evidence_is_claimed_yet():
    assert not any(r["has_demand_evidence"] for r in pr.rank())
    assert "HIPÓTESIS" in pr.render()


def test_generated_doc_is_up_to_date():
    assert (ROOT / "business/WORLD_PRIORITIZATION.md").read_text(encoding="utf-8") == pr.render()
