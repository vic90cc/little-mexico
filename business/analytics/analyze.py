#!/usr/bin/env python3
"""Análisis reproducible del embudo de validación (Fase 0).

Uso:
  python3 business/analytics/analyze.py                     # datos REALES (experiment_metrics.csv)
  python3 business/analytics/analyze.py --synthetic         # datos SINTÉTICOS de tests/fixtures

Reglas:
- Nunca mezcla datos reales y sintéticos: los sintéticos viven en tests/ y la salida se etiqueta.
- Sin datos reales, lo dice; no inventa métricas.
- Divisiones entre cero devuelven None ("n/d"), no 0.
"""
from __future__ import annotations

import argparse
import csv
import pathlib
from collections import defaultdict

ROOT = pathlib.Path(__file__).resolve().parents[2]
REAL = ROOT / "business/analytics/experiment_metrics.csv"
SYNTH = ROOT / "tests/fixtures/synthetic_metrics.csv"
NUMERIC = ["spend_usd", "impressions", "clicks", "visits", "leads", "world_selections",
           "checkout_started", "paid_households", "orders", "revenue_usd", "refunds_usd"]
REQUIRED = ["date_start", "date_end", "campaign_id", "creative_id", "segment", "message_variant", "offer_id",
            "locale", "geo", "spend_usd", "impressions", "clicks", "visits", "leads", "world_selections",
            "checkout_started", "paid_households", "orders", "revenue_usd", "refunds_usd", "attribution_notes"]


class DataError(ValueError):
    pass


def ratio(a: float, b: float) -> float | None:
    return None if not b else a / b


