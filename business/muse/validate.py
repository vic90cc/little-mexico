#!/usr/bin/env python3
"""Valida archivos que llegan de Muse antes de usarlos.

  python3 business/muse/validate.py <archivo.csv|archivo.json> [...]
Sale con código 1 si algún archivo no cumple. Reglas en business/muse/README.md.
"""
import csv
import json
import pathlib
import re
import sys

EVIDENCE = {"opinion", "intent", "signup", "paid_reservation", "sale"}
GO_EVIDENCE = {"paid_reservation", "sale"}
FORBIDDEN_COL = re.compile(r"^(child|kid|nino|niño|hijo|hija|minor)_|(^|_)(email|phone|telefono|teléfono|name|nombre|address|direccion)$", re.I)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\+?\d[\d\s().-]{8,}\d")
ROOT = pathlib.Path(__file__).resolve().parents[2]


def _known_ids() -> tuple[set, set, set]:
    cat = json.loads((ROOT / "business/catalog/catalog.json").read_text(encoding="utf-8"))
    exp = json.loads((ROOT / "business/experiments/experiments.json").read_text(encoding="utf-8"))
    offers = {o["offer_id"] for o in exp["offers"].values()} if isinstance(exp["offers"], dict) else {o["offer_id"] for o in exp["offers"]}
    return {w["world_id"] for w in cat["worlds"]}, {p["product_id"] for p in cat["products"]}, offers


def _text_errors(where: str, value: str) -> list[str]:
    errs = []
    if EMAIL.search(value):
        errs.append(f"{where}: contiene un correo (solo datos agregados)")
    if PHONE.search(value) and not re.fullmatch(r"[\d\s.,-]+", value.strip()):
        errs.append(f"{where}: parece contener un teléfono")
    return errs


def validate_rows(rows: list[dict], header: list[str], name: str) -> list[str]:
    errs = []
    worlds, products, offers = _known_ids()
    for col in header:
        if FORBIDDEN_COL.search(col):
            errs.append(f"{name}: columna prohibida '{col}'")
    if "evidence_type" not in header:
        errs.append(f"{name}: falta la columna evidence_type")
    if "source" not in header:
        errs.append(f"{name}: falta la columna source")
    for i, r in enumerate(rows, 2):
        if r.get("evidence_type") not in EVIDENCE:
            errs.append(f"{name}:{i}: evidence_type inválido '{r.get('evidence_type')}'")
        for k, v in r.items():
            errs += _text_errors(f"{name}:{i}:{k}", v or "")
            if v and v.startswith("SYN-"):
                errs.append(f"{name}:{i}: dato sintético fuera de tests/fixtures")
        for col, known in (("world_id", worlds), ("related_world_id", worlds), ("product_id", products), ("offer_id", offers)):
            if r.get(col) and r[col] not in known:
                errs.append(f"{name}:{i}: {col} desconocido '{r[col]}'")
        if r.get("evidence_type") not in GO_EVIDENCE:
            for col in ("paid_reservations", "paid_households", "sales", "revenue_usd"):
                if r.get(col) not in (None, "", "0", "0.0", "0.00"):
                    errs.append(f"{name}:{i}: {col}>0 requiere evidence_type paid_reservation o sale")
    return errs


def validate_json(data: dict, name: str) -> list[str]:
    errs = []
    worlds, products, offers = _known_ids()
    for k in ("date", "source", "recommendation", "evidence", "requires_founder_approval"):
        if k not in data:
            errs.append(f"{name}: falta '{k}'")
    if data.get("requires_founder_approval") is not True:
        errs.append(f"{name}: requires_founder_approval debe ser true")
    if not data.get("evidence"):
        errs.append(f"{name}: una recomendación sin evidencia no se acepta")
    for e in data.get("evidence", []):
        if e.get("evidence_type") not in EVIDENCE:
            errs.append(f"{name}: evidence_type inválido '{e.get('evidence_type')}'")
    aff = data.get("affected", {})
    for key, known in (("world_ids", worlds), ("product_ids", products), ("offer_ids", offers)):
        for x in aff.get(key, []):
            if x not in known:
                errs.append(f"{name}: {key} desconocido '{x}'")
    errs += _text_errors(name, json.dumps(data, ensure_ascii=False))
    return errs


def validate_file(path: pathlib.Path) -> list[str]:
    if path.suffix == ".json":
        return validate_json(json.loads(path.read_text(encoding="utf-8")), path.name)
    with path.open(encoding="utf-8") as f:
        rd = csv.DictReader(f)
        rows = list(rd)
        return validate_rows(rows, rd.fieldnames or [], path.name)


def main(argv: list[str]) -> int:
    files = [pathlib.Path(a) for a in argv if pathlib.Path(a).is_file()]
    bad = 0
    for p in files:
        errs = validate_file(p)
        print(f"{'OK ' if not errs else 'ERR'} {p}")
        for e in errs:
            print(f"    {e}")
        bad += bool(errs)
    if not files:
        print("Sin archivos que validar.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
