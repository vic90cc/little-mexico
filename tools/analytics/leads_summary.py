#!/usr/bin/env python3
"""Resumen AGREGADO de registros de la beta a partir del CSV exportado de Netlify Forms (D-037).

  python3 tools/analytics/leads_summary.py private/netlify/beta-padres.csv [--known private/known.txt]

- Lee solo los campos que envía la landing (email, interest, worlds, pay_pref, msg, offer, utm_campaign,
  utm_content, lang). Ignora cualquier otra columna de la exportación.
- Deduplica por hash del correo (un hogar = un registro) y excluye la lista privada de conocidos
  (familia, amistades, el fundador, pruebas), igual que stripe_ledger.py.
- Imprime solo conteos: nunca correos ni filas individuales. El CSV debe vivir en private/ (fuera de git).
"""
from __future__ import annotations

import argparse
import collections
import csv
import hashlib
import json
import pathlib
import sys


def hkey(email: str) -> str:
    return hashlib.sha256(email.strip().lower().encode()).hexdigest()[:16]


def load_known(path: pathlib.Path | None) -> set[str]:
    if not path:
        return set()
    out = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            out.add(hkey(line) if "@" in line else line.lower())
    return out


def summarize(rows: list[dict], known: set[str]) -> dict:
    seen: set[str] = set()
    c = {k: collections.Counter() for k in ("utm_content", "utm_campaign", "lang", "msg", "offer", "interest", "pay_pref", "worlds")}
    total = dup = known_n = test_n = 0
    for r in rows:
        r = {k.strip().lower(): (v or "").strip() for k, v in r.items() if k}
        email = r.get("email", "")
        if not email:
            continue
        total += 1
        h = hkey(email)
        if h in seen:
            dup += 1
            continue
        seen.add(h)
        if h in known:
            known_n += 1
            continue
        if email.lower().endswith(("@example.com", "@example.org", ".test")) or r.get("utm_content", "").startswith("prueba"):
            test_n += 1
            continue
        for k in ("utm_content", "utm_campaign", "lang", "msg", "offer", "interest", "pay_pref"):
            c[k][r.get(k) or "(vacío)"] += 1
        for w in filter(None, (r.get("worlds") or "").replace(";", ",").split(",")):
            c["worlds"][w.strip()] += 1
    independent = sum(c["lang"].values())
    return {"registros_en_archivo": total, "duplicados_mismo_correo": dup, "conocidos_excluidos": known_n,
            "pruebas_excluidas": test_n, "hogares_registrados_independientes": independent,
            **{f"por_{k}": dict(v.most_common()) for k, v in c.items()},
            "nota": "Registros = intención declarada, NO validación de pago (D-031)."}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("csv", type=pathlib.Path)
    ap.add_argument("--known", type=pathlib.Path)
    a = ap.parse_args(argv)
    with a.csv.open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    print(json.dumps(summarize(rows, load_known(a.known)), ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
