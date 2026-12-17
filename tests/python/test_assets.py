"""Registro de recursos gráficos (D-022): el código usa asset_id y un Art Pack externo se integra sin tocar la lógica.

Los Art Packs de estas pruebas son SINTÉTICOS (generados aquí, en carpetas temporales).
"""
import importlib.util
import json
import pathlib
import re
import shutil
import struct
import zipfile
import zlib

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("assets", ROOT / "tools/art/assets.py")
assets = importlib.util.module_from_spec(spec)
spec.loader.exec_module(assets)
M = assets.load()
REG = assets.slots(M)


def png(w, h, alpha=True, text=None):
    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    ctype, bpp = (6, 4) if alpha else (2, 3)
    raw = b"".join(b"\x00" + b"\x00" * (w * bpp) for _ in range(h))
    out = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ctype, 0, 0, 0))
    if text:
        out += chunk(b"tEXt", text)
    return out + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")


SVG_OK = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1600 900"><rect width="1600" height="900" fill="#FFF4DC"/></svg>'
META = {"pack_version": "SYN-0.1", "created": "2026-12-17", "tool": "SINTÉTICO de prueba", "rights_note": "solo pruebas"}


def make_pack(tmp, files, meta=META, name="pack"):
    d = tmp / name
    d.mkdir()
    if meta is not None:
        (d / "pack.json").write_text(json.dumps(meta), encoding="utf-8")
    for name, data in files.items():
        (d / name).write_bytes(data if isinstance(data, bytes) else data.encode())
    return d


def repo_copy(tmp):
    """Copia mínima del repo para integrar sin tocar el real."""
    r = tmp / "repo"
    shutil.copytree(ROOT / "content/art", r / "content/art")
    (r / "apps/landing").mkdir(parents=True)
    shutil.copy2(ROOT / "apps/landing/index.html", r / "apps/landing/index.html")
    (r / "business/catalog").mkdir(parents=True)
    shutil.copy2(ROOT / "business/catalog/catalog.json", r / "business/catalog/catalog.json")
    return r


# ---------- estado del repositorio ----------

def test_manifest_is_consistent_and_final_art_comes_from_a_registered_pack():
    assert assets.check() == []
    packs = {p["pack_version"]: p for p in M["art_packs"]}
    for s in M["slots"]:
        assert assets.ID_RE.match(s["id"]) and s["group"] and s["description"]["es"] and s["description"]["en"]
        assert set(s["spec"]["formats"]) <= set(assets.FORMATS)
        if s["required"]:
            assert s["file"] and (ROOT / s["file"]).is_file()
        assert s["status"] in ("placeholder", "missing", "final")
        if s["status"] == "final":
            # Arte del Little México Art Pack: vive en final/, cumple su spec y conserva el placeholder
            assert s["file"] == f"content/art/final/{s['group']}/{s['id']}.{s['file'].rsplit('.', 1)[-1]}"
            assert s["id"] in packs[s["pack_version"]]["slots"]
            assert assets.check_file(s, s["file"], (ROOT / s["file"]).read_bytes()) == []
            if s.get("placeholder_file"):
                assert (ROOT / s["placeholder_file"]).is_file()
        else:
            assert "/final/" not in (s.get("file") or "")


def test_art_pack_v1_partial_integration():
    """Art Pack 1.0 (2026-12-17): 8 slots finales; el resto conserva su placeholder."""
    final = {s["id"] for s in M["slots"] if s["status"] == "final"}
    assert final >= {"character.milo.main", "brand.favicon", "screen.map", "screen.color_houses", "screen.build_house",
                     "screen.count_pots", "world.magical_village.icon", "world.mexican_kitchen.icon"}
    assert any(p["pack_version"] == "1.0" and len(p["slots"]) == 8 for p in M["art_packs"])
    v1 = next(p for p in M["art_packs"] if p["pack_version"] == "1.0")
    assert all(REG[i]["pack_version"] == "1.0" for i in v1["slots"]), "el Art Pack 2.0 no reemplaza arte de la 1.0"


VOCAB = json.loads((ROOT / "content/art/vocab/index.json").read_text(encoding="utf-8"))


