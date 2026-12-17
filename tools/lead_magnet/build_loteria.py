#!/usr/bin/env python3
"""Genera business/lead_magnet/loteria-de-milo.html (imprimible, tamaño carta).

Contenido: portada con instrucciones ES/EN, 4 tablas 3x3 y 16 cartas para recortar.
Arte: se resuelve por asset_id desde content/art/asset_manifest.json (placeholders hasta el Art Pack).
Determinista: semilla fija, mismas tablas en cada ejecución.
"""
import base64, json, pathlib, random, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/art"))
import assets  # noqa: E402  (arte por asset_id, D-022)

MANIFEST = assets.load()
items = json.loads((ROOT / "content/art/vocab/index.json").read_text(encoding="utf-8"))  # palabras ES/EN
def uri(asset_id):
    path = assets.resolve(asset_id, MANIFEST)
    mime = "image/png" if path.endswith(".png") else "image/svg+xml"
    return f"data:{mime};base64," + base64.b64encode((ROOT / path).read_bytes()).decode()
for it in items:
    it["uri"] = uri(it["asset_id"])
milo = uri("character.milo.main")
fonts = "../../apps/landing/assets/fonts"  # relativo a business/lead_magnet/: portable entre máquinas

rng = random.Random(2026)
boards = []
while len(boards) < 4:
    b = rng.sample(items, 9)
    key = frozenset(i["id"] for i in b)
    if all(key != frozenset(i["id"] for i in o) for o in boards):
        boards.append(b)

DRAFT = "BORRADOR · arte en revisión · pendiente de revisión cultural · no publicar sin aprobación"
def cell(it, cls="cell"):
    note = it.get("note")  # detalle bilingüe opcional (D-023: la flor es una dalia)
    sub = f'<small>{note["es"]} · {note["en"]}</small>' if note else ""
    return f'<div class="{cls}"><img src="{it["uri"]}" alt=""><b>{it["es"]}</b><i>{it["en"]}</i>{sub}</div>'

pages = [f"""<section class="page cover">
<img class="milo" src="{milo}" alt="Milo">
<h1>La Lotería de Milo</h1><p class="en-t">Milo's Lotería</p>
<div class="howto"><div><h2>Cómo jugar</h2><ol>
<li>Imprime y recorta las cartas.</li><li>Cada jugador elige una tabla.</li>
<li>Una persona adulta saca una carta y la dice en voz alta: <em>“¡el sol!”</em></li>
<li>Si está en tu tabla, ponle una semillita o un frijol.</li>
<li>Gana quien llene su tabla y grite <em>“¡Lotería!”</em></li></ol></div>
<div><h2>How to play</h2><ol>
<li>Print and cut out the cards.</li><li>Each player picks a board.</li>
<li>An adult draws a card and says it out loud in Spanish.</li>
<li>If it is on your board, cover it with a bean.</li>
<li>Fill your board and shout <em>“¡Lotería!”</em></li></ol></div></div>
<p class="tip">Tip: repitan juntos cada palabra en español. Para 3 a 5 años, empiecen con media tabla.</p>
<p class="draft">{DRAFT}</p></section>"""]
for n, b in enumerate(boards, 1):
    pages.append(f'<section class="page"><h2 class="bh">Tabla {n} · Board {n}</h2><div class="board">'
                 + "".join(cell(i) for i in b) + f'</div><p class="draft">{DRAFT}</p></section>')
for chunk in (items[:8], items[8:]):
    pages.append('<section class="page"><h2 class="bh">Cartas para recortar · Cut-out cards</h2><div class="cards">'
                 + "".join(cell(i, "card") for i in chunk) + f'</div><p class="draft">{DRAFT}</p></section>')

html = f"""<!DOCTYPE html><html lang="es-MX"><head><meta charset="utf-8"><title>La Lotería de Milo — borrador</title>
<style>
@font-face{{font-family:Baloo2;src:url("{fonts}/Baloo2-Variable.ttf")}}
@font-face{{font-family:Nunito;src:url("{fonts}/Nunito-Variable.ttf")}}
@page{{size:letter;margin:0}}
*{{box-sizing:border-box}} body{{margin:0;font-family:Nunito,sans-serif;color:#3A2A3E}}
.page{{width:8.5in;height:11in;padding:.5in;position:relative;page-break-after:always;background:#FFF4DC;
 border:14px solid #E83E8C;outline:6px solid #19B5B0;outline-offset:-26px}}
h1,h2{{font-family:Baloo2,sans-serif;margin:0}}
.cover{{text-align:center}} .milo{{width:2.3in;margin-top:.15in}}
h1{{font-size:46pt;color:#B8216A;line-height:1}} .en-t{{font-size:16pt;margin:0 0 .2in;color:#0E7C78;font-weight:800}}
.howto{{display:grid;grid-template-columns:1fr 1fr;gap:.25in;text-align:left;font-size:12pt}}
.howto h2{{color:#7954B3;font-size:18pt}} .howto ol{{padding-left:1.2em;margin:.08in 0}}
.tip{{background:#fff;border-radius:14px;padding:.12in .2in;font-size:11pt}}
.bh{{text-align:center;color:#B8216A;font-size:24pt;margin:.1in 0 .2in}}
.board{{display:grid;grid-template-columns:repeat(3,1fr);gap:.12in}}
.cell,.card{{background:#fff;border:3px solid #D97745;border-radius:16px;display:flex;flex-direction:column;align-items:center;padding:.1in;text-align:center}}
.cell{{height:2.65in}} .cell img{{width:1.75in;height:1.75in}}
.cards{{display:grid;grid-template-columns:repeat(2,1fr);gap:.15in}}
.card{{height:2.1in;border-style:dashed}} .card img{{width:1.28in;height:1.28in}}
.cell b,.card b{{font-family:Baloo2,sans-serif;font-size:17pt;line-height:1.1}} .cell i,.card i{{font-size:10pt;color:#5E4B62}}
.cell small,.card small{{font-size:8pt;color:#7954B3;letter-spacing:.02em}}
.draft{{position:absolute;left:.5in;right:.5in;bottom:.32in;text-align:center;font-size:8.5pt;font-weight:800;color:#7954B3;margin:0}}
</style></head><body>{''.join(pages)}</body></html>"""
out = ROOT / "business/lead_magnet/loteria-de-milo.html"
out.write_text(html, encoding="utf-8")
print("html:", out, "páginas:", len(pages))
