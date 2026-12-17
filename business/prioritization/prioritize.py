#!/usr/bin/env python3
"""Matriz de priorización de mundos premium (HIPÓTESIS hasta que haya demanda observada).

  python3 business/prioritization/prioritize.py          # imprime el ranking
  python3 business/prioritization/prioritize.py --write  # regenera business/WORLD_PRIORITIZATION.md
El ranking es una propuesta: cambiar el roadmap requiere aprobación del fundador.
"""
import csv
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
CATALOG = HERE.parent / "catalog" / "catalog.json"
OUT = HERE.parent / "WORLD_PRIORITIZATION.md"


def weights() -> dict:
    w = json.loads((HERE / "weights.json").read_text(encoding="utf-8"))["weights"]
    if abs(sum(w.values()) - 1) > 1e-9:
        raise ValueError("los pesos deben sumar 1")
    return w


def rank() -> list[dict]:
    w = weights()
    titles = {x["world_id"]: x["title"]["es"] for x in json.loads(CATALOG.read_text(encoding="utf-8"))["worlds"]}
    rows = []
    with (HERE / "world_scores.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["world_id"] not in titles:
                raise ValueError(f"mundo desconocido: {r['world_id']}")
            vals = {k: float(r[k]) for k in w}
            if any(not 0 <= v <= 5 for v in vals.values()):
                raise ValueError(f"{r['world_id']}: puntajes fuera de 0-5")
            rows.append({"world_id": r["world_id"], "title": titles[r["world_id"]],
                         "score": round(sum(vals[k] * w[k] for k in w) / 5 * 100, 1),
                         "has_demand_evidence": vals["observed_demand"] > 0, **vals, "evidence": r["evidence"]})
    return sorted(rows, key=lambda x: (-x["score"], x["world_id"]))


def render() -> str:
    w = weights()
    rows = rank()
    lines = [
        "# Priorización de mundos (GENERADO — no editar a mano)",
        "",
        "Generado por `python3 business/prioritization/prioritize.py --write` a partir de `weights.json` y `world_scores.csv`.",
        "",
        "> **HIPÓTESIS.** Todavía no hay demanda observada (columna en 0 para todos). El ranking cambiará cuando lleguen selecciones de mundos de la landing, reservas o ventas reales. Cambiar el roadmap requiere aprobación del fundador.",
        "",
        "Pesos: " + ", ".join(f"{k} {int(v*100)}%" for k, v in w.items()) + ". Puntaje = suma ponderada (0–5) convertida a 0–100.",
        "",
        "| # | Mundo | Puntaje | Pago | Demanda | Difer. | Compras adic. | Reuso | Costo⁻¹ | Temporada | Evidencia |",
        "|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for i, r in enumerate(rows, 1):
        lines.append(f"| {i} | {r['title']} | {r['score']} | {r['willingness_to_pay']:.0f} | {r['observed_demand']:.0f} | "
                     f"{r['differentiation']:.0f} | {r['addon_potential']:.0f} | {r['engine_reuse']:.0f} | "
                     f"{r['dev_cost_inverse']:.0f} | {r['seasonality']:.0f} | {r['evidence']} |")
    return "\n".join(lines) + "\n"


def main() -> None:
    if "--write" in sys.argv:
        OUT.write_text(render(), encoding="utf-8")
        print(f"escrito {OUT}")
    for i, r in enumerate(rank(), 1):
        print(f"{i:>2}. {r['title']:<36}{r['score']:>6}")


if __name__ == "__main__":
    main()
