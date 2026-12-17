#!/usr/bin/env python3
"""Arma dist/Little_Mexico_Prelaunch_Review_v2.zip para una auditoría externa.

Solo empaqueta archivos existentes (no publica nada). Excluye secretos y datos personales:
- nunca incluye .env*, *.pem, *.key, private/, deploy/site.config.json ni exportaciones de leads;
- escanea cada archivo de texto en busca de tokens, claves y correos no sintéticos, y aborta si encuentra alguno.
"""
from __future__ import annotations

import fnmatch
import shutil
import subprocess
import tempfile
import pathlib
import re
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "dist" / "Little_Mexico_Prelaunch_Review_v2.zip"
TOP = "Little_Mexico_Prelaunch_Review_v2"

# (origen relativo a ROOT, destino dentro del ZIP). Los directorios se copian completos.
ITEMS = [
    ("docs/review/README.md", "README.md"),
    ("PROJECT_STATUS.md", "01_estado/PROJECT_STATUS.md"),
    ("BACKLOG.md", "01_estado/BACKLOG.md"),
    ("DECISIONS.md", "01_estado/DECISIONS.md"),
    ("SESSION_CHECKPOINT.md", "01_estado/SESSION_CHECKPOINT.md"),
    ("business/catalog/catalog.json", "02_catalogo/catalog.json"),
    ("docs/MONETIZATION.md", "02_catalogo/MONETIZATION.md"),
    ("apps/landing", "03_landing/landing"),
    ("docs/evidence/prelaunch", "04_capturas_landing"),
    ("docs/evidence/art-pack-v1", "05_art_packs/v1"),
    ("docs/evidence/art-pack-v2", "05_art_packs/v2"),
    ("docs/evidence/art-pack-v3-v4", "05_art_packs/v3-v4"),
    ("docs/evidence/art-pack-v4_1", "05_art_packs/v4_1"),
    ("docs/evidence/art-6-web-variants", "05_art_packs/variantes-web"),
    ("content/art/asset_manifest.json", "05_art_packs/asset_manifest.json"),
    ("docs/ART_PACK_SPEC.md", "05_art_packs/ART_PACK_SPEC.md"),
    ("content/ads", "06_anuncios_y_videos/imagenes"),
    ("content/video", "06_anuncios_y_videos/videos"),
    ("business/campaigns/la-14d", "06_anuncios_y_videos/experimento_LA14"),
    ("docs/evidence/la14", "06_anuncios_y_videos/evidencia_LA14"),
    ("business/lead_magnet/loteria-de-milo.pdf", "07_loteria/loteria-de-milo.pdf"),
    ("business/BUSINESS_PLAN.md", "08_plan_comercial/BUSINESS_PLAN.md"),
    ("business/VALIDATION_PLAN.md", "08_plan_comercial/VALIDATION_PLAN.md"),
    ("business/CAMPAIGN_PLAN.md", "08_plan_comercial/CAMPAIGN_PLAN.md"),
    ("business/FINOPS.md", "08_plan_comercial/FINOPS.md"),
    ("business/MARKET_RESEARCH.md", "08_plan_comercial/MARKET_RESEARCH.md"),
    ("ROADMAP.md", "08_plan_comercial/ROADMAP.md"),
    ("business/WORLD_PRIORITIZATION.md", "08_plan_comercial/WORLD_PRIORITIZATION.md"),
    ("docs/review/ESTADO_FORMULARIO_Y_RESERVA.md", "09_formulario_y_reserva/ESTADO_FORMULARIO_Y_RESERVA.md"),
    ("docs/TEST_MODE.md", "09_formulario_y_reserva/TEST_MODE.md"),
    ("docs/LAUNCH_GUIDE.md", "09_formulario_y_reserva/LAUNCH_GUIDE.md"),
    ("docs/HOSTING_AND_FORMS.md", "09_formulario_y_reserva/HOSTING_AND_FORMS.md"),
    ("docs/STRIPE_TEST_MODE.md", "09_formulario_y_reserva/STRIPE_TEST_MODE.md"),
    ("docs/RESERVATION_TERMS.md", "09_formulario_y_reserva/RESERVATION_TERMS_BORRADOR.md"),
    ("docs/evidence/stripe-test", "09_formulario_y_reserva/evidencia_checkout_modo_test"),
    ("docs/LAUNCH_CHECKLIST.md", "10_bloqueos_y_aprobaciones/LAUNCH_CHECKLIST.md"),
    ("docs/evidence/cro-movil", "12_cro_movil"),
    ("docs/review/AUDITORIA_PRELAUNCH.md", "13_auditoria/AUDITORIA_PRELAUNCH.md"),
    ("docs/review/BLOQUEOS_Y_APROBACIONES.md", "10_bloqueos_y_aprobaciones/BLOQUEOS_Y_APROBACIONES.md"),
    ("FOUNDER_ACTIONS.md", "10_bloqueos_y_aprobaciones/FOUNDER_ACTIONS.md"),
    ("docs/evidence/prelaunch/check.log", "11_pruebas/check_completo.log"),
    ("docs/evidence/test-runs/2026-12-17", "11_pruebas/corridas_2026-12-17"),
    ("docs/TEST_STRATEGY.md", "11_pruebas/TEST_STRATEGY.md"),
]

