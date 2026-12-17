#!/usr/bin/env python3
"""Arma el MUSE_CAMPAIGN_KIT (carpeta + ZIP) para entregar a Muse.

  python3 tools/muse/build_kit.py   → dist/MUSE_CAMPAIGN_KIT/ y dist/MUSE_CAMPAIGN_KIT.zip
Todo sale de fuentes del repo (catálogo, experimentos, plan de campaña, arte, videos). Sin datos personales.
"""
import csv
import json
import pathlib
import re
import shutil

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "dist/MUSE_CAMPAIGN_KIT"
CAT = json.loads((ROOT / "business/catalog/catalog.json").read_text(encoding="utf-8"))
EXP = json.loads((ROOT / "business/experiments/experiments.json").read_text(encoding="utf-8"))

CREATIVES = [  # creative_id, formato, archivo, msg, idioma, uso sugerido
    ("A2-roots-en", "video 9:16 15 s", "assets/videos/A2-roots-en.mp4", "roots", "en", "T1 final"),
    ("B2-words-en", "video 9:16 15 s", "assets/videos/B2-words-en.mp4", "spanish", "en", "T1 final"),
    ("A1-plaza-es", "video 9:16 15 s", "assets/videos/A1-plaza-es.mp4", "roots", "es", "T1 candidato"),
    ("B1-palabras-en", "video 9:16 20 s", "assets/videos/B1-palabras-en.mp4", "spanish", "en", "T1 candidato"),
    ("S-roots-es", "imagen 1:1", "assets/images/S-roots-es-1080x1080.png", "roots", "es", "T1 alternativo"),
    ("S-roots-en", "imagen 1:1", "assets/images/S-roots-en-1080x1080.png", "roots", "en", "T1 alternativo"),
    ("S-spanish-es", "imagen 1:1", "assets/images/S-spanish-es-1080x1080.png", "spanish", "es", "T1 alternativo"),
    ("S-spanish-en", "imagen 1:1", "assets/images/S-spanish-en-1080x1080.png", "spanish", "en", "T1 alternativo"),
    ("S-nofee-es", "imagen 1:1", "assets/images/S-nofee-es-1080x1080.png", "nofee", "es", "EXP-D"),
    ("S-nofee-en", "imagen 1:1", "assets/images/S-nofee-en-1080x1080.png", "nofee", "en", "EXP-D"),
    ("B2-colores-es", "imagen 1:1", "assets/images/B2-colores-es-1080x1080.png", "spanish", "es", "reserva"),
]


def copy(src: str, dst: str) -> None:
    d = OUT / dst
    d.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(ROOT / src, d)


def product_facts() -> str:
    t = CAT["price_tiers"]
    worlds = [w for w in CAT["worlds"]]
    lines = ["# Hechos del producto (verdad hoy, 2026-12-17)", "",
             "- **Estado:** concepto en desarrollo. La app **no existe**. **Nada está a la venta.** No hay fecha de lanzamiento.",
             "- **Qué pedimos:** registro gratuito en la beta para padres (solo adultos). No hay cobros en esta campaña.",
             "- **Para quién:** familias con peques de 3 a 5 años; piloto en Los Ángeles (EUA), en inglés y español.",
             "- **Modelo previsto:** un mundo gratis y sin anuncios; los demás mundos y paquetes se compran **una sola vez** (sin suscripción obligatoria).",
             "", "## Precios hipotéticos (pueden cambiar; la tienda mostrará el precio final)", "",
             "| Producto | Mundos | USD | MXN |", "|---|---:|---:|---:|",
             "| Mi pueblito mágico | 1 | gratis | gratis |"]
    names = {"single": ("Un mundo", 1), "explorer_bundle": ("Paquete Explorador", 2), "family_bundle": ("Paquete Familiar", 3),
             "adventures_collection": ("Colección Aventuras", 6), "grand_collection": ("Gran Colección", 12)}
    for k, (n, c) in names.items():
        lines.append(f"| {n} | {c} | {t[k]['USD']} | {t[k]['MXN']} |")
    lines += ["", "Los paquetes solo se venderán cuando todos sus mundos existan. No vendemos acceso a mundos futuros.", "",
              "## Mundos propuestos (ninguno construido salvo un prototipo del gratuito)", "",
              "| Mundo (ES) | World (EN) | Tipo | Estado |", "|---|---|---|---|"]
    for w in worlds:
        lines.append(f"| {w['title']['es']} | {w['title']['en']} | {'gratis' if w['tier']=='free' else 'pago único'} | {w['status']} |")
    lines += ["", "## Personaje", "", "Milo, un ajolote rosa explorador. Arte original del proyecto (concepto, no final). Otros personajes: en diseño, no usar.", "",
              "## Reglas de la prueba (resumen de VALIDATION_PLAN)", "",
              "- T1: ≈ US$33 (≈ $600 MXN), 2 creativos, 3–4 días. T2: hasta ≈ US$50, solo si T1 dio al menos 1 reserva o 10 registros.",
              "- Pausar un anuncio si: el gasto llega al 90% del tramo; CPC > US$1.50 tras US$15 gastados; o hay reportes de contenido engañoso.",
              "- Los registros **no** son validación de pago. El objetivo final (gate GO) son ≥ 5 hogares que paguen o reserven por una vía aprobada (aún no activa).",
              "- Familia y amistades no cuentan en los resultados.", ""]
    return "\n".join(lines)


