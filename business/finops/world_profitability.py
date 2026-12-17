#!/usr/bin/env python3
"""Rentabilidad por mundo (HIPÓTESIS hasta que actual_units tenga ventas reales de tienda).

Edita business/finops/world_profitability.csv y ejecuta:
  python3 business/finops/world_profitability.py
actual_units vacío = sin datos (nunca se trata como 0 ventas reales).
"""
import csv
import math
import pathlib

INPUTS = pathlib.Path(__file__).with_name("world_profitability.csv")


def compute(r: dict) -> dict:
    n = lambda k: float(r[k]) if r[k] not in ("", None) else 0.0
    hours = n("dev_hours") + n("test_hours")
    cost = hours * n("hourly_value_usd") + n("art_usd") + n("audio_usd") + n("cultural_review_usd") + n("maintenance_usd_year")
    net_unit = n("price_usd") * (1 - n("store_fee_pct")) * (1 - n("refund_rate"))
    units = None if r["actual_units"] in ("", None) else int(r["actual_units"])
    revenue = None if units is None else units * net_unit
    return {
        "world_id": r["world_id"],
        "hours": hours,
        "first_year_cost_usd": cost,
        "net_per_unit_usd": net_unit,
        "breakeven_units": (math.ceil(cost / net_unit - 1e-9) if cost > 0 else 0) if net_unit > 0 else None,
        "actual_units": units,
        "net_revenue_usd": revenue,
        "margin_usd": None if revenue is None else revenue - cost,
    }


def load() -> list[dict]:
    with INPUTS.open(encoding="utf-8") as f:
        return [compute(r) for r in csv.DictReader(f)]


def main() -> None:
    print("RENTABILIDAD POR MUNDO — HIPÓTESIS (ventas reales: solo si actual_units tiene datos de la tienda)")
    f = lambda v, d=2: "sin datos" if v is None else f"{v:,.{d}f}"
    print(f"{'mundo':<28}{'horas':>7}{'costo 1er año':>15}{'neto/unidad':>13}{'equilibrio':>12}{'vendidas':>11}{'margen':>11}")
    for m in load():
        print(f"{m['world_id']:<28}{m['hours']:>7.0f}{f(m['first_year_cost_usd']):>15}{f(m['net_per_unit_usd']):>13}"
              f"{f(m['breakeven_units'],0):>12}{f(m['actual_units'],0):>11}{f(m['margin_usd']):>11}")


if __name__ == "__main__":
    main()
