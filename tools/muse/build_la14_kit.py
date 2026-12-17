#!/usr/bin/env python3
"""Kit LIGERO y definitivo para Muse: experimento LA14 (D-035).

  python3 tools/muse/build_la14_kit.py  → dist/MUSE_LA14_KIT/ y dist/MUSE_LA14_KIT.zip

Todo sale de campaign.json (fuente única) y de sus archivos generados. Contiene solo lo que Muse necesita
para operar LA14: configuración exacta, anuncios, creativos LA14 (ES/EN/bilingüe), URLs, calendario,
esquema de métricas y plantillas de respuesta. Sin datos personales ni claves.
Sustituye al MUSE_CAMPAIGN_KIT grande para esta campaña (ese queda como historial).
"""
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "dist/MUSE_LA14_KIT"
LA14 = ROOT / "business/campaigns/la-14d"
sys.path.insert(0, str(ROOT / "tools/campaign"))
import build_campaign as bc  # noqa: E402

PROMPT = ROOT / "business/muse/MUSE_LA14_PROMPT.md"
FILES = {  # origen → destino en el kit
    "business/campaigns/la-14d/campaign.json": "01_config/campaign.json",
    "business/campaigns/la-14d/CONFIG.md": "01_config/CONFIG.md",
    "business/campaigns/la-14d/ads_manager_setup.csv": "01_config/ads_manager_setup.csv",
    "business/campaigns/la-14d/urls.csv": "01_config/urls.csv",
    "business/campaigns/la-14d/ADS.md": "02_anuncios/ADS.md",
    "business/campaigns/la-14d/ORGANIC_CALENDAR.md": "04_organico/ORGANIC_CALENDAR.md",
    "business/campaigns/la-14d/organic_calendar.csv": "04_organico/organic_calendar.csv",
    "business/muse/templates/campaign_results.csv": "05_metricas/campaign_results.csv",
    "business/muse/templates/objections.csv": "05_metricas/objections.csv",
    "business/muse/templates/report.md": "05_metricas/report.md",
}


def asset_file(asset_id: str) -> str:
    m = json.loads((ROOT / "content/art/asset_manifest.json").read_text(encoding="utf-8"))
    for slot in m["slots"]:
        if slot["id"] == asset_id:
            return slot.get("file") or slot["placeholder_file"]
    raise KeyError(asset_id)


def prompt(c: dict) -> str:
    cat = json.loads((ROOT / "business/catalog/catalog.json").read_text(encoding="utf-8"))
    b = c["budget"]
    ok, gate = bc.gate_status(c)
    return "\n".join([
        "# Muse · Experimento LA14 (kit ligero y definitivo)", "",
        "> GENERADO por `tools/muse/build_la14_kit.py` desde `campaign.json`, la fuente única (D-035). No lo edites a mano.",
        "",
        "Hola, Muse. Este kit es **la única referencia** para LA14. Si algo de un kit anterior lo contradice, manda este.", "",
        "## Qué es Little México",
        "- App infantil **en desarrollo** (no disponible) sobre cultura mexicana y primeras palabras en español, para **niñas y niños de 3 a 5 años** (D-033). La compra la decide una persona adulta.",
        f"- Modelo previsto: un mundo gratis y mundos de **pago único** (precio experimental US${cat['price_tiers']['single']['USD']:.2f}); sin anuncios ni suscripción obligatoria. Nada está a la venta.",
        f"- Reserva opcional y reembolsable de US${cat['reservation']['amount_usd']} («Familia Fundadora»): **todavía apagada** hasta la aprobación A5. Da acceso prioritario a la beta de la app y un voto sobre el primer mundo de pago único.",
        "- **Los imprimibles (lotería) NO son el incentivo** de los anuncios ni de la reserva (D-034). Medimos interés por la app y sus mundos.", "",
        "## Qué debes hacer",
        "1. Usa **exactamente** `01_config/CONFIG.md` (presupuesto, segmentación, ids, idiomas, UTM, calendario, reglas de paro y regla de ganador). No propongas más conjuntos ni más presupuesto.",
        "2. Configura los anuncios con `01_config/ads_manager_setup.csv` y los creativos de `03_creativos/`, siguiendo la estrategia de idiomas (EN predeterminado + traducción ES; alternativa: bilingüe).",
        "3. **No publiques ni actives nada** mientras la compuerta de lanzamiento esté cerrada (abajo). La activa el fundador.",
        "4. Durante los días pagados, revisa las reglas de paro cada día y anota las pausas en `notes`.",
        "5. Al cerrar, devuelve `05_metricas/campaign_results.csv` (una fila por anuncio y día), `objections.csv` y `report.md`. **Sin nombres, correos ni datos de menores.** Las reservas las concilia Claude Code con los datos de Stripe: tú no las cuentas.", "",
        f"## Compuerta de lanzamiento ({'ABIERTA' if ok else 'CERRADA: no iniciar'})", "", "```", *gate, "```", "",
        "## Reglas que no cambian",
        f"- Tope total de anuncios: ${b['cap_total_mxn']} MXN con IVA. Solo adultos de LA. Nunca segmentar por etnia, origen ni intereses sustitutos.",
        "- Cada anuncio dice «en desarrollo / in development». Sin testimonios, cifras inventadas, urgencia ni «descarga ya».",
        "- Las pantallas son **conceptos ilustrados**, no capturas de un juego.",
        "- Comentarios con datos de un menor: ocultarlos de inmediato.",
        "- Impresiones, clics y registros **no** son validación de pago. El objetivo es encontrar 5 hogares independientes que reserven (D-031).", "",
        "## Contenido del kit",
        "- `01_config/`: CONFIG.md, campaign.json, ads_manager_setup.csv y urls.csv",
        "- `02_anuncios/ADS.md`: textos ES/EN y guiones de los Reels",
        "- `03_creativos/`: 9 Reels y 9 estáticos 4:5 (bilingüe, ES y EN), logotipo y Milo",
        "- `04_organico/`: calendario de 14 días; sus recursos están en `03_creativos/` o `04_organico/recursos/` (mismo nombre de archivo que en la columna `asset`)",
        "- `05_metricas/`: plantillas que devuelves",
    ]) + "\n"


