#!/usr/bin/env python3
"""Genera la carpeta publicable de la landing para Netlify (hosting + Netlify Forms).

  python3 tools/deploy/build_netlify.py            # exige deploy/site.config.json completo
  python3 tools/deploy/build_netlify.py --preview  # vista previa local con datos de ejemplo (NO publicar)
  python3 tools/deploy/build_netlify.py --config otra.json

Salida: dist/netlify/ (arrastrar a Netlify Drop) y dist/little-mexico-landing-netlify.zip.
No publica nada, no usa red y no toca apps/landing (que sigue en modo demo).
"""
import argparse
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "apps/landing"
DIST = ROOT / "dist"
OUT = DIST / "netlify"
EMAIL_RE = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]{2,}$")
PREVIEW = {"controller": "EJEMPLO — nombre del responsable", "contact_email": "contacto@example.com",
           "site_url": "https://ejemplo.netlify.app"}
# Campos que Netlify debe conocer (formulario estático oculto). Deben coincidir con lo que envía app.js.
CATALOG = pathlib.Path(__file__).resolve().parents[2] / "business/catalog/catalog.json"
FIELDS = ["email", "interest", "worlds", "pay_pref", "adult", "privacy", "news", "msg", "offer", "utm_campaign", "utm_content", "lang", "privacy_version"]
CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; font-src 'self'; "
       "connect-src 'self'; form-action 'self'; frame-src 'none'; frame-ancestors 'none'; base-uri 'self'; object-src 'none'")


def load_config(path: pathlib.Path, preview: bool) -> dict:
    cfg = json.loads(path.read_text(encoding="utf-8"))
    if preview:
        cfg = {**cfg, **PREVIEW}
    errs = []
    if not cfg.get("controller", "").strip():
        errs.append("controller vacío (nombre de la persona o empresa responsable de los datos)")
    if not EMAIL_RE.match(cfg.get("contact_email", "").strip()):
        errs.append("contact_email inválido (correo para dudas y borrado de datos)")
    if not re.match(r"^https://[a-z0-9.-]+$", cfg.get("site_url", "").strip()):
        errs.append("site_url inválido (p. ej. https://littlemexico.netlify.app o tu dominio, sin / al final)")
    if not re.match(r"^[a-z0-9-]+$", cfg.get("form_name", "")):
        errs.append("form_name inválido")
    # Cobros reales deshabilitados (D-028): el sitio publicable nunca lleva enlace de pago ni claves.
    # Activarlos requiere A5, revisión legal y fiscal, términos bilingües, política de reembolso y pruebas en modo test.
    forbidden = [k for k in cfg if any(w in k.lower() for w in ("reserv", "stripe", "payment", "checkout", "secret", "key", "token"))]
    if forbidden:
        errs.append(f"campos no permitidos en el sitio publicable: {', '.join(forbidden)} (cobros reales deshabilitados, D-028)")
    if json.loads(CATALOG.read_text(encoding="utf-8"))["reservation"].get("enabled"):
        errs.append("catalog.json → reservation.enabled es true: el sitio publicable no activa cobros sin la aprobación A5 (D-028)")
    if errs:
        raise SystemExit("deploy/site.config.json incompleto:\n  - " + "\n  - ".join(errs))
    return cfg


def build(cfg: dict, preview: bool, out: pathlib.Path = OUT) -> pathlib.Path:
    OUT = out
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT)
    js = lambda v: json.dumps(v, ensure_ascii=False)
    (OUT / "config.js").write_text(
        "// GENERADO por tools/deploy/build_netlify.py — modo live (Netlify Forms). Reserva desactivada (requiere A5).\n"
        f"window.LM_CONFIG = {{ mode: \"live\", leadEndpoint: \"/\", formName: {js(cfg['form_name'])}, "
        f"controller: {js(cfg['controller'].strip())}, contactEmail: {js(cfg['contact_email'].strip())}, "
        f"privacyVersion: {js(cfg['privacy_version'])}, reservationUrl: null }};\n", encoding="utf-8")
    html = (OUT / "index.html").read_text(encoding="utf-8")
    html, n = re.subn(r'<meta http-equiv="Content-Security-Policy" content="[^"]*">',
                      f'<meta http-equiv="Content-Security-Policy" content="{CSP.replace(" frame-ancestors \'none\';", "")}">', html)
    assert n == 1, "CSP no encontrada"
    site = cfg["site_url"].strip()
    og = (f'  <meta property="og:type" content="website">\n'
          f'  <meta property="og:title" content="Little México — Un pedacito de México para las grandes aventuras de tus hijos">\n'
          f'  <meta property="og:description" content="Concepto en desarrollo: un mundo gratis, sin anuncios y aventuras de pago único. Únete a la beta para padres.">\n'
          f'  <meta property="og:url" content="{site}/">\n  <meta property="og:image" content="{site}/assets/og.png">\n'
          f'  <meta property="og:image:width" content="1200">\n  <meta property="og:image:height" content="630">\n'
          f'  <meta name="twitter:card" content="summary_large_image">\n')
    html = html.replace('  <link rel="icon"', og + '  <link rel="icon"', 1)
    hidden = "\n".join(f'    <input type="hidden" name="{f}">' for f in FIELDS)
    static_form = (f'  <!-- Formulario estático para que Netlify detecte los campos; el envío real lo hace app.js -->\n'
                   f'  <form name="{cfg["form_name"]}" data-netlify="true" netlify-honeypot="bot-field" hidden>\n'
                   f'    <input type="hidden" name="bot-field">\n{hidden}\n  </form>\n')
    html = html.replace("  <script src=\"config.js\"></script>", static_form + "  <script src=\"config.js\"></script>")
    if preview:
        html = html.replace('<body>', '<body>\n  <div style="background:#B3261E;color:#fff;text-align:center;padding:8px;font-weight:700">VISTA PREVIA CON DATOS DE EJEMPLO · NO PUBLICAR</div>', 1)
    (OUT / "index.html").write_text(html, encoding="utf-8")
    (OUT / "_headers").write_text(
        "/*\n"
        f"  Content-Security-Policy: {CSP}\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  Permissions-Policy: camera=(), microphone=(), geolocation=(), interest-cohort=()\n"
        "  X-Frame-Options: DENY\n", encoding="utf-8")
    (OUT / "robots.txt").write_text("User-agent: *\nDisallow:\n", encoding="utf-8")
    if out != DIST / "netlify":
        return out
    zipbase = DIST / ("little-mexico-landing-netlify" + ("-PREVIEW" if preview else ""))
    shutil.make_archive(str(zipbase), "zip", OUT)
    return zipbase.with_suffix(".zip")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(ROOT / "deploy/site.config.json"))
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--out", help="carpeta de salida (pruebas); por defecto dist/netlify")
    a = ap.parse_args()
    cfg = load_config(pathlib.Path(a.config), a.preview)
    out = pathlib.Path(a.out).resolve() if a.out else OUT
    z = build(cfg, a.preview, out)
    print(f"Listo: {out}\nZIP:   {z}")
    if a.preview:
        print("AVISO: vista previa con datos de ejemplo. No la publiques.")


if __name__ == "__main__":
    main()