def test_loteria_vocabulary_d023():
    """D-023: 16 cartas; nopal y pirámide sustituyen a árbol y globo; la flor es dalia; sin cempasúchil."""
    ids = [v["id"] for v in VOCAB]
    assert ids == ["sol", "luna", "estrella", "corazon", "casa", "flor", "nopal", "piramide",
                   "maceta", "ajolote", "aguacate", "tortuga", "mariposa", "pez", "pinata", "taco"]
    for v in VOCAB:
        assert v["es"] and v["en"] and REG[v["asset_id"]]["group"] == "vocab" and REG[v["asset_id"]]["required"]
    flor = next(v for v in VOCAB if v["id"] == "flor")
    assert flor["note"] == {"es": "dalia", "en": "dahlia"}
    text = json.dumps(VOCAB, ensure_ascii=False).lower()
    assert "cempas" not in text and "marigold" not in text, "el cempasúchil se reserva para Día de Muertos"
    assert "vocab.arbol" not in REG and "vocab.globo" not in REG
    vocab_slots = {s["id"] for s in M["slots"] if s["group"] == "vocab"}
    assert vocab_slots == {v["asset_id"] for v in VOCAB}


def test_every_catalog_world_has_an_icon_slot():
    cat = json.loads((ROOT / "business/catalog/catalog.json").read_text(encoding="utf-8"))
    for w in cat["worlds"]:
        assert "art" not in w, "el catálogo no guarda rutas de arte"
        assert REG[w["art_id"]]["group"] == "worlds"


def test_generated_files_are_in_sync():
    js = (ROOT / "content/art/asset_paths.js").read_text(encoding="utf-8")
    paths = json.loads(re.search(r"window\.ASSET_PATHS = (\{.*\});", js, re.S).group(1))
    assert paths == {s["id"]: s["file"] for s in M["slots"] if s["file"]}, "ejecuta python3 tools/art/assets.py sync"
    html = (ROOT / "apps/landing/index.html").read_text(encoding="utf-8")
    assert assets.rewrite_html(html, M, build=False) == html, "ejecuta python3 tools/art/assets.py sync"
    for s in M["slots"]:
        if s["file"] and s["status"] != "final":
            assert (ROOT / "apps/landing" / assets.landing_src(s["id"], M)).is_file(), s["id"]
    # ART-6: los originales del Art Pack no se publican en la landing (solo sus variantes web)
    assert not (ROOT / "apps/landing/assets/art/final").exists()


WEB = ROOT / "apps/landing/assets/art/web"
BUDGET_INITIAL_KB, BUDGET_TOTAL_KB = 300, 1500   # ART-6: presupuesto de peso del arte de la landing


def _landing_srcs():
    html = (ROOT / "apps/landing/index.html").read_text(encoding="utf-8")
    js = (ROOT / "apps/landing/catalog.js").read_text(encoding="utf-8")
    tags = re.findall(r"<(?:img|link)\b[^>]*\bdata-asset=[^>]*>", html)
    return tags, set(re.findall(r'"art":\s*"([^"]+)"', js))


def test_landing_serves_light_web_variants_of_final_art():
    tags, world_srcs = _landing_srcs()
    used = set()
    for tag in tags:
        aid = re.search(r'data-asset="([^"]+)"', tag).group(1)
        src = re.search(r'\b(?:src|href)="([^"]+)"', tag).group(1)
        if REG[aid]["status"] != "final":
            continue
        assert src.startswith("assets/art/web/"), (aid, src)
        used.add(src)
        data = (ROOT / "apps/landing" / src).read_bytes()
        if tag.startswith("<link"):
            info = assets.png_info(data)
            assert src.endswith(".png") and info["width"] <= assets.FAVICON_PX and info["metadata"] == []
        else:
            w, h = assets.webp_size(data)
            shown = int(re.search(r'\bwidth="(\d+)"', tag).group(1))
            assert w <= 2 * shown and w == min(2 * shown, assets.png_info((ROOT / REG[aid]["file"]).read_bytes())["width"]), aid
        assert src == assets.web_src(aid, None if tag.startswith("<link") else shown, M, build=False), "variante desactualizada"
    for src in world_srcs:
        if src.startswith("assets/art/web/"):
            used.add(src)
            assert assets.webp_size((ROOT / "apps/landing" / src).read_bytes())[0] <= 2 * assets.WORLD_ICON_PX
    assert {f"assets/art/web/{f.name}" for f in WEB.iterdir()} == used, "variantes huérfanas o faltantes: ejecuta sync"


def test_landing_art_weight_budget():
    w = assets.landing_weight()
    assert w["initial_bytes"] <= BUDGET_INITIAL_KB * 1024, w
    assert w["total_bytes"] <= BUDGET_TOTAL_KB * 1024, w


def test_webp_size_parser():
    vp8x = b"RIFF" + b"\0" * 4 + b"WEBPVP8X" + b"\0" * 4 + b"\x10\0\0\0" + (719).to_bytes(3, "little") + (359).to_bytes(3, "little")
    assert assets.webp_size(vp8x) == (720, 360)
    with pytest.raises(ValueError):
        assets.webp_size(b"\x89PNG\r\n\x1a\n")


