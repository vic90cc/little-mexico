import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("scenarios", ROOT / "business/finops/scenarios.py")
sc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sc)

BASE = {"scenario": "x", "mix_single": "1", "mix_explorer_bundle": "0", "mix_family_bundle": "0",
        "mix_adventures_collection": "0", "mix_grand_collection": "0", "store_fee_pct": "0.15",
        "refund_rate": "0", "variable_cost_usd_per_order": "0", "repeat_rate": "0", "repeat_orders": "0",
        "repeat_order_usd": "0", "cac_usd": "10", "fx_mxn_per_usd": "18", "new_buyers_per_month": "1",
        "fixed_costs_mxn_month": "0", "notes": ""}


def by_name():
    return {m["scenario"]: m for m in sc.load()}


def test_prices_come_from_catalog():
    assert sc.prices()["single"] == 4.99 and sc.prices()["grand_collection"] == 39.99


def test_reproduces_brief_example_single_world_does_not_recover_cac():
    m = by_name()["brief_ejemplo"]
    assert m["net_per_single_usd"] == pytest.approx(4.24, abs=0.01)
    assert m["contribution_after_cac_usd"] < 0
    assert m["singles_to_recover_cac"] == 3


def test_family_bundle_first_order_and_repeat():
    row = dict(BASE, mix_single="0", mix_family_bundle="1", repeat_rate="0.5", repeat_orders="1", repeat_order_usd="4.99")
    m = sc.compute(row)
    assert m["first_aov_usd"] == pytest.approx(12.99)
    assert m["orders_per_buyer"] == pytest.approx(1.5)
    assert m["arppu_usd"] == pytest.approx(12.99 + 2.495)


def test_refunds_and_variable_costs_reduce_net():
    m = sc.compute(dict(BASE, refund_rate="0.1", variable_cost_usd_per_order="0.5"))
    assert m["net_per_buyer_usd"] == pytest.approx(4.99 * 0.85 * 0.9 - 0.5)


def test_mix_must_sum_to_one():
    with pytest.raises(ValueError):
        sc.compute(dict(BASE, mix_single="0.5"))


def test_negative_contribution_gives_no_breakeven():
    assert sc.compute(BASE)["breakeven_buyers_month"] is None


def test_scenarios_ordered_conservative_to_optimistic():
    m = by_name()
    assert m["conservador"]["contribution_after_cac_usd"] < m["base"]["contribution_after_cac_usd"] < m["optimista"]["contribution_after_cac_usd"]


def test_no_subscription_inputs_remain():
    header = (ROOT / "business/finops/scenario_inputs.csv").read_text(encoding="utf-8").splitlines()[0]
    assert "month" not in header.replace("mxn_month", "").replace("per_month", "")