def copy_rules() -> str:
    return """# Reglas de copy, seguridad infantil y cultura (obligatorias)

## Siempre
- Decir «concepto», «en desarrollo» o «beta para padres». Verbos en futuro para lo que no existe («tendrá», «estamos creando»).
- Dirigirse a **adultos**. El CTA es registrarse en la beta.
- Español mexicano natural y inglés de EUA natural (no traducción literal).

## Permitido
- «Un mundo gratis», «sin anuncios», «sin mensualidades obligatorias», «compra tus aventuras favoritas una sola vez», «únete a la beta para padres».

## Prohibido
- «Descárgala», «disponible ya», «compra ahora», fechas de lanzamiento.
- Afirmaciones de aprendizaje («mejora el vocabulario», «comprobado», «recomendado por expertos»).
- Testimonios, reseñas, cifras de usuarios o calificaciones (no existen).
- «100% privado», «totalmente seguro», «cumple COPPA».
- Urgencia: «solo hoy», contadores, «últimos lugares», precios tachados, descuentos.
- «Acceso de por vida a todos los mundos» o cualquier promesa de mundos futuros.
- Mensajes dirigidos a niños, imágenes de niños reales o identificables.
- Estereotipos (sombrero y sarape como chiste, «mexicano dormido», acentos caricaturescos).
- Usar la lotería imprimible (pendiente de revisión cultural) y personajes distintos de Milo.

## Segmentación y datos
- Solo adultos, ubicación (DMA Los Ángeles) e idioma. Nunca etnia, «afinidad hispana», intereses sensibles ni datos de menores.
- Sin píxel ni seguimiento en la landing: se mide con UTMs y con los registros del formulario.
- Nada de datos personales en reportes: solo agregados.
"""

T1_FINAL_CAMPAIGN = {"A2-roots-en": "lm_play_LA_A_raices", "B2-words-en": "lm_play_LA_B_espanol"}


