#!/usr/bin/env python3
"""Registro de recursos gráficos de Little México (D-022).

El código nunca usa rutas de arte directamente: usa un `asset_id` estable
(p. ej. `character.milo.main`, `vocab.sol`, `world.mexican_kitchen.icon`) que
`content/art/asset_manifest.json` resuelve a un archivo. Así, un paquete gráfico
externo (Little México Art Pack) reemplaza placeholders sin tocar la lógica.

Uso:
  python3 tools/art/assets.py sync                 # regenera asset_paths.js, rutas en index.html y copia a la landing
  python3 tools/art/assets.py check                # verifica que todo id usado exista y tenga archivo
  python3 tools/art/assets.py report               # tabla de slots: placeholder / final / faltante
  python3 tools/art/assets.py import <carpeta|zip>          # valida el Art Pack (no cambia nada)
  python3 tools/art/assets.py import <carpeta|zip> --apply  # lo integra y regenera lo derivado

Solo biblioteca estándar (sin Pillow) para que funcione en cualquier Mac.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import shutil
import struct
import sys
import tempfile
import zipfile
import zlib

ROOT = pathlib.Path(__file__).resolve().parents[2]
MANIFEST = ROOT / "content/art/asset_manifest.json"
ART_DIR = "content/art"
LANDING_ART = "apps/landing/assets/art"
PATHS_JS = ROOT / "content/art/asset_paths.js"
LANDING_HTML = ROOT / "apps/landing/index.html"
FORMATS = ("png", "svg")
STRIP_PNG_CHUNKS = {b"tEXt", b"zTXt", b"iTXt", b"eXIf", b"tIME"}
PACK_FIELDS = ("pack_version", "created", "tool", "rights_note")
ID_RE = re.compile(r"^[a-z0-9_]+(\.[a-z0-9_]+)+$")


# ---------- manifiesto ----------

def load(path: pathlib.Path = MANIFEST) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def slots(m: dict) -> dict:
    return {s["id"]: s for s in m["slots"]}


def resolve(asset_id: str, m: dict | None = None) -> str:
    """Ruta relativa a la raíz del repo del archivo vigente del slot."""
    s = slots(m or load()).get(asset_id)
    if s is None:
        raise KeyError(f"asset_id desconocido: {asset_id}")
    if not s.get("file"):
        raise FileNotFoundError(f"{asset_id}: el slot aún no tiene archivo (espera el Art Pack)")
    return s["file"]


def landing_src(asset_id: str, m: dict | None = None) -> str:
    """Ruta servida por la landing (content/art/X → assets/art/X)."""
    f = resolve(asset_id, m)
    if not f.startswith(ART_DIR + "/"):
        raise ValueError(f"{asset_id}: el archivo debe vivir bajo {ART_DIR}/")
    return "assets/art/" + f[len(ART_DIR) + 1:]


# ---------- inspección de archivos ----------

def png_info(data: bytes) -> dict:
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("no es un PNG válido")
    pos, chunks, info = 8, [], {}
    while pos + 8 <= len(data):
        n, typ = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        chunks.append(typ)
        if typ == b"IHDR":
            w, h, _depth, ctype = struct.unpack(">IIBB", body[:10])
            info.update(width=w, height=h, color_type=ctype)
        pos += 12 + n
        if typ == b"IEND":
            break
    if "width" not in info:
        raise ValueError("PNG sin cabecera IHDR")
    info["alpha"] = info["color_type"] in (4, 6) or b"tRNS" in chunks
    info["metadata"] = sorted({c.decode() for c in chunks if c in STRIP_PNG_CHUNKS})
    return info


def strip_png_metadata(data: bytes) -> bytes:
    out, pos = bytearray(data[:8]), 8
    while pos + 8 <= len(data):
        n, typ = struct.unpack(">I4s", data[pos:pos + 8])
        end = pos + 12 + n
        if typ not in STRIP_PNG_CHUNKS:
            out += data[pos:end]
        pos = end
        if typ == b"IEND":
            break
    return bytes(out)


SVG_FORBIDDEN = [
    (re.compile(r"<script", re.I), "contiene <script>"),
    (re.compile(r"\son[a-z]+\s*=", re.I), "contiene manejadores de eventos (on*=)"),
    (re.compile(r"javascript:", re.I), "contiene javascript:"),
    (re.compile(r"<foreignObject", re.I), "contiene <foreignObject>"),
    (re.compile(r"(?:href|src)\s*=\s*[\"'](?!#|data:)", re.I), "referencia archivos o URLs externas"),
    (re.compile(r"@import|url\(\s*[\"']?(?!#|data:)", re.I), "CSS con recursos externos"),
]


def svg_problems(text: str) -> list[str]:
    errs = [msg for rx, msg in SVG_FORBIDDEN if rx.search(text)]
    if "<svg" not in text:
        errs.append("no es un SVG")
    elif not re.search(r"viewBox\s*=", text):
        errs.append("falta viewBox")
    return errs


def svg_aspect(text: str) -> float | None:
    mt = re.search(r'viewBox\s*=\s*["\']\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)', text)
    return float(mt.group(1)) / float(mt.group(2)) if mt else None


def check_file(slot: dict, name: str, data: bytes) -> list[str]:
    """Problemas de un archivo del Art Pack frente al spec de su slot."""
    spec, errs = slot["spec"], []
    ext = name.rsplit(".", 1)[-1].lower()
    if ext not in spec["formats"]:
        return [f"formato .{ext} no permitido (usa {', '.join(spec['formats'])})"]
    if len(data) > spec["max_kb"] * 1024:
        errs.append(f"pesa {len(data) // 1024} KB; máximo {spec['max_kb']} KB")
    want = spec["aspect"]
    if ext == "png":
        try:
            i = png_info(data)
        except ValueError as e:
            return [str(e)]
        if i["width"] < spec["min_width"]:
            errs.append(f"mide {i['width']}×{i['height']}; ancho mínimo {spec['min_width']} px")
        got = i["width"] / i["height"]
        if abs(got - want) / want > 0.02:
            errs.append(f"proporción {i['width']}×{i['height']} ({got:.3f}); se espera {spec['aspect_label']} ({want:.3f})")
        if spec["transparent"] and not i["alpha"]:
            errs.append("debe tener fondo transparente (canal alfa)")
        if spec.get("opaque") and i["alpha"]:
            errs.append("no debe tener transparencia")
    else:
        text = data.decode("utf-8", errors="replace")
        errs += svg_problems(text)
        a = svg_aspect(text)
        if a and abs(a - want) / want > 0.02:
            errs.append(f"viewBox con proporción {a:.3f}; se espera {spec['aspect_label']} ({want:.3f})")
    return errs


# ---------- Art Pack ----------

def _open_pack(src: pathlib.Path) -> tuple[pathlib.Path, tempfile.TemporaryDirectory | None]:
    if src.is_dir():
        return src, None
    if src.suffix.lower() != ".zip":
        raise SystemExit("El Art Pack debe ser una carpeta o un .zip")
    tmp = tempfile.TemporaryDirectory(prefix="artpack-")
    with zipfile.ZipFile(src) as z:
        for member in z.namelist():
            p = pathlib.PurePosixPath(member)
            if p.is_absolute() or ".." in p.parts:
                raise SystemExit(f"ZIP inseguro: {member}")
        z.extractall(tmp.name)
    root = pathlib.Path(tmp.name)
    inner = [p for p in root.iterdir() if not p.name.startswith((".", "__MACOSX"))]
    if len(inner) == 1 and inner[0].is_dir():  # zip con carpeta raíz
        root = inner[0]
    return root, tmp


def validate_pack(pack: pathlib.Path, m: dict) -> dict:
    """Devuelve {'ok': bool, 'meta': {...}, 'files': {id: path}, 'errors': [...], 'warnings': [...], 'missing_required': [...]}."""
    reg, errors, warnings, files = slots(m), [], [], {}
    meta_path = pack / "pack.json"
    meta = {}
    if not meta_path.is_file():
        errors.append("falta pack.json (pack_version, created, tool, rights_note)")
    else:
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            errors.append(f"pack.json inválido: {e}")
        for f in PACK_FIELDS:
            if not str(meta.get(f, "")).strip():
                errors.append(f"pack.json: falta «{f}»")
    for p in sorted(pack.rglob("*")):
        if not p.is_file() or p.name in ("pack.json",) or p.name.startswith(".") or p.suffix.lower() in (".md", ".txt"):
            continue
        aid, ext = p.stem, p.suffix.lower().lstrip(".")
        if aid not in reg:
            errors.append(f"{p.name}: no corresponde a ningún asset_id del manifiesto")
            continue
        if aid in files:
            errors.append(f"{aid}: viene repetido ({files[aid].name} y {p.name})")
            continue
        probs = check_file(reg[aid], p.name, p.read_bytes())
        if ext == "png" and not probs:
            md = png_info(p.read_bytes())["metadata"]
            if md:
                warnings.append(f"{p.name}: metadatos {', '.join(md)} se eliminarán al integrar")
        errors += [f"{p.name}: {e}" for e in probs]
        files[aid] = p
    missing = [s["id"] for s in m["slots"] if s["required"] and s["id"] not in files and s["status"] != "final"]
    if missing:
        warnings.append(f"{len(missing)} slots requeridos seguirán con placeholder: {', '.join(missing)}")
    return {"ok": not errors and bool(files), "meta": meta, "files": files, "errors": errors,
            "warnings": warnings, "missing_required": missing}


def apply_pack(result: dict, m: dict, root: pathlib.Path = ROOT) -> list[str]:
    """Copia los archivos válidos a content/art/final/<grupo>/<id>.<ext> y actualiza el manifiesto (en memoria)."""
    reg, changed = slots(m), []
    for aid, p in result["files"].items():
        s = reg[aid]
        ext = p.suffix.lower().lstrip(".")
        rel = f"{ART_DIR}/final/{s['group']}/{aid}.{ext}"
        dst = root / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        data = p.read_bytes()
        dst.write_bytes(strip_png_metadata(data) if ext == "png" else data)
        if s.get("file") and s["status"] == "placeholder":
            s.setdefault("placeholder_file", s["file"])
        s.update(file=rel, status="final", pack_version=result["meta"].get("pack_version"))
        changed.append(aid)
    m.setdefault("art_packs", []).append({k: result["meta"].get(k) for k in PACK_FIELDS} | {"slots": sorted(changed)})
    return changed


# ---------- derivados ----------

def write_paths_js(m: dict, out: pathlib.Path = PATHS_JS) -> None:
    paths = {s["id"]: s["file"] for s in m["slots"] if s.get("file")}
    out.write_text("// GENERADO por tools/art/assets.py desde asset_manifest.json. No editar a mano.\n"
                   "window.ASSET_PATHS = " + json.dumps(paths, indent=1, sort_keys=True) + ";\n", encoding="utf-8")


DATA_ASSET_RE = re.compile(r"<(img|link)\b[^>]*\bdata-asset=\"([^\"]+)\"[^>]*>")


def _dims(m: dict, aid: str, root: pathlib.Path) -> tuple[float, float] | None:
    f = root / resolve(aid, m)
    if f.suffix == ".png":
        i = png_info(f.read_bytes())
        return i["width"], i["height"]
    a = svg_aspect(f.read_text(encoding="utf-8"))
    return (a, 1.0) if a else None


def rewrite_html(html: str, m: dict, root: pathlib.Path = ROOT) -> str:
    """Pone src/href (y alto proporcional) de cada elemento con data-asset según el manifiesto."""
    def fix(mt: re.Match) -> str:
        tag, aid = mt.group(0), mt.group(2)
        src = landing_src(aid, m)
        attr = "href" if mt.group(1) == "link" else "src"
        tag = re.sub(rf'\b{attr}="[^"]*"', f'{attr}="{src}"', tag, count=1)
        if attr == "href":
            mime = "image/png" if src.endswith(".png") else "image/svg+xml"
            tag = re.sub(r'\btype="[^"]*"', f'type="{mime}"', tag, count=1)
        w = re.search(r'\bwidth="(\d+)"', tag)
        d = _dims(m, aid, root)
        if w and d and re.search(r'\bheight="\d+"', tag):
            tag = re.sub(r'\bheight="\d+"', f'height="{round(int(w.group(1)) * d[1] / d[0])}"', tag, count=1)
        return tag
    return DATA_ASSET_RE.sub(fix, html)


def sync(m: dict | None = None, root: pathlib.Path = ROOT) -> None:
    m = m or load()
    write_paths_js(m, root / "content/art/asset_paths.js")
    html = root / "apps/landing/index.html"
    html.write_text(rewrite_html(html.read_text(encoding="utf-8"), m, root), encoding="utf-8")
    dst = root / LANDING_ART
    for d in sorted((root / ART_DIR).iterdir()):
        if d.is_dir():
            shutil.copytree(d, dst / d.name, dirs_exist_ok=True)


def check(m: dict | None = None, root: pathlib.Path = ROOT) -> list[str]:
    m = m or load()
    errs, reg = [], slots(m)
    for s in m["slots"]:
        if not ID_RE.match(s["id"]):
            errs.append(f"{s['id']}: id con formato inválido")
        if s["required"] and not s.get("file"):
            errs.append(f"{s['id']}: requerido y sin archivo")
        if s.get("file") and not (root / s["file"]).is_file():
            errs.append(f"{s['id']}: no existe {s['file']}")
    cat = json.loads((root / "business/catalog/catalog.json").read_text(encoding="utf-8"))
    for w in cat["worlds"]:
        if w.get("art_id") not in reg:
            errs.append(f"catálogo {w['world_id']}: art_id {w.get('art_id')} no está en el manifiesto")
    html = (root / "apps/landing/index.html").read_text(encoding="utf-8")
    for aid in set(re.findall(r'data-asset="([^"]+)"', html)):
        if aid not in reg:
            errs.append(f"index.html usa {aid}, que no está en el manifiesto")
    return errs


def report(m: dict | None = None) -> str:
    m = m or load()
    rows = ["| asset_id | estado | requerido | formato | archivo |", "|---|---|---|---|---|"]
    for s in m["slots"]:
        st = s["status"] if s.get("file") else "faltante"
        rows.append(f"| {s['id']} | {st} | {'sí' if s['required'] else 'no'} | {'/'.join(s['spec']['formats'])} "
                    f"{s['spec']['aspect_label']} ≥{s['spec']['min_width']}px | {s.get('file') or '—'} |")
    return "\n".join(rows)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("sync"); sub.add_parser("check"); sub.add_parser("report")
    ip = sub.add_parser("import"); ip.add_argument("pack"); ip.add_argument("--apply", action="store_true")
    a = ap.parse_args(argv)
    if a.cmd == "sync":
        sync(); print("recursos sincronizados (asset_paths.js, index.html, landing)"); return 0
    if a.cmd == "check":
        errs = check()
        print("\n".join(errs) if errs else "manifiesto de recursos OK"); return 1 if errs else 0
    if a.cmd == "report":
        print(report()); return 0
    m = load()
    pack, tmp = _open_pack(pathlib.Path(a.pack))
    try:
        r = validate_pack(pack, m)
        for w in r["warnings"]:
            print("AVISO:", w)
        for e in r["errors"]:
            print("ERROR:", e)
        print(f"{len(r['files'])} archivos reconocidos; {len(r['errors'])} errores")
        if not r["ok"]:
            print("Art Pack RECHAZADO: no se cambió nada."); return 1
        if not a.apply:
            print("Validación OK (sin cambios). Repite con --apply para integrarlo."); return 0
        changed = apply_pack(r, m)
        MANIFEST.write_text(json.dumps(m, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    finally:
        if tmp:
            tmp.cleanup()
    sync(m)
    print(f"Integrados {len(changed)} recursos. Siguiente: python3 tools/landing/build_catalog_js.py && "
          "python3 tools/lead_magnet/build_loteria.py && node tools/lead_magnet/print_pdf.js && "
          "node tools/art/build_ad_stills.js && node tools/video/render.js && bash scripts/check.sh")
    return 0


if __name__ == "__main__":
    sys.exit(main())
