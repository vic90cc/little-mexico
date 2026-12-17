#!/usr/bin/env python3
"""Genera apps/landing/catalog.js desde business/catalog/catalog.json y business/experiments/experiments.json.

La landing no hace peticiones de red (modo demo), así que los datos se incrustan como constantes.
Un test verifica que el archivo generado coincide con las fuentes.
"""
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import assets  # noqa: E402  (registro de recursos, D-022)

catalog = json.loads((ROOT / "business/catalog/catalog.json").read_text(encoding="utf-8"))
_manifest = assets.load()
for _w in catalog["worlds"]:  # el catálogo guarda art_id; la landing recibe la ruta resuelta
    _w["art"] = assets.web_src(_w["art_id"], assets.WORLD_ICON_PX, _manifest)  # variante ligera (ART-6)
experiments = json.loads((ROOT / "business/experiments/experiments.json").read_text(encoding="utf-8"))
out = ROOT / "apps/landing/catalog.js"
out.write_text(
    "// GENERADO por tools/landing/build_catalog_js.py. No editar a mano.\n"
    "window.CATALOG = " + json.dumps(catalog, ensure_ascii=False, indent=1) + ";\n"
    "window.EXPERIMENTS = " + json.dumps(experiments, ensure_ascii=False, indent=1) + ";\n",
    encoding="utf-8",
)
print(f"catalog.js generado ({len(catalog['worlds'])} mundos, {len(catalog['products'])} productos)")