def test_no_hardcoded_art_paths_in_code():
    html = (ROOT / "apps/landing/index.html").read_text(encoding="utf-8")
    for tag in re.findall(r"<(?:img|link)\b[^>]*>", html):
        if "assets/art/" in tag:
            assert "data-asset=" in tag, tag
    for f in ["tools/video/ad.html", "tools/art/stills.html"]:
        src = (ROOT / f).read_text(encoding="utf-8")
        code = re.sub(r"//[^\n]*", "", src)
        assert not re.search(r"content/art/(?!asset_paths\.js)", code), f
        for aid in re.findall(r"R\('([a-z0-9_.]+)'\)", src):
            assert aid in REG, (f, aid)
        for prefix in re.findall(r"R\('([a-z_]+\.)'\+", src):
            assert any(i.startswith(prefix) for i in REG), (f, prefix)
    for f in ["tools/lead_magnet/build_loteria.py", "apps/landing/app.js", "apps/parent-store-prototype/store.js"]:
        assert not re.search(r"(?:art|vocab|mockups|characters)/[\w.-]+\.(?:svg|png)", (ROOT / f).read_text(encoding="utf-8")), f


# ---------- validación del Art Pack ----------

def test_valid_pack_passes_and_reports_missing_required(tmp_path):
    # Desde el Art Pack 3.0 los 35 requeridos son finales: simulamos uno pendiente en una copia.
    m = json.loads(json.dumps(M))
    for s in m["slots"]:
        if s["id"] == "world.xochimilco.icon":
            s["status"] = "placeholder"
    pack = make_pack(tmp_path, {"vocab.sol.png": png(1024, 1024), "screen.map.svg": SVG_OK,
                                "README.md": "notas"})
    r = assets.validate_pack(pack, m)
    assert r["ok"], r["errors"]
    assert set(r["files"]) == {"vocab.sol", "screen.map"}
    assert "world.xochimilco.icon" in r["missing_required"]


@pytest.mark.parametrize("name,data,msg", [
    ("vocab.sol.png", png(1024, 768), "proporción"),
    ("vocab.sol.png", png(256, 256), "ancho mínimo"),
    ("vocab.sol.png", png(1024, 1024, alpha=False), "transparente"),
    ("vocab.sol.jpg", b"\xff\xd8\xff", "no permitido"),
    ("brand.app_icon.png", png(1024, 1024, alpha=True), "no debe tener transparencia"),
    ("screen.map.svg", SVG_OK.replace("<rect", "<script>alert(1)</script><rect"), "<script>"),
    ("screen.map.svg", SVG_OK.replace("<rect", '<image href="https://x.example/a.png"/><rect'), "externas"),
    ("screen.map.svg", SVG_OK.replace("<rect", '<rect onclick="x()"'), "eventos"),
    ("screen.map.svg", SVG_OK.replace('viewBox="0 0 1600 900"', ""), "viewBox"),
    ("vocab.inexistente.png", png(512, 512), "ningún asset_id"),
])
def test_invalid_files_are_rejected(tmp_path, name, data, msg):
    r = assets.validate_pack(make_pack(tmp_path, {name: data}), M)
    assert not r["ok"]
    assert any(msg in e for e in r["errors"]), r["errors"]


def test_pack_requires_provenance(tmp_path):
    r = assets.validate_pack(make_pack(tmp_path, {"vocab.sol.png": png(512, 512)}, meta=None), M)
    assert not r["ok"] and any("pack.json" in e for e in r["errors"])
    r = assets.validate_pack(make_pack(tmp_path, {"vocab.sol.png": png(512, 512)}, meta={"pack_version": "1"}, name="b"), M)
    assert any("rights_note" in e for e in r["errors"])


def test_zip_slip_is_refused(tmp_path):
    z = tmp_path / "pack.zip"
    with zipfile.ZipFile(z, "w") as f:
        f.writestr("../evil.png", png(512, 512))
    with pytest.raises(SystemExit):
        assets._open_pack(z)


# ---------- integración sin tocar la lógica ----------