def urls_csv() -> None:
    with (OUT / "03_URLS.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["creative_id", "formato", "archivo", "msg", "offer", "lang", "uso", "url"])
        for cid, fmt, file, msg, lang, use in CREATIVES:
            if use == "T1 final":  # tras la revisión de la respuesta de Muse (D-019): oferta single, UTM de Muse
                camp = T1_FINAL_CAMPAIGN[cid]
                url = (f"https://{{DOMINIO}}/?msg={msg}&offer=single&lang={lang}&utm_source=meta&utm_medium=paid_social"
                       f"&utm_campaign={camp}&utm_content={cid}")
                w.writerow([cid, fmt, file, msg, "single", lang, use, url])
                continue
            for offer in (["none"] if use != "EXP-D" else ["none"]) + (["single", "bundle3"] if use == "T1 candidato" else []):
                camp = f"lm_val_la_{msg}_{offer}"
                url = (f"https://{{DOMINIO}}/?msg={msg}&offer={offer}&lang={lang}&utm_source=meta&utm_medium=paid_social"
                       f"&utm_campaign={camp}&utm_content={cid}")
                w.writerow([cid, fmt, file, msg, offer, lang, use if offer == "none" else "T2 (EXP-A/B)", url])


def main() -> None:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    brief = (ROOT / "business/muse/input/2026-12-17_brief_campana_v2.md").read_text(encoding="utf-8")
    (OUT / "01_BRIEF.md").write_text(brief, encoding="utf-8")
    (OUT / "02_PRODUCT_FACTS.md").write_text(product_facts(), encoding="utf-8")
    urls_csv()
    (OUT / "04_COPY_RULES.md").write_text(copy_rules(), encoding="utf-8")
    plan = (ROOT / "business/CAMPAIGN_PLAN.md").read_text(encoding="utf-8")
    ads = plan[plan.index("### A1-plaza-es"):plan.index("## 4.")]
    (OUT / "05_EXISTING_AD_DRAFTS.md").write_text("# Borradores de anuncios existentes (punto de partida)\n\n" + ads, encoding="utf-8")
    msgs = ["# Mensajes y ofertas de la landing (experiments.json)", ""]
    for k, v in EXP["messages"].items():
        msgs += [f"## msg={k}", f"- ES: **{v['es']['headline']}** {v['es']['lead']}", f"- EN: **{v['en']['headline']}** {v['en']['lead']}", ""]
    msgs += ["## offer", "- `none`: precios sin destacar · `single`: destaca un mundo US$4.99 · `bundle3`: destaca el paquete familiar US$12.99 · `subopt`: muestra la idea de suscripción opcional (solo pregunta; no usar en T1)", ""]
    (OUT / "06_LANDING_MESSAGES.md").write_text("\n".join(msgs), encoding="utf-8")
    for cid, _, file, *_ in CREATIVES:
        src = "content/video/" + pathlib.Path(file).name if file.startswith("assets/videos") else "content/ads/" + pathlib.Path(file).name
        copy(src, file)
    copy("apps/landing/assets/og.png", "assets/images/og-1200x630.png")
    for svg in ["characters/milo.svg", "mockups/map.svg", "mockups/color_houses.svg", "mockups/build_house.svg", "mockups/count_pots.svg"]:
        copy(f"content/art/{svg}", f"assets/art/{svg}")
    for v in (ROOT / "content/art/vocab").glob("*.svg"):
        copy(f"content/art/vocab/{v.name}", f"assets/art/vocab/{v.name}")
    for t in (ROOT / "business/muse/templates").iterdir():
        copy(f"business/muse/templates/{t.name}", f"templates/{t.name}")
    copy("business/muse/MUSE_NEXT_PROMPT.md", "MUSE_NEXT_PROMPT.md")
    # Experimento LA de 14 días (D-025): plan, anuncios, calendario, CSVs y sus creativos
    for f in sorted((ROOT / "business/campaigns/la-14d").iterdir()):
        if f.is_file():
            copy(f"business/campaigns/la-14d/{f.name}", f"09_EXPERIMENTO_LA14/{f.name}")
    for f in sorted((ROOT / "content/video").glob("LA14-*.mp4")):
        copy(f"content/video/{f.name}", f"assets/videos/{f.name}")
    for f in sorted((ROOT / "content/ads").glob("LA14-*.png")):
        copy(f"content/ads/{f.name}", f"assets/images/{f.name}")
    # Arte final aprobado (Art Packs 1.0–4.0): personaje, logotipo, íconos de mundos y vocabulario
    for f in sorted((ROOT / "content/art/final").rglob("*.png")):
        rel = f.relative_to(ROOT / "content/art").as_posix()
        copy(f"content/art/{rel}", f"assets/art/{rel}")
    copy("business/muse/reports/2026-12-17_revision_claude_code.md", "07_REVISION_T1.md")
    copy("business/muse/input/2026-12-17_respuesta_a_muse.md", "08_RESPUESTA_A_MUSE.md")
    copy("apps/landing/assets/fonts/OFL-Baloo2.txt", "assets/fonts/OFL-Baloo2.txt")
    copy("apps/landing/assets/fonts/OFL-Nunito.txt", "assets/fonts/OFL-Nunito.txt")
    files = sorted(p.relative_to(OUT).as_posix() for p in OUT.rglob("*") if p.is_file())
    readme = ["# MUSE_CAMPAIGN_KIT — Little México (2026-12-17)", "",
              "Kit para preparar la campaña de validación T1 en Los Ángeles. **Concepto en desarrollo: la app no existe y nada está a la venta.**", "",
              "Orden de lectura: `MUSE_NEXT_PROMPT.md` → `02_PRODUCT_FACTS.md` → `04_COPY_RULES.md` → `01_BRIEF.md` → `03_URLS.csv` → `06_LANDING_MESSAGES.md` → `05_EXISTING_AD_DRAFTS.md`.", "",
              "Arte y videos: originales del proyecto (concepto, no final), sin niños reales. Fuentes tipográficas: SIL OFL 1.1.",
              "Videos sin audio (voz pendiente). `{DOMINIO}` en las URLs se reemplaza cuando la landing esté publicada.", "",
              "Resultados de vuelta: solo con `templates/` y solo datos agregados.", "", "## Contenido", ""] + [f"- `{f}`" for f in files]
    (OUT / "README.md").write_text("\n".join(readme) + "\n", encoding="utf-8")
    z = shutil.make_archive(str(ROOT / "dist/MUSE_CAMPAIGN_KIT"), "zip", OUT.parent, OUT.name)
    print(f"Listo: {OUT}\nZIP:   {z}  ({len(files) + 1} archivos)")


if __name__ == "__main__":
    main()
