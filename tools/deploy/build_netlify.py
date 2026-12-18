#!/usr/bin/env python3
"""Genera la carpeta publicable de la landing para Netlify (hosting + Netlify Forms).

  python3 tools/deploy/build_netlify.py            # exige deploy/site.config.json completo
  python3 tools/deploy/build_netlify.py --preview  # vista previa local con datos de ejemplo (NO publicar)
  python3 tools/deploy/build_netlify.py --config otra.json
  python3 tools/deploy/build_netlify.py --config private/site.config.json --qa
      # versión PRIVADA de QA (D-038): Payment Link de Stripe en modo TEST (deploy/reservation.qa.json),
      # formulario separado «<form_name>-qa», banner de QA y noindex → dist/netlify-qa/ y su ZIP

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


RES_CFG = ROOT / "deploy/reservation.config.json"
TERMS = ROOT / "docs/RESERVATION_TERMS.md"
LINK_LIVE = re.compile(r"^https://buy\.stripe\.com/[A-Za-z0-9]{8,64}$")
LINK_TEST = re.compile(r"^https://buy\.stripe\.com/test_[A-Za-z0-9]{8,64}$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def load_reservation(path: pathlib.Path, preview: bool) -> dict:
    """Reserva en el sitio publicado (D-036). Apagada por defecto; solo con --enable-reservation.

    - Payment Link de Stripe en modo TEST: solo en vistas previas (--preview), nunca en el sitio público.
    - Payment Link LIVE: exige la aprobación A5 por escrito, la revisión legal y fiscal (fechas) y términos sin BORRADOR.
    El archivo vive en deploy/ y solo contiene la URL pública del Payment Link y fechas: nunca claves.
    """
    if not path.exists():
        raise SystemExit(f"falta {path.relative_to(ROOT)} (ver docs/RESERVATIONS_LIVE.md §4)")
    r = json.loads(path.read_text(encoding="utf-8"))
    errs = []
    bad = [k for k in r if any(w in k.lower() for w in ("secret", "key", "token", "password"))]
    if bad:
        errs.append(f"campos no permitidos: {', '.join(bad)}: nunca pongas claves aquí")
    link = r.get("payment_link", "").strip()
    if LINK_TEST.match(link):
        if not preview:
            errs.append("un Payment Link de modo TEST solo se permite en --preview (nunca en el sitio público)")
    elif LINK_LIVE.match(link):
        for k in ("a5_approved_on", "legal_review_on", "tax_review_on"):
            if not DATE.match(str(r.get(k, ""))):
                errs.append(f"{k} vacío: los cobros reales requieren A5 y revisión legal y fiscal (D-028)")
        if "BORRADOR" in TERMS.read_text(encoding="utf-8") or "DRAFT" in TERMS.read_text(encoding="utf-8"):
            errs.append("docs/RESERVATION_TERMS.md sigue en BORRADOR: falta la versión final revisada")
    else:
        errs.append("payment_link inválido (debe ser https://buy.stripe.com/…)")
    if errs:
        raise SystemExit("Reserva NO habilitada:\n  - " + "\n  - ".join(errs))
    return {"payment_link": link, "kind": "test" if LINK_TEST.match(link) else "live"}


RES_QA = ROOT / "deploy/reservation.qa.json"


def load_reservation_qa(path: pathlib.Path) -> dict:
    """Versión privada de QA (D-038): SOLO acepta Payment Links de Stripe en modo test (sandbox)."""
    r = json.loads(path.read_text(encoding="utf-8"))
    link = r.get("payment_link", "").strip()
    if not LINK_TEST.match(link):
        raise SystemExit("QA: deploy/reservation.qa.json debe tener un Payment Link de modo TEST (https://buy.stripe.com/test_…); "
                         "los enlaces live nunca van en la build de QA")
    bad = [k for k in r if any(w in k.lower() for w in ("secret", "key", "token", "password"))]
    if bad:
        raise SystemExit(f"QA: campos no permitidos: {', '.join(bad)}")
    return {"payment_link": link, "kind": "test"}


def build(cfg: dict, preview: bool, out: pathlib.Path = OUT, reservation: dict | None = None, qa: bool = False) -> pathlib.Path:
    OUT = out
    if qa:
        assert reservation and reservation["kind"] == "test", "la build QA solo lleva un Payment Link de modo test"
        cfg = {**cfg, "form_name": cfg["form_name"] + "-qa"}   # los registros de QA nunca se mezclan con los reales
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(SRC, OUT)
    js = lambda v: json.dumps(v, ensure_ascii=False)
    # test → reservationQa (solo QA o vista previa); live → reservationLive (solo con A5). app.js rechaza mezclas.
    res = ("reservationUrl: null" if not reservation else
           f"reservationUrl: {js(reservation['payment_link'])}, "
           + ("reservationQa: true" if reservation["kind"] == "test" else "reservationLive: true"))
    (OUT / "config.js").write_text(
        "// GENERADO por tools/deploy/build_netlify.py — modo live (Netlify Forms). "
        + ("QA PRIVADA: Stripe en modo test, sin cobros reales (D-038).\n" if qa else
           "Reserva HABILITADA con --enable-reservation (D-036).\n" if reservation else "Reserva desactivada (requiere A5).\n")
        + f"window.LM_CONFIG = {{ mode: \"live\", leadEndpoint: \"/\", formName: {js(cfg['form_name'])}, "
        f"controller: {js(cfg['controller'].strip())}, contactEmail: {js(cfg['contact_email'].strip())}, "
        f"privacyVersion: {js(cfg['privacy_version'])}, {res} }};\n", encoding="utf-8")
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
    if qa:
        html = html.replace('<body>', '<body>\n  <div style="background:#5B2A86;color:#fff;text-align:center;padding:8px;font-weight:700">QA PRIVADA · STRIPE SANDBOX · SIN COBROS REALES · NO ANUNCIAR</div>', 1)
    (OUT / "index.html").write_text(html, encoding="utf-8")
    g = (OUT / "gracias.html").read_text(encoding="utf-8")
    g, n = re.subn(r'<meta http-equiv="Content-Security-Policy" content="[^"]*">',
                   f'<meta http-equiv="Content-Security-Policy" content="{CSP.replace(" frame-ancestors \'none\';", "")}">', g)
    assert n == 1, "CSP no encontrada en gracias.html"
    (OUT / "gracias.html").write_text(g, encoding="utf-8")
    (OUT / "_headers").write_text(
        "/*\n"
        f"  Content-Security-Policy: {CSP}\n"
        "  X-Content-Type-Options: nosniff\n"
        "  Referrer-Policy: strict-origin-when-cross-origin\n"
        "  Permissions-Policy: camera=(), microphone=(), geolocation=(), interest-cohort=()\n"
        "  X-Frame-Options: DENY\n"
        + ("  X-Robots-Tag: noindex, nofollow\n" if qa else "")
        + "/gracias.html\n  X-Robots-Tag: noindex\n", encoding="utf-8")
    (OUT / "robots.txt").write_text("User-agent: *\nDisallow:" + (" /" if qa else "") + "\n", encoding="utf-8")
    if out not in (DIST / "netlify", DIST / "netlify-qa"):
        return out
    zipbase = DIST / ("little-mexico-landing-QA-stripe-test" if qa else
                      "little-mexico-landing-netlify" + ("-PREVIEW" if preview else ""))
    shutil.make_archive(str(zipbase), "zip", OUT)
    return zipbase.with_suffix(".zip")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default=str(ROOT / "deploy/site.config.json"))
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--out", help="carpeta de salida (pruebas); por defecto dist/netlify")
    ap.add_argument("--enable-reservation", action="store_true",
                    help="incluye el Payment Link de deploy/reservation.config.json (A5; ver docs/RESERVATIONS_LIVE.md)")
    ap.add_argument("--reservation-config", default=str(RES_CFG))
    ap.add_argument("--qa", action="store_true",
                    help="versión PRIVADA de QA con Stripe en modo test (deploy/reservation.qa.json; D-038)")
    a = ap.parse_args()
    if a.qa and (a.enable_reservation or a.preview):
        raise SystemExit("--qa no se combina con --enable-reservation ni --preview")
    cfg = load_config(pathlib.Path(a.config), a.preview)
    if a.qa:
        reservation = load_reservation_qa(RES_QA)
    else:
        reservation = load_reservation(pathlib.Path(a.reservation_config), a.preview) if a.enable_reservation else None
    out = pathlib.Path(a.out).resolve() if a.out else (DIST / "netlify-qa" if a.qa else OUT)
    z = build(cfg, a.preview, out, reservation, qa=a.qa)
    print(f"Listo: {out}\nZIP:   {z}")
    if a.qa:
        print("AVISO: versión de QA con Stripe en modo test. Despliégala SOLO en un sitio privado; nunca la anuncies.")
    if a.preview:
        print("AVISO: vista previa con datos de ejemplo. No la publiques.")


if __name__ == "__main__":
    main()