def load(path: pathlib.Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        missing = [c for c in REQUIRED if c not in (reader.fieldnames or [])]
        if missing:
            raise DataError(f"columnas faltantes: {missing}")
        rows = []
        for n, r in enumerate(reader, start=2):
            for c in NUMERIC:
                try:
                    r[c] = float(r[c] or 0)
                except ValueError as e:
                    raise DataError(f"línea {n}: {c} no numérico") from e
                if r[c] < 0:
                    raise DataError(f"línea {n}: {c} negativo")
            if r["clicks"] > r["impressions"]:
                raise DataError(f"línea {n}: clicks > impressions")
            if r["paid_households"] > r["visits"]:
                raise DataError(f"línea {n}: paid_households > visits")
            if "SINTETICO" in (r.get("attribution_notes") or "").upper() and path.resolve() == REAL.resolve():
                raise DataError(f"línea {n}: dato sintético en el CSV real")
            rows.append(r)
        return rows


def metrics(rows: list[dict]) -> dict:
    t = {c: sum(r[c] for r in rows) for c in NUMERIC}
    return {
        **t,
        "ctr": ratio(t["clicks"], t["impressions"]),
        "cpc": ratio(t["spend_usd"], t["clicks"]),
        "visit_to_lead": ratio(t["leads"], t["visits"]),
        "cpl": ratio(t["spend_usd"], t["leads"]),
        "lead_to_paid": ratio(t["paid_households"], t["leads"]),
        "cac": ratio(t["spend_usd"], t["paid_households"]),
        "net_revenue": t["revenue_usd"] - t["refunds_usd"],
        # Modelo v2 (compras únicas): valor por pedido y por comprador, no MRR.
        "aov": ratio(t["revenue_usd"] - t["refunds_usd"], t["orders"]),
        "arppu": ratio(t["revenue_usd"] - t["refunds_usd"], t["paid_households"]),
        "orders_per_buyer": ratio(t["orders"], t["paid_households"]),
        "worlds_per_lead": ratio(t["world_selections"], t["leads"]),
    }


# ---------- Escalera de evidencia y decisión (VALIDATION_PLAN §0 y §4, D-031) ----------
# Umbrales de tráfico «razonable» por prueba (HIPÓTESIS del plan, no benchmarks).
MIN_CLICKS_REASONABLE = 100
MIN_LEADS_REASONABLE = 20
GO_HOUSEHOLDS = 5


def evidence_level(clicks: int, leads: int, verified_households: int) -> str:
    """Nivel más alto alcanzado. Solo los hogares verificados por el procesador son evidencia de pago."""
    if verified_households > 0:
        return "pago_o_reserva_verificada"
    if leads > 0:
        return "intencion_registro"
    if clicks > 0:
        return "interes_clics"
    return "sin_datos"


def decide(tests: list[dict]) -> dict:
    """tests: una entrada por prueba con clicks, leads y verified_households (reservas vigentes y únicas
    del registro del procesador + compras reales; nunca reembolsadas, duplicadas ni de conocidos).

    - GO_VERTICAL_SLICE: ≥ 5 hogares verificados. Habilita SOLO considerar un vertical slice (con
      aprobación del fundador), no los 13 mundos.
    - INCONCLUSO: tráfico insuficiente; nunca se clasifica STOP por falta de tráfico.
    - PIVOT: hubo tráfico razonable y registros, pero no 5 hogares; se cambia una hipótesis.
    - STOP_O_PAUSA: dos o más pruebas razonables sin ningún hogar verificado ni registros convincentes.
    """
    households = sum(t.get("verified_households", 0) for t in tests)
    reasonable = [t for t in tests if t.get("clicks", 0) >= MIN_CLICKS_REASONABLE]
    if households >= GO_HOUSEHOLDS:
        return {"decision": "GO_VERTICAL_SLICE", "hogares": households,
                "alcance": "solo considerar un vertical slice; requiere aprobación del fundador; no autoriza los 13 mundos"}
    if not reasonable:
        return {"decision": "INCONCLUSO", "hogares": households,
                "motivo": f"tráfico insuficiente (< {MIN_CLICKS_REASONABLE} clics por prueba): no es STOP"}
    strong_intent = any(t.get("leads", 0) >= MIN_LEADS_REASONABLE for t in reasonable)
    if len(reasonable) >= 2 and households == 0 and not strong_intent:
        return {"decision": "STOP_O_PAUSA", "hogares": 0, "motivo": "dos pruebas razonables sin pagos ni registros convincentes"}
    return {"decision": "PIVOT", "hogares": households,
            "motivo": "hay tráfico pero no 5 hogares: cambiar una sola hipótesis (mensaje, oferta o precio) e iterar"}


def by(rows: list[dict], key: str) -> dict[str, dict]:
    groups: dict[str, list] = defaultdict(list)
    for r in rows:
        groups[r[key]].append(r)
    return {k: metrics(v) for k, v in sorted(groups.items())}


def fmt(v, kind="num") -> str:
    if v is None:
        return "n/d"
    if kind == "pct":
        return f"{v * 100:.2f}%"
    if kind == "usd":
        return f"${v:,.2f}"
    return f"{v:,.0f}"


def report(rows: list[dict], label: str) -> str:
    out = [f"# Embudo de validación — DATOS {label}", ""]
    if not rows:
        out.append("Sin filas. No hay datos reales todavía: ninguna campaña se ha lanzado.")
        return "\n".join(out)
    cols = ["grupo", "gasto", "impr.", "clics", "CTR", "CPC", "leads", "visita→lead", "CPL", "pagos", "CAC", "AOV", "ARPPU"]
    out.append("| " + " | ".join(cols) + " |")
    out.append("|" + "---|" * len(cols))
    sections = {"TOTAL": metrics(rows),
                **{f"mensaje {k}": v for k, v in by(rows, "message_variant").items()},
                **{f"oferta {k}": v for k, v in by(rows, "offer_id").items()},
                **{f"creativo {k}": v for k, v in by(rows, "creative_id").items()}}
    for name, m in sections.items():
        out.append("| " + " | ".join([name, fmt(m["spend_usd"], "usd"), fmt(m["impressions"]), fmt(m["clicks"]),
                                      fmt(m["ctr"], "pct"), fmt(m["cpc"], "usd"), fmt(m["leads"]),
                                      fmt(m["visit_to_lead"], "pct"), fmt(m["cpl"], "usd"),
                                      fmt(m["paid_households"]), fmt(m["cac"], "usd"),
                                      fmt(m["aov"], "usd"), fmt(m["arppu"], "usd")]) + " |")
    t = metrics(rows)
    d = decide([{"clicks": t["clicks"], "leads": t["leads"], "verified_households": t["paid_households"]}])
    out += ["", f"Nivel de evidencia: **{evidence_level(t['clicks'], t['leads'], t['paid_households'])}** · decisión sugerida: **{d['decision']}** ({d.get('motivo') or d.get('alcance')})",
            "", "Nota: impresiones, clics y registros ≠ validación de pago. Las reservas reembolsables cuentan como hogares solo si el "
            "procesador las confirma (`tools/reservations/stripe_ledger.py`) y no son ingresos. Solo pagos o reservas vigentes "
            "y no reembolsados cuentan para el gate (VALIDATION_PLAN.md §4)."]
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true", help="usar dataset sintético de pruebas")
    a = ap.parse_args()
    path, label = (SYNTH, "SINTÉTICOS (no reales)") if a.synthetic else (REAL, "REALES")
    print(report(load(path), label))


if __name__ == "__main__":
    main()
