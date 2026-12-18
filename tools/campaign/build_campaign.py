#!/usr/bin/env python3
"""Experimento comercial LA de 14 días (D-025): valida la campaña y genera sus entregables.

Fuente única: business/campaigns/la-14d/campaign.json
Genera (en la misma carpeta):
  CONFIG.md              configuración exacta: presupuesto, segmentación, ids, idiomas, UTM, calendario, paro, ganador, métricas, compuerta
  ADS.md                 6 anuncios bilingües + 3 guiones de Reels
  ORGANIC_CALENDAR.md    14 días de publicaciones orgánicas
  organic_calendar.csv   lo mismo, para programar
  ads_manager_setup.csv  una fila por anuncio para configurar Meta Ads Manager a mano
  urls.csv               URL final de cada anuncio y de cada día orgánico

Uso:
  python3 tools/campaign/build_campaign.py           # valida y genera
  python3 tools/campaign/build_campaign.py --check   # solo valida (sale con 1 si hay errores)
  python3 tools/campaign/build_campaign.py --gate    # ¿se puede iniciar? sale con 1 si falta algún punto de launch_gate

No publica nada, no llama a ninguna API y no gasta dinero.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import pathlib
import re
import sys
from urllib.parse import urlencode

ROOT = pathlib.Path(__file__).resolve().parents[2]
DIR = ROOT / "business/campaigns/la-14d"
SRC = DIR / "campaign.json"
CATALOG = ROOT / "business/catalog/catalog.json"
EXPERIMENTS = ROOT / "business/experiments/experiments.json"

ANGLES = ("A", "B", "C")
DEV = {"es": re.compile(r"en desarrollo", re.I), "en": re.compile(r"in development", re.I)}
# Afirmaciones prohibidas (child-safety, approvals-and-budget, monetization): testimonios, ventas,
# disponibilidad, urgencia, suscripción como oferta, resultados garantizados y Etsy (D-020).
FORBIDDEN = [
    (r"testimoni|reseñ|review|★|estrellas|\bstars?\b", "testimonios o reseñas"),
    (r"padres (dicen|opinan|aman)|parents (say|love)|loved by|les encant|miles de familias|thousands of (families|parents)|"
     r"familias ya|families already (use|love|play)", "prueba social inventada"),
    (r"descárga|descarga(la)? (ya|ahora|gratis)|download (now|free|today)|available now|ya disponible|disponible (ya|hoy)|"
     r"get it on|app store|google play|play store|instálala|install (it )?now", "disponibilidad inexistente"),
    (r"solo hoy|sólo hoy|últim[oa]s? (lugares|días|horas)|only today|limited time|hurry|tiempo limitado|antes de que se acabe|"
     r"don'?t miss", "urgencia comercial"),
    (r"suscríbete|subscribe now|prueba gratis de|free trial", "suscripción como oferta"),
    (r"garantiza|guarantee|mejora (el|su) aprendizaje|boost|comprobado|proven|científicamente|100 ?%", "resultado no demostrado"),
    (r"etsy|imprimibles? a la venta|printables? for sale", "fuera de alcance (D-020)"),
    (r"pídele a (tu|tus) (mamá|papá|padres)|ask your (mom|dad|parents)", "mensaje dirigido a menores"),
]
PRICE_RE = re.compile(r"US\$\s?(\d+(?:\.\d{2})?)")
WORLDS_RE = re.compile(r"13 (mundos|worlds)", re.I)
PII_RE = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+|\+?\d[\d\s().-]{8,}\d")


def load() -> dict:
    return json.loads(SRC.read_text(encoding="utf-8"))


def ad_url(c: dict, ad: dict) -> str:
    ang = c["angles"][ad["angle"]]
    q = {"msg": ang["msg"], "offer": c["landing"]["offer"], **c["landing"]["fixed_params"],
         "utm_campaign": ang["utm_campaign"], "utm_content": ad["id"]}
    return c["landing"]["base_url"] + "?" + urlencode(q)


def organic_url(c: dict, post: dict, platform: str) -> str:
    # Instagram no tiene enlaces clicables en el texto: una sola URL fija en el perfil (sin mensaje fijo).
    # Facebook sí: una URL por publicación, con el mensaje del ángulo del día.
    if platform.lower().startswith("instagram"):
        q = {"offer": c["landing"]["offer"], "utm_source": "instagram", "utm_medium": "organic",
             "utm_campaign": "lm_la14_organic", "utm_content": "ig-bio"}
    else:
        q = {"msg": c["angles"][post["angle"]]["msg"], "offer": c["landing"]["offer"], "utm_source": "facebook",
             "utm_medium": "organic", "utm_campaign": "lm_la14_organic", "utm_content": f"dia-{post['day']:02d}-fb"}
    return c["landing"]["base_url"] + "?" + urlencode(q)


def caption(c: dict, post: dict, lang: str) -> str:
    r = c["organic_rules"]
    return f"{post['caption_' + lang]}\n\n{r['disclaimer_' + lang]}"


def full_caption(c: dict, post: dict) -> str:
    return f"{caption(c, post, 'es')}\n\n—\n\n{caption(c, post, 'en')}\n\n{' '.join(c['organic_rules']['hashtags'])}"


def _texts(c: dict):
    for ad in c["ads"]:
        for f in ("primary_text", "headline", "description"):
            for lang in ("es", "en"):
                yield f"{ad['id']}.{f}.{lang}", ad[f][lang]
    for r in c["reels"]:
        for i, b in enumerate(r["beats"]):
            for lang in ("es", "en"):
                yield f"{r['id']}.beat{i}.{lang}", b["text_" + lang]
    for p in c["organic"]:
        for lang in ("es", "en"):
            yield f"organic.dia{p['day']}.{lang}", p["caption_" + lang]


def validate(c: dict, root: pathlib.Path = ROOT) -> list[str]:
    errs: list[str] = []
    cat = json.loads(CATALOG.read_text(encoding="utf-8"))
    exp = json.loads(EXPERIMENTS.read_text(encoding="utf-8"))
    prices = {f"{t['USD']:.2f}" for t in cat["price_tiers"].values()}

    # Ángulos ↔ mensajes reales de la landing
    if set(c["angles"]) != set(ANGLES):
        errs.append("los ángulos deben ser exactamente A, B y C")
    for k, a in c["angles"].items():
        if a["msg"] not in exp["messages"]:
            errs.append(f"ángulo {k}: msg '{a['msg']}' no existe en experiments.json")
        if not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", a["utm_campaign"]):
            errs.append(f"ángulo {k}: utm_campaign inválido")
    if c["landing"]["offer"] not in exp["offers"]:
        errs.append("landing.offer no existe en experiments.json")

    # Presupuesto: tope de $600 MXN incluso con IVA; mismo gasto por ángulo
    b = c["budget"]
    total = sum(s["budget_mxn"] for s in b["ad_sets"])
    if total * (1 + b["vat_assumption"]) > b["cap_total_mxn"] or b["cap_total_mxn"] > 600:
        errs.append(f"presupuesto {total} MXN + IVA supera el tope de $600 MXN")
    if len({s["budget_mxn"] for s in b["ad_sets"]}) != 1 or {s["angle"] for s in b["ad_sets"]} != set(ANGLES):
        errs.append("cada ángulo debe tener un conjunto de anuncios con el mismo presupuesto")
    for s in b["ad_sets"]:
        d0, d1 = s["paid_days"]
        if not 1 <= d0 <= d1 <= 14:
            errs.append(f"{s['id']}: días pagados fuera de los 14 días")

    # Segmentación: solo adultos, mismo público y nada sensible
    t = c["targeting"]
    if t["age_min"] < 18:
        errs.append("la segmentación debe ser solo de personas adultas")
    if not t.get("same_audience_for_all_angles"):
        errs.append("los 3 ángulos deben compartir el mismo público")
    used = json.dumps([t["detailed_targeting"], t["location"], t["languages"]], ensure_ascii=False).lower()
    if re.search(r"hispan|latin|etni|ethnic|multicultural|mexican-american|mexicoamerican", used):
        errs.append("la segmentación no puede usar etnia ni sustitutos")
    if "Audience Network" not in t["excluded_placements"]:
        errs.append("Audience Network debe quedar excluido")

    # Anuncios: 6, dos por ángulo, bilingües, con aviso «en desarrollo» y creativo existente
    ads = c["ads"]
    if len(ads) != 6 or any(sum(a["angle"] == k for a in ads) != 2 for k in ANGLES):
        errs.append("se requieren 6 anuncios: 2 por ángulo")
    if len({a["id"] for a in ads}) != len(ads):
        errs.append("ids de anuncio repetidos")
    sets = {s["id"]: s["angle"] for s in b["ad_sets"]}
    for a in ads:
        if sets.get(a["ad_set"]) != a["angle"]:
            errs.append(f"{a['id']}: su conjunto no corresponde a su ángulo")
        if not re.fullmatch(r"LA14-[ABC]-(reel|static)", a["id"]):
            errs.append(f"{a['id']}: id fuera de la convención LA14-<ángulo>-<reel|static>")
        for lang in ("es", "en"):
            for f in ("primary_text", "headline", "description"):
                if not a[f].get(lang, "").strip():
                    errs.append(f"{a['id']}: falta {f}.{lang}")
            if not DEV[lang].search(a["primary_text"][lang]):
                errs.append(f"{a['id']}: primary_text.{lang} debe decir que la app está en desarrollo")
        if len(a["headline"]["es"]) > 40 or len(a["headline"]["en"]) > 40:
            errs.append(f"{a['id']}: título de más de 40 caracteres")
        if not (root / a["creative"]).is_file():
            errs.append(f"{a['id']}: no existe el creativo {a['creative']}")
        cbl = a.get("creative_by_lang", {})
        if set(cbl) != {"bilingual", "es", "en"} or cbl.get("bilingual") != a["creative"]:
            errs.append(f"{a['id']}: creative_by_lang debe tener bilingual (= creative), es y en")
        for lang_k, f in cbl.items():
            if not (root / f).is_file():
                errs.append(f"{a['id']}: no existe el creativo {lang_k} {f}")
        if a["cta"] not in {"LEARN_MORE", "SIGN_UP"}:
            errs.append(f"{a['id']}: CTA no permitido (solo «Más información» o «Registrarte»)")

    # Reels: 3, uno por ángulo, 15 s, cierre con «en desarrollo», y su video existe
    reels = c["reels"]
    if sorted(r["angle"] for r in reels) != list(ANGLES) or any(r["duration_s"] != 15 for r in reels):
        errs.append("se requieren 3 guiones de Reels de 15 s, uno por ángulo")
    for r in reels:
        if not (root / r["video"]).is_file():
            errs.append(f"{r['id']}: no existe el video {r['video']}")
        last = r["beats"][-1]
        if not (DEV["es"].search(last["text_es"]) and DEV["en"].search(last["text_en"])):
            errs.append(f"{r['id']}: el cierre debe decir «en desarrollo» en ES y EN")

    # Orgánico: días 1–14, bilingüe, recurso existente; el aviso se agrega al generar
    days = [p["day"] for p in c["organic"]]
    if days != list(range(1, 15)):
        errs.append("el calendario orgánico debe cubrir los días 1 a 14, en orden")
    for p in c["organic"]:
        if not (root / p["asset"]).is_file():
            errs.append(f"día {p['day']}: no existe {p['asset']}")
        if p["angle"] not in ANGLES:
            errs.append(f"día {p['day']}: ángulo inválido")
    r = c["organic_rules"]
    if not (DEV["es"].search(r["disclaimer_es"]) and DEV["en"].search(r["disclaimer_en"])):
        errs.append("el aviso orgánico debe decir «en desarrollo»")

    # Reglas de contenido sobre todo el texto público
    for where, text in _texts(c):
        low = text.lower()
        for pat, why in FORBIDDEN:
            if re.search(pat, low):
                errs.append(f"{where}: {why}: «{text[:70]}…»")
        for m in PRICE_RE.finditer(text):
            if m.group(1) not in prices:
                errs.append(f"{where}: el precio US${m.group(1)} no está en catalog.json")
        if PRICE_RE.search(text) and not re.search(r"experimental", low):
            errs.append(f"{where}: un precio debe ir marcado como experimental")
        if WORLDS_RE.search(text) and not re.search(r"plane|planned|planning", low):
            errs.append(f"{where}: «13 mundos» debe decir que están planeados (solo 1 es prototipo)")
        if PII_RE.search(text):
            errs.append(f"{where}: parece contener datos personales")
    errs += validate_single_source(c, root)
    return errs


REQUIRED_KEYS = ["budget", "targeting", "angles", "ads", "language_strategy", "landing", "schedule", "stop_rules",
                 "winner_rule", "metrics_schema", "reservation_attribution", "launch_gate"]
# Cifras que SOLO pueden vivir en campaign.json (D-035). PLAN.md y VALIDATION_PLAN.md remiten a CONFIG.md.
DUPLICATED_FIGURES = [r"\$172", r"\$516", r"\$599", r"0\.4 ?%", r"800 impresiones", r"US\$1\.50", r"\$50 MXN gastados",
                      r"1\.5 ?×", r"≥ ?15 clics", r"d[ií]as 3[–-]9"]
NO_PRINTABLE_INCENTIVE = re.compile(r"imprimible|printable|loter[ií]a|pdf", re.I)


def validate_single_source(c: dict, root: pathlib.Path = ROOT) -> list[str]:
    errs = [f"falta la clave '{k}' en campaign.json" for k in REQUIRED_KEYS if k not in c]
    if errs:
        return errs
    ids = {a["id"] for a in c["ads"]}
    sets = {s["id"] for s in c["budget"]["ad_sets"]}
    if {a["ad_set"] for a in c["ads"]} != sets:
        errs.append("cada conjunto del presupuesto debe tener anuncios y viceversa")
    total = sum(s["budget_mxn"] for s in c["budget"]["ad_sets"])
    if total * (1 + c["budget"]["vat_assumption"]) > c["budget"]["cap_total_mxn"]:
        errs.append("el presupuesto con IVA supera cap_total_mxn")
    if len({s["budget_mxn"] for s in c["budget"]["ad_sets"]}) != 1:
        errs.append("los conjuntos deben tener el mismo presupuesto (comparación a gasto igual)")
    if len({r["id"] for r in c["stop_rules"]}) != len(c["stop_rules"]):
        errs.append("stop_rules con ids repetidos")
    w = c["winner_rule"]
    if not (w["min_ratio_vs_second"] > 1 and w["min_link_clicks"] > 0):
        errs.append("winner_rule incompleta")
    for col in c["metrics_schema"]["columns"]:
        if col not in (root / c["metrics_schema"]["file"]).read_text(encoding="utf-8").splitlines()[0].split(","):
            errs.append(f"metrics_schema: la columna {col} no existe en {c['metrics_schema']['file']}")
    if [g["id"] for g in c["launch_gate"]["items"]] != [f"G{i}" for i in range(1, len(c["launch_gate"]["items"]) + 1)]:
        errs.append("launch_gate: ids deben ser G1..Gn en orden")
    for g in c["launch_gate"]["items"]:
        if g["done"] and not (g.get("date") and g.get("evidence")):
            errs.append(f"launch_gate {g['id']}: done=true requiere date y evidence")
    # D-034: los imprimibles no son el incentivo de los anuncios pagados
    for a in c["ads"]:
        for part in ("primary_text", "headline", "description"):
            for lang in ("es", "en"):
                if NO_PRINTABLE_INCENTIVE.search(a[part][lang]):
                    errs.append(f"{a['id']}.{part}.{lang}: los imprimibles no pueden ser el incentivo del anuncio (D-034)")
    # D-035: sin cifras duplicadas en los documentos que remiten aquí
    for doc in ("business/VALIDATION_PLAN.md", "business/campaigns/la-14d/PLAN.md"):
        t = (root / doc).read_text(encoding="utf-8")
        for pat in DUPLICATED_FIGURES:
            if re.search(pat, t):
                errs.append(f"{doc}: repite una cifra de campaign.json ({pat}); remite a CONFIG.md (D-035)")
    if not ids:
        errs.append("sin anuncios")
    return errs


def gate_status(c: dict) -> tuple[bool, list[str]]:
    lines, ok = [], True
    for g in c["launch_gate"]["items"]:
        ok &= bool(g["done"])
        lines.append(f"[{'x' if g['done'] else ' '}] {g['id']} ({g['owner']}) {g['what']}" + (f" · {g['date']} · {g['evidence']}" if g["done"] else (f"\n      avance: {g['progress']}" if g.get("progress") else "")))
    return ok, lines


def _csv(rows: list[dict]) -> str:
    buf = io.StringIO()
    w = csv.DictWriter(buf, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return buf.getvalue()


def render(c: dict) -> dict[str, str]:
    b = c["budget"]
    sets = {s["id"]: s for s in b["ad_sets"]}
    out: dict[str, str] = {}

    md = [f"# Anuncios y Reels — {c['name']}", "",
          "> GENERADO por `tools/campaign/build_campaign.py` desde `campaign.json`. No editar a mano.",
          f"> **Estado:** {c['_status']}", "",
          "## Idiomas", "",
          f"- **Recomendado:** {c['language_strategy']['recommended']}",
          f"- **Alternativa:** {c['language_strategy']['fallback']}",
          f"- **Sin conjuntos extra:** {c['language_strategy']['why_not_more_ad_sets']}",
          f"- **Medición:** {c['language_strategy']['language_measurement']}",
          "- La URL no fija el idioma: la landing usa el del navegador.", ""]
    for k in ANGLES:
        ang = c["angles"][k]
        md += [f"## Ángulo {k} · {ang['name']}", "", f"*{ang['hypothesis']}*", ""]
        for a in [x for x in c["ads"] if x["angle"] == k]:
            md += [f"### {a['id']} — {a['format']}", "",
                   f"- **Creativos:** solo ES `{a['creative_by_lang']['es']}` · solo EN `{a['creative_by_lang']['en']}` · "
                   f"bilingüe `{a['creative']}` · ubicaciones: {', '.join(a['placements'])}",
                   f"- **Conjunto:** {a['ad_set']} · CTA: `{a['cta']}`",
                   f"- **URL:** `{ad_url(c, a)}`", "",
                   "| | Español | English |", "|---|---|---|",
                   f"| Texto principal | {a['primary_text']['es']} | {a['primary_text']['en']} |",
                   f"| Título | {a['headline']['es']} | {a['headline']['en']} |",
                   f"| Descripción | {a['description']['es']} | {a['description']['en']} |", ""]
    md += ["## Guiones de Reels (15 s)", ""]
    for r in c["reels"]:
        md += [f"### {r['id']} · ángulo {r['angle']}", "", f"Video: `{r['video']}` · {r['audio']}", "",
               "| Tiempo | Visual | Texto ES | Texto EN |", "|---|---|---|---|"]
        md += [f"| {x['t']} | {x['visual']} | {x['text_es']} | {x['text_en']} |" for x in r["beats"]]
        md.append("")
    out["ADS.md"] = "\n".join(md)
    out["CONFIG.md"] = render_config(c)

    rows = []
    for a in c["ads"]:
        s = sets[a["ad_set"]]
        rows.append({"campaign": c["campaign_id"], "objective": c["objective"]["meta_objective"],
                     "ad_set": a["ad_set"], "ad_set_lifetime_budget_mxn": s["budget_mxn"],
                     "paid_days": f"{s['paid_days'][0]}-{s['paid_days'][1]}",
                     "ad_name": a["id"], "creative_file_en": a["creative_by_lang"]["en"], "creative_file_es": a["creative_by_lang"]["es"],
                     "creative_file_bilingual": a["creative"], "placements": "; ".join(a["placements"]),
                     "primary_text_es": a["primary_text"]["es"], "primary_text_en": a["primary_text"]["en"],
                     "headline_es": a["headline"]["es"], "headline_en": a["headline"]["en"],
                     "description_es": a["description"]["es"], "description_en": a["description"]["en"],
                     "primary_text_bilingual": a["primary_text"]["es"] + "\n\n" + a["primary_text"]["en"],
                     "cta": a["cta"], "url": ad_url(c, a)})
    out["ads_manager_setup.csv"] = _csv(rows)

    url_rows = [{"kind": "paid", "id": a["id"], "url": ad_url(c, a)} for a in c["ads"]]
    for p in c["organic"]:
        for pl in p["platforms"]:
            rid = "ig-bio" if pl.lower().startswith("instagram") else f"dia-{p['day']:02d}-fb"
            if not any(r["id"] == rid for r in url_rows):
                url_rows.append({"kind": "organic", "id": rid, "url": organic_url(c, p, pl)})
    out["urls.csv"] = _csv(url_rows)

    cal = [f"# Calendario orgánico de 14 días — {c['name']}", "",
           "> GENERADO desde `campaign.json`. Publicar es acción del fundador (requiere aprobación). "
           f"Días pagados: {sets['LA14-A']['paid_days'][0]} a {sets['LA14-A']['paid_days'][1]}.", "",
           f"**Moderación:** {c['organic_rules']['moderation']}", "",
           f"**Enlace:** {c['organic_rules']['link']}", ""]
    crow = []
    for p in c["organic"]:
        cal += [f"## Día {p['day']} · ángulo {p['angle']} · {p['format']} · {', '.join(p['platforms'])}", "",
                f"Recurso: `{p['asset']}`", ""]
        if p.get("condition"):
            cal += [f"> Condición: {p['condition']}", ""]
        cal += ["```", full_caption(c, p), "```", ""]
        crow.append({"day": p["day"], "platforms": "; ".join(p["platforms"]), "format": p["format"], "angle": p["angle"],
                     "asset": p["asset"], "caption": full_caption(c, p),
                     "url_instagram": organic_url(c, p, "Instagram"), "url_facebook": organic_url(c, p, "Facebook"),
                     "condition": p.get("condition", "")})
    out["ORGANIC_CALENDAR.md"] = "\n".join(cal)
    out["organic_calendar.csv"] = _csv(crow)
    return out


def render_config(c: dict) -> str:
    b, t = c["budget"], c["targeting"]
    total = sum(s["budget_mxn"] for s in b["ad_sets"])
    L = [f"# Configuración exacta — {c['name']}", "",
         "> GENERADO desde `campaign.json` (fuente única, D-035) por `tools/campaign/build_campaign.py`. No editar a mano.",
         f"> **Estado:** {c['_status']}", "",
         "## Compuerta de lanzamiento (no iniciar hasta completarla)", "", c["launch_gate"]["rule"], "", "```"]
    L += gate_status(c)[1] + ["```", "",
          "## Presupuesto", "",
          f"- **Tope total:** ${b['cap_total_mxn']} MXN con IVA · suma de conjuntos ${total} MXN + IVA {int(b['vat_assumption']*100)} % ≈ ${round(total*(1+b['vat_assumption']))} MXN. {b['vat_note']}",
          f"- **Tipo:** {b['type']}", f"- **Tipo de cambio:** {b['fx_assumption_mxn_per_usd']} MXN/USD ({b['fx_note']})", "",
          "| Conjunto | Ángulo | Presupuesto *lifetime* | Días pagados | Anuncios |", "|---|---|---:|---|---|"]
    for s in b["ad_sets"]:
        ads = ", ".join(a["id"] for a in c["ads"] if a["ad_set"] == s["id"])
        L.append(f"| {s['id']} | {s['angle']} · {c['angles'][s['angle']]['name']} | ${s['budget_mxn']} MXN | {s['paid_days'][0]}–{s['paid_days'][1]} | {ads} |")
    L += ["", "## Segmentación (solo adultos)", "",
          f"- **Ubicación:** {t['location']['value']} · {t['location']['mode']}", f"- **Edad:** {t['age_min']}–{t['age_max']}",
          f"- **Idiomas:** {t['languages']}"]
    L += [f"- **Detallada:** {d['value']} ({d['status']})" for d in t["detailed_targeting"]]
    L += [f"- **Alternativa:** {t['fallback']}", f"- **Advantage+:** {t['advantage_plus_audience']}",
          f"- **Ubicaciones:** {', '.join(t['placements'])} · excluidas: {', '.join(t['excluded_placements'])}",
          "- **Nunca:** " + "; ".join(t["not_used"]), "",
          f"## Objetivo", "", f"{c['objective']['meta_objective']} · {c['objective']['optimization']}. {c['objective']['why']}", "",
          "## Identificadores, idiomas y UTM", "",
          f"- **Campaña:** `{c['campaign_id']}` · parámetros fijos: " + ", ".join(f"`{k}={v}`" for k, v in c["landing"]["fixed_params"].items()),
          f"- **Idiomas:** {c['language_strategy']['recommended']} Alternativa: {c['language_strategy']['fallback']}", "",
          "| Anuncio | Conjunto | utm_campaign | Creativo EN | Creativo ES | Bilingüe | URL |", "|---|---|---|---|---|---|---|"]
    for a in c["ads"]:
        L.append(f"| `{a['id']}` | {a['ad_set']} | `{c['angles'][a['angle']]['utm_campaign']}` | `{a['creative_by_lang']['en']}` | "
                 f"`{a['creative_by_lang']['es']}` | `{a['creative']}` | `{ad_url(c, a)}` |")
    L += ["", "## Calendario", "", f"- **Día 1:** {c['schedule']['day_1']}"]
    L += [f"- **Días {p['days'][0]}–{p['days'][1]}:** {p['what']}" for p in c["schedule"]["phases"]]
    L += ["", "## Reglas de paro (revisión diaria en los días pagados)", "", "| Id | Alcance | Cuándo | Acción |", "|---|---|---|---|"]
    L += [f"| {r['id']} | {r['scope']} | {r['when']} | {r['action']} |" for r in c["stop_rules"]]
    w = c["winner_rule"]
    L += ["", c["stop_rules_note"], "", "## Regla de ganador (día 14)", "",
          f"- Ganador: {w['metric']} ≥ {w['min_ratio_vs_second']}× el del segundo y ≥ {w['min_link_clicks']} clics en el enlace.",
          f"- Desempate: {w['tiebreak']}.", f"- Si no: {w['else']}.", f"- {w['not_decided_here']}", "",
          "## Reserva: atribución y clasificación", "",
          f"- **Mecanismo:** {c['reservation_attribution']['mechanism']}",
          f"- **Confirmación:** {c['reservation_attribution']['confirmation']}",
          "- **Clasificación:** " + "; ".join(c["reservation_attribution"]["classification"]),
          f"- **Fecha límite de reembolso:** {c['reservation_attribution']['refund_deadline_days_from']}", "",
          f"## Esquema de métricas (`{c['metrics_schema']['file']}`)", "", f"Grano: {c['metrics_schema']['grain']}. Nunca: {', '.join(c['metrics_schema']['never'])}.", "",
          "| Columna | Contenido |", "|---|---|"]
    L += [f"| `{k}` | {v} |" for k, v in c["metrics_schema"]["columns"].items()]
    return "\n".join(L)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="solo validar")
    ap.add_argument("--gate", action="store_true", help="¿se puede iniciar la campaña? (launch_gate)")
    a = ap.parse_args(argv)
    c = load()
    errs = validate(c)
    if errs:
        print("Campaña con errores:\n  - " + "\n  - ".join(errs))
        return 1
    if a.gate:
        ok, lines = gate_status(c)
        print("\n".join(lines))
        print("COMPUERTA ABIERTA: se puede fijar el día 1." if ok else "COMPUERTA CERRADA: no iniciar la campaña.")
        return 0 if ok else 1
    if a.check:
        print("campaña OK")
        return 0
    for name, text in render(c).items():
        (DIR / name).write_text(text if text.endswith("\n") else text + "\n", encoding="utf-8")
    print(f"campaña OK · generados {', '.join(sorted(render(c)))} en {DIR.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
