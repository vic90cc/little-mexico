#!/usr/bin/env python3
"""Escenarios de economía unitaria para COMPRAS ÚNICAS (HIPÓTESIS, no pronóstico).

Edita business/finops/scenario_inputs.csv y ejecuta:
  python3 business/finops/scenarios.py
Los precios salen de business/catalog/catalog.json (price_tiers, USD).
Sin MRR: el ingreso de un comprador es su primera orden + recompras.
"""
import csv
import json
import math
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
INPUTS = HERE / "scenario_inputs.csv"
CATALOG = HERE.parent / "catalog" / "catalog.json"
TIERS = ["single", "explorer_bundle", "family_bundle", "adventures_collection", "grand_collection"]


def prices() -> dict:
    t = json.loads(CATALOG.read_text(encoding="utf-8"))["price_tiers"]
    return {k: float(t[k]["USD"]) for k in TIERS}


def compute(r: dict, price: dict | None = None) -> dict:
    price = price or prices()
    p = {k: float(v) for k, v in r.items() if k not in ("scenario", "notes")}
    mix = {k: p[f"mix_{k}"] for k in TIERS}
    if abs(sum(mix.values()) - 1) > 1e-6:
        raise ValueError(f"{r['scenario']}: la mezcla de primera compra debe sumar 1")
    keep = (1 - p["store_fee_pct"]) * (1 - p["refund_rate"])
    first_aov = sum(mix[k] * price[k] for k in TIERS)
    repeat_gross = p["repeat_rate"] * p["repeat_orders"] * p["repeat_order_usd"]
    orders_per_buyer = 1 + p["repeat_rate"] * p["repeat_orders"]
    gross_per_buyer = first_aov + repeat_gross  # ARPPU bruto (vida del comprador)
    net_per_buyer = gross_per_buyer * keep - p["variable_cost_usd_per_order"] * orders_per_buyer
    contrib_after_cac = net_per_buyer - p["cac_usd"]
    net_single = price["single"] * keep - p["variable_cost_usd_per_order"]
    fx = p["fx_mxn_per_usd"]
    monthly_contrib_mxn = p["new_buyers_per_month"] * contrib_after_cac * fx - p["fixed_costs_mxn_month"]
    return {
        "scenario": r["scenario"],
        "first_aov_usd": first_aov,
        "orders_per_buyer": orders_per_buyer,
        "arppu_usd": gross_per_buyer,
        "net_per_buyer_usd": net_per_buyer,
        "contribution_after_cac_usd": contrib_after_cac,
        "net_per_single_usd": net_single,
        "singles_to_recover_cac": math.ceil(p["cac_usd"] / net_single - 1e-9) if net_single > 0 else None,
        "gross_mxn_month": p["new_buyers_per_month"] * gross_per_buyer * fx,
        "contribution_minus_fixed_mxn_month": monthly_contrib_mxn,
        "breakeven_buyers_month": (p["fixed_costs_mxn_month"] / (contrib_after_cac * fx)) if contrib_after_cac > 0 else None,
    }


def load() -> list[dict]:
    price = prices()
    with INPUTS.open(encoding="utf-8") as f:
        return [compute(r, price) for r in csv.DictReader(f)]


def main() -> None:
    print("ESCENARIOS HIPOTÉTICOS DE COMPRA ÚNICA — no son pronósticos ni resultados")
    hdr = ("escenario", "AOV 1ª", "órd/comp", "ARPPU", "neto/comp", "neto-CAC", "mundos p/CAC", "contrib-fijos MXN/mes", "equilibrio comp/mes")
    print(f"{hdr[0]:<14}{hdr[1]:>8}{hdr[2]:>9}{hdr[3]:>8}{hdr[4]:>10}{hdr[5]:>10}{hdr[6]:>13}{hdr[7]:>23}{hdr[8]:>21}")
    f = lambda v, d=2: "n/d" if v is None else f"{v:,.{d}f}"
    for m in load():
        print(f"{m['scenario']:<14}{f(m['first_aov_usd']):>8}{f(m['orders_per_buyer']):>9}{f(m['arppu_usd']):>8}"
              f"{f(m['net_per_buyer_usd']):>10}{f(m['contribution_after_cac_usd']):>10}{f(m['singles_to_recover_cac'],0):>13}"
              f"{f(m['contribution_minus_fixed_mxn_month'],0):>23}{f(m['breakeven_buyers_month'],1):>21}")
    print("Nota: 'mundos p/CAC' = compras de un mundo individual necesarias para recuperar el CAC.")


if __name__ == "__main__":
    main()