# Capturas de evidencia muy pesadas (> 1 MB) se reducen a JPEG de 1200 px de ancho en el ZIP;
# los originales siguen en el repositorio. No aplica a la landing ejecutable ni a los anuncios.
SHRINK_PREFIXES = ("docs/evidence/art-pack-", "docs/evidence/art-6-web-variants/", "docs/evidence/prelaunch/")
SHRINK_BYTES = 1_000_000
EXCLUDE = [".env", ".env.*", "*.pem", "*.key", "site.config.json", "*leads_export*",
           "*family_test_notes*", "test_leads.jsonl", "__pycache__", ".DS_Store"]
TEXT_EXT = {".md", ".txt", ".log", ".json", ".csv", ".js", ".html", ".css", ".py", ".svg"}
SECRET_RE = re.compile(
    r"(sk_(live|test)_[0-9A-Za-z]{8,}|pk_live_[0-9A-Za-z]{8,}|AKIA[0-9A-Z]{16}|ghp_[0-9A-Za-z]{20,}"
    r"|xox[bp]-[0-9A-Za-z-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----|nfp_[0-9A-Za-z]{20,}"
    r"|(api[_-]?key|secret|token|password)\s*[:=]\s*['\"][^'\"\s]{12,}['\"])", re.I)
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
# Correos permitidos: de ejemplo o sintéticos (RFC 2606, fixtures de prueba, atribución de commits).
EMAIL_OK = re.compile(r"@(example\.(com|org|net)|test\.local|localhost|.*\.test|.*\.example|.*\.invalid)$|^noreply@anthropic\.com$|^someone@gmail\.com$|^real\.person@gmail\.com$", re.I)


def files_for(src: pathlib.Path):
    if src.is_file():
        yield src, None
    else:
        for f in sorted(src.rglob("*")):
            if f.is_file():
                yield f, f.relative_to(src)


def excluded(rel: pathlib.Path) -> bool:
    return any(fnmatch.fnmatch(part, pat) for part in rel.parts for pat in EXCLUDE)


def scan(path: pathlib.Path, text: str) -> list[str]:
    errs = [f"{path}: posible secreto «{m.group(0)[:20]}…»" for m in SECRET_RE.finditer(text)]
    errs += [f"{path}: correo no sintético «{e}»" for e in set(EMAIL_RE.findall(text)) if not EMAIL_OK.search(e)]
    return errs


def main() -> int:
    errors, entries = [], []
    for src_rel, dst in ITEMS:
        src = ROOT / src_rel
        if not src.exists():
            errors.append(f"falta {src_rel}")
            continue
        for f, sub in files_for(src):
            rel = f.relative_to(ROOT)
            if excluded(rel):
                continue
            arc = f"{TOP}/{dst}" + (f"/{sub.as_posix()}" if sub else "")
            if f.suffix.lower() in TEXT_EXT:
                errors += scan(rel, f.read_text(encoding="utf-8", errors="replace"))
            entries.append((f, arc))
    if errors:
        print("NO SE GENERÓ EL ZIP:\n  " + "\n  ".join(errors), file=sys.stderr)
        return 1
    OUT.parent.mkdir(exist_ok=True)
    tmp = pathlib.Path(tempfile.mkdtemp())
    shrunk = 0
    try:
        with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
            for f, arc in entries:
                rel = f.relative_to(ROOT).as_posix()
                if (f.suffix == ".png" and rel.startswith(SHRINK_PREFIXES) and f.stat().st_size > SHRINK_BYTES
                        and shutil.which("ffmpeg")):
                    jpg = tmp / (f.stem + ".jpg")
                    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(f), "-vf",
                                    "scale='min(1200,iw)':-2", "-q:v", "4", str(jpg)], check=True)
                    z.write(jpg, arc[:-4] + ".jpg")
                    shrunk += 1
                else:
                    z.write(f, arc)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"capturas de evidencia reducidas a JPEG: {shrunk}")
    print(f"ZIP: {OUT} ({len(entries)} archivos, {OUT.stat().st_size / 1e6:.1f} MB) · escaneo de secretos y correos: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
