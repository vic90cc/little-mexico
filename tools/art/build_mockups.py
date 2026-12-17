#!/usr/bin/env python3
"""Genera mockups CONCEPTUALES (SVG 800x450) del mapa y de los 3 juegos del vertical slice.

Todos llevan la etiqueta visible «CONCEPTO / PROTOTIPO». Milo se incrusta en línea
(un SVG usado como <img> no puede cargar recursos externos).
Uso: python3 tools/art/build_mockups.py   (ejecutar después de build_vocab_svgs.py)
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "content" / "art"
MILO = (ART / "characters" / "milo.svg").read_text(encoding="utf-8")
MILO_INNER = re.sub(r"^<svg[^>]*>|</svg>\s*$", "", MILO.strip()).replace("<title id=\"t\">", "<title>")


def milo(x, y, w, uid="m"):
    inner = MILO_INNER.replace('id="', f'id="{uid}').replace('url(#', f'url(#{uid}').replace('href="#', f'href="#{uid}')
    return f'<svg x="{x}" y="{y}" width="{w}" height="{w*1.1}" viewBox="0 0 200 220">{inner}</svg>'


def house(x, y, s, color, sym):
    syms = {"heart": "M0 7 C-11 -1 -6 -9 0 -4 C6 -9 11 -1 0 7Z", "sun": "M0 -6 A6 6 0 1 0 0.01 -6Z", "drop": "M0 -8 Q8 1 0 8 Q-8 1 0 -8Z", "moon": "M2 -8 A8 8 0 1 0 8 4 A6 6 0 1 1 2 -8Z"}
    return (f'<g transform="translate({x} {y}) scale({s})">'
            f'<ellipse cx="50" cy="96" rx="48" ry="5" fill="#4A2C2A" opacity=".15"/>'
            f'<rect x="10" y="36" width="80" height="60" rx="5" fill="{color}"/>'
            f'<path d="M2 40 L20 16 H80 L98 40Z" fill="#D97745"/><rect x="2" y="38" width="96" height="5" fill="#B5582C"/>'
            f'<rect x="18" y="50" width="22" height="20" rx="10" fill="#155F87"/><rect x="20" y="52" width="18" height="16" rx="8" fill="#BFE8F2"/>'
            f'<path d="M54 96 V62 a12 12 0 0 1 24 0 V96Z" fill="#8A5A3B"/>'
            f'<circle cx="66" cy="46" r="8" fill="#fff"/><path d="{syms[sym]}" transform="translate(66 46)" fill="{color}"/></g>')


def balloon(x, y, color, sym_path=""):
    return (f'<g transform="translate({x} {y})"><path d="M0 34 Q-4 42 2 52" stroke="#4A2C2A" stroke-width="1.5" fill="none"/>'
            f'<ellipse cx="0" cy="12" rx="18" ry="22" fill="{color}"/><ellipse cx="-7" cy="2" rx="3.5" ry="6" fill="#fff" opacity=".5"/></g>')


def frame(title, body, caption):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 450" role="img" aria-label="{title} — concepto">
<title>{title} — CONCEPTO / PROTOTIPO, no es el producto final</title>
<defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#8FD3E8"/><stop offset=".55" stop-color="#BFE8F2"/><stop offset="1" stop-color="#FFF4DC"/></linearGradient></defs>
<rect width="800" height="450" fill="url(#sky)"/>
<circle cx="690" cy="70" r="60" fill="#FFB52E" opacity=".18"/><circle cx="690" cy="70" r="30" fill="#FFD37A"/>
<path d="M0 270 Q120 220 240 262 T480 255 T800 250 V450 H0Z" fill="#A8D8A0"/>
<path d="M0 300 Q160 268 320 296 T640 290 T800 296 V450 H0Z" fill="#7CC66B"/>
{papel()}
{body}
<rect x="590" y="408" width="200" height="30" rx="15" fill="#4A2C2A" opacity=".8"/>
<text x="690" y="428" text-anchor="middle" font-family="Nunito, Arial, sans-serif" font-size="13" font-weight="800" fill="#fff">CONCEPTO · PROTOTIPO</text>
<text x="20" y="432" font-family="Nunito, Arial, sans-serif" font-size="13" font-weight="700" fill="#4A2C2A" opacity=".8">{caption}</text>
</svg>
'''


def papel(n=12):
    cols = ["#E83E8C", "#FFB52E", "#19B5B0", "#7954B3", "#38A169", "#2589BD"]
    w = 800 / n
    out = ['<path d="M0 4 Q400 16 800 4" stroke="#4A2C2A" stroke-opacity=".5" stroke-width="2" fill="none"/>']
    for i in range(n):
        x = i * w + w * 0.08
        out.append(f'<path d="M{x:.0f} 6 h{w*0.84:.0f} v34 l-{w*0.14:.0f} 6 l-{w*0.14:.0f} -6 l-{w*0.14:.0f} 6 l-{w*0.14:.0f} -6 l-{w*0.14:.0f} 6 l-{w*0.14:.0f} -6 Z" fill="{cols[i % 6]}"/>'
                   f'<circle cx="{x + w*0.42:.0f}" cy="22" r="6" fill="#BFE8F2"/>')
    return "".join(out)


def bubble(x, y, text, w=330):
    return (f'<g transform="translate({x} {y})"><rect width="{w}" height="46" rx="20" fill="#fff" stroke="#E83E8C" stroke-opacity=".35" stroke-width="3"/>'
            f'<text x="18" y="30" font-family="Baloo2, Nunito, Arial, sans-serif" font-size="19" font-weight="800" fill="#4A2C2A">{text}</text></g>')


def controls():
    return ('<g><circle cx="44" cy="74" r="28" fill="#19B5B0"/><path d="M32 76 L44 64 L56 76 M36 74 V86 H52 V74" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
            '<circle cx="112" cy="74" r="28" fill="#7954B3"/><path d="M102 68 h6 l8 -7 v26 l-8 -7 h-6z" fill="#fff"/><path d="M120 66 q6 8 0 16" stroke="#fff" stroke-width="3" fill="none"/></g>')


screens = {
    "map": frame("Mapa del pueblito", (
        '<ellipse cx="330" cy="380" rx="210" ry="62" fill="#EBD9B4"/>'
        '<g transform="translate(330 330)"><rect x="-90" y="-8" width="180" height="20" rx="6" fill="#EBD9B4"/>'
        + "".join(f'<rect x="{-72 + i*29}" y="-90" width="8" height="82" fill="#fff"/>' for i in range(6))
        + '<path d="M-100 -88 Q0 -170 100 -88Z" fill="#2E9E7E"/><rect x="-102" y="-92" width="204" height="8" fill="#FFB52E"/></g>'
        + house(30, 200, 1.1, "#E83E8C", "heart") + house(120, 215, 1.0, "#FFB52E", "sun") + house(560, 205, 1.15, "#7954B3", "moon")
        + '<g transform="translate(450 330)"><rect x="0" y="40" width="110" height="12" rx="4" fill="#B07A4F"/>'
        + "".join(f'<path d="M{8+i*26} 14 h20 l-3 26 h-14z" fill="#D97745"/><circle cx="{18+i*26}" cy="8" r="8" fill="#FFB52E"/>' for i in range(4)) + '</g>'
        + '<g transform="translate(690 250)"><rect x="0" y="40" width="90" height="70" rx="8" fill="#C98B5A"/>'
        + "".join(f'<rect x="{i*15}" y="0" width="15" height="26" fill="{"#E83E8C" if i%2==0 else "#fff"}"/>' for i in range(6)) + '</g>'
        + milo(255, 300, 110, "a")
        + '<g transform="translate(20 52)"><circle cx="30" cy="30" r="30" fill="#7954B3"/><rect x="16" y="16" width="28" height="30" rx="4" fill="#fff"/><path d="M30 18 V46" stroke="#7954B3" stroke-width="3"/></g>'
        + bubble(390, 60, "¡Toca una casita para jugar!", 300)
    ), "Mapa: plaza, kiosco, casas de colores, puesto de macetas y cocinita (decorativa)."),
    "color_houses": frame("Las casas de colores", (
        controls() + bubble(190, 52, "Lleva cada globo a su casa", 300)
        + balloon(260, 140, "#E83E8C") + balloon(330, 150, "#19B5B0") + balloon(400, 140, "#E83E8C") + balloon(470, 150, "#19B5B0")
        + '<circle cx="330" cy="162" r="30" fill="none" stroke="#19B5B0" stroke-width="5" opacity=".6"/>'
        + house(150, 240, 1.7, "#E83E8C", "heart") + house(470, 240, 1.7, "#19B5B0", "drop")
        + milo(20, 300, 100, "b")
    ), "Juego 1 · Clasificación por color + símbolo; arrastrar o tocar globo → casa."),
    "build_house": frame("Construye tu casita", (
        controls() + bubble(190, 52, "Pon cada pieza en su lugar", 300)
        + '<g transform="translate(120 120)"><rect width="260" height="260" rx="12" fill="#fff" opacity=".6"/>'
        + house(20, 40, 2.2, "#7954B3", "moon").replace('<g transform', '<g opacity=".25" transform')
        + '<path d="M130 0 V260" stroke="#fff" stroke-width="4"/><rect width="130" height="260" rx="12" fill="#7954B3" opacity=".9"/>'
        + '<rect x="0" y="0" width="130" height="260" rx="12" fill="none" stroke="#38A169" stroke-width="5"/></g>'
        + '<g transform="translate(470 170)"><rect width="130" height="260" rx="12" fill="#B9A0E0" stroke="#fff" stroke-width="4"/>'
        + '<rect x="30" y="140" width="50" height="120" rx="25" fill="#8A5A3B"/><circle cx="55" cy="90" r="16" fill="#fff"/></g>'
        + '<path d="M455 300 q-30 -20 -60 0" stroke="#19B5B0" stroke-width="5" fill="none" stroke-dasharray="8 8"/>'
        + milo(640, 300, 100, "c")
    ), "Juego 2 · Rompecabezas 2→4 piezas con silueta e imantado asistido."),
    "count_pots": frame("Cuenta las macetas", (
        controls() + bubble(190, 52, "¿Cuántas macetas hay?", 260)
        + "".join(f'<g transform="translate({220 + i*130} 150)"><path d="M10 60 h70 l-10 60 h-50z" fill="#D97745"/><rect x="4" y="52" width="82" height="14" rx="4" fill="#C96A3B"/>'
                  f'<path d="M45 52 V24" stroke="#38A169" stroke-width="5"/><circle cx="45" cy="18" r="18" fill="#FFB52E"/>'
                  + (f'<circle cx="82" cy="10" r="16" fill="#19B5B0"/><text x="82" y="17" text-anchor="middle" font-family="Baloo2, Arial, sans-serif" font-size="20" font-weight="800" fill="#fff">{i+1}</text>' if i < 2 else '')
                  + '</g>' for i in range(3))
        + "".join(f'<g transform="translate({250 + i*110} 330)"><circle cx="40" cy="40" r="42" fill="#C9891A"/><circle cx="40" cy="36" r="40" fill="#FFB52E"/>'
                  f'<text x="40" y="44" text-anchor="middle" font-family="Baloo2, Arial, sans-serif" font-size="34" font-weight="800" fill="#4A2C2A">{n}</text>'
                  + "".join(f'<circle cx="{28 + k*12}" cy="62" r="4" fill="#4A2C2A"/>' for k in range(n)) + '</g>' for i, n in enumerate([2, 3, 4]))
        + milo(30, 300, 100, "d")
    ), "Juego 3 · Conteo 1–3: tocar para contar y elegir número con puntos."),
}

out = ART / "mockups"
out.mkdir(parents=True, exist_ok=True)
for k, v in screens.items():
    (out / f"{k}.svg").write_text(v, encoding="utf-8")

# Ícono de ajolote del vocabulario: Milo en línea (para <img>)
(ART / "vocab" / "ajolote.svg").write_text(
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" role="img" aria-label="el ajolote / the axolotl">'
    '<title>el ajolote / the axolotl — arte original provisional</title>' + milo(4, -2, 92, "v") + '</svg>\n', encoding="utf-8")
print("mockups:", ", ".join(screens))