def test_apply_integrates_pack_and_updates_derived_files(tmp_path):
    repo = repo_copy(tmp_path)
    m = assets.load(repo / "content/art/asset_manifest.json")
    pack = make_pack(tmp_path, {"vocab.sol.png": png(1024, 1024, text=b"Author\x00someone"),
                                "screen.map.png": png(1600, 1000, alpha=False),  # 16:10 → rechazado
                                })
    assert not assets.validate_pack(pack, m)["ok"]
    (pack / "screen.map.png").unlink()
    (pack / "screen.map.png").write_bytes(png(1600, 900, alpha=False))
    (pack / "world.mexican_kitchen.icon.png").write_bytes(png(1024, 1024))
    r = assets.validate_pack(pack, m)
    assert r["ok"], r["errors"]
    assert any("metadatos tEXt" in w for w in r["warnings"])
    changed = assets.apply_pack(r, m, root=repo)
    assets.sync(m, root=repo)
    assert sorted(changed) == ["screen.map", "vocab.sol", "world.mexican_kitchen.icon"]
    reg = assets.slots(m)
    assert reg["vocab.sol"]["file"] == "content/art/final/vocab/vocab.sol.png"
    assert reg["vocab.sol"]["status"] == "final" and reg["vocab.sol"]["placeholder_file"] == "content/art/vocab/sol.svg"
    before = assets.slots(assets.load(ROOT / "content/art/asset_manifest.json"))["brand.app_icon"]
    assert reg["brand.app_icon"] == before, "un slot no incluido en el paquete no cambia"
    assert (repo / "content/art/vocab/sol.svg").is_file(), "el placeholder se conserva"
    data = (repo / "content/art/final/vocab/vocab.sol.png").read_bytes()
    assert assets.png_info(data)["metadata"] == [] and b"someone" not in data
    html = (repo / "apps/landing/index.html").read_text(encoding="utf-8")
    tag = re.search(r'<img data-asset="screen\.map"[^>]*>', html).group(0)
    assert re.search(r'src="assets/art/web/screen\.map-1600-[0-9a-f]{10}\.webp"', tag) and 'width="800" height="450"' in tag
    sol = re.search(r'data-asset="vocab\.sol" src="(assets/art/web/vocab\.sol-140-[0-9a-f]{10}\.webp)"', html)
    assert sol and assets.webp_size((repo / "apps/landing" / sol.group(1)).read_bytes()) == (140, 140)
    assert not (repo / "apps/landing/assets/art/final").exists(), "los originales no se copian a la landing"
    paths = (repo / "content/art/asset_paths.js").read_text(encoding="utf-8")
    assert '"world.mexican_kitchen.icon": "content/art/final/worlds/world.mexican_kitchen.icon.png"' in paths
    assert m["art_packs"][-1]["pack_version"] == "SYN-0.1"
    # El catálogo (lógica de negocio) no cambió: solo guarda art_id
    assert (repo / "business/catalog/catalog.json").read_bytes() == (ROOT / "business/catalog/catalog.json").read_bytes()
    assert assets.check(m, root=repo) == []


def test_catalog_js_resolves_world_art_through_manifest():
    js = (ROOT / "apps/landing/catalog.js").read_text(encoding="utf-8")
    cat = json.loads(re.search(r"window\.CATALOG = (\{.*?\});\nwindow\.EXPERIMENTS", js, re.S).group(1))
    for w in cat["worlds"]:
        assert w["art"] == assets.web_src(w["art_id"], assets.WORLD_ICON_PX, M, build=False)


def test_art_pack_spec_documents_every_slot():
    doc = (ROOT / "docs/ART_PACK_SPEC.md").read_text(encoding="utf-8")
    for s in M["slots"]:
        aid = s["id"]
        if aid.startswith("world."):
            assert aid.split(".")[1] in doc, aid
        elif aid.startswith("character.milo.") and aid != "character.milo.main":
            assert "." + aid.split(".")[-1] in doc, aid
        else:
            assert aid in doc, aid
        sp = s["spec"]
        assert sp["aspect_label"] in doc and f"{sp['min_width']} px" in doc
    assert f"Requeridos ({sum(s['required'] for s in M['slots'])})" in doc
    assert f"Opcionales ({sum(not s['required'] for s in M['slots'])})" in doc


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="decodificar WebP requiere ffmpeg")
def test_transparent_web_variants_keep_a_fully_transparent_background():
    """Regresión ART-6: sin alfa residual en el fondo (se veía un cuadro tenue detrás de Milo)."""
    import subprocess
    for f in sorted(WEB.glob("*.webp")):
        aid = f.name.rsplit("-", 2)[0]
        if not REG[aid]["spec"].get("transparent"):
            continue
        raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(f), "-vf", "format=rgba", "-frames:v", "1",
                              "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
        w, h = assets.webp_size(f.read_bytes())
        corners = [0, w - 1, (h - 1) * w, h * w - 1]
        assert all(raw[i * 4 + 3] == 0 for i in corners), f.name