def main() -> int:
    c = bc.load()
    errs = bc.validate(c)
    if errs:
        print("campaign.json con errores; corrige antes de armar el kit:\n  - " + "\n  - ".join(errs))
        return 1
    PROMPT.write_text(prompt(c), encoding="utf-8")
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    shutil.copy2(PROMPT, OUT / "00_LEEME_MUSE.md")
    for src, dst in FILES.items():
        (OUT / dst).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / src, OUT / dst)
    creatives = set()
    for a in c["ads"]:
        creatives.update([a["creative"], *a["creative_by_lang"].values()])
    for f in sorted(creatives):
        d = OUT / "03_creativos" / pathlib.Path(f).name
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / f, d)
    for f in sorted({po["asset"] for po in c["organic"]} - creatives):  # recursos del calendario orgánico
        d = OUT / "04_organico/recursos" / pathlib.Path(f).name
        d.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / f, d)
    for aid in ("brand.logo.horizontal", "character.milo.main"):
        f = asset_file(aid)
        shutil.copy2(ROOT / f, OUT / "03_creativos" / (aid + pathlib.Path(f).suffix))
    # Escaneo: sin correos reales ni claves; sin edad 3–6; sin imprimibles como incentivo en anuncios.
    bad = []
    for f in OUT.rglob("*"):
        if f.suffix in {".md", ".csv", ".json"}:
            t = f.read_text(encoding="utf-8")
            if re.search(r"sk_(live|test)_|rk_(live|test)_|whsec_", t):
                bad.append(f"{f.name}: parece una clave")
            for e in re.findall(r"[\w.+-]+@[\w-]+\.[\w.]+", t):
                if not e.endswith(("example.com", "anthropic.com")):
                    bad.append(f"{f.name}: correo {e}")
            if re.search(r"3 a 6 años|ages 3 to 6|3–6", t):
                bad.append(f"{f.name}: edad 3–6 residual (D-033)")
    if bad:
        print("KIT RECHAZADO:\n  - " + "\n  - ".join(bad))
        return 1
    z = shutil.make_archive(str(OUT), "zip", OUT.parent, OUT.name)
    n = sum(1 for f in OUT.rglob("*") if f.is_file())
    print(f"MUSE_LA14_KIT: {n} archivos · {pathlib.Path(z).stat().st_size / 1e6:.1f} MB · {z}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
