import importlib.util
import pathlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("wp", ROOT / "business/finops/world_profitability.py")
wp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wp)

ROW = {"world_id": "w", "dev_hours": "30", "hourly_value_usd": "15", "art_usd": "150", "audio_usd": "60",
       "cultural_review_usd": "100", "test_hours": "6", "maintenance_usd_year": "25", "price_usd": "4.99",
       "store_fee_pct": "0.15", "refund_rate": "0", "actual_units": "", "notes": ""}


def test_cost_and_breakeven():
    m = wp.compute(ROW)
    assert m["first_year_cost_usd"] == pytest.approx(36 * 15 + 335)
    assert m["net_per_unit_usd"] == pytest.approx(4.2415)
    assert m["breakeven_units"] == 207  # ceil(875 / 4.2415)


def test_missing_sales_are_not_zero():
    m = wp.compute(ROW)
    assert m["actual_units"] is None and m["net_revenue_usd"] is None and m["margin_usd"] is None


def test_actual_sales_margin():
    m = wp.compute(dict(ROW, actual_units="300"))
    assert m["margin_usd"] == pytest.approx(300 * 4.2415 - 875)


def test_zero_cash_cost_breaks_even_at_zero_units():
    assert wp.compute(dict(ROW, hourly_value_usd="0", art_usd="0", audio_usd="0", cultural_review_usd="0", maintenance_usd_year="0"))["breakeven_units"] == 0


def test_repository_rows_have_no_invented_sales():
    assert all(m["actual_units"] is None for m in wp.load())
