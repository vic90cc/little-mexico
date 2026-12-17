#!/usr/bin/env python3
"""Genera las ilustraciones ORIGINALES de vocabulario (SVG, 100x100) para landing y lotería.

Arte vectorial propio del proyecto, provisional (pendiente de dirección de arte).
Uso: python3 tools/art/build_vocab_svgs.py
"""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "content" / "art" / "vocab"
ROSA, TURQ, CEMP, JADE, CEN, MOR, CREMA, TERRA, CACAO = "#E83E8C", "#19B5B0", "#FFB52E", "#38A169", "#2589BD", "#7954B3", "#FFF4DC", "#D97745", "#4A2C2A"
SH = '<ellipse cx="50" cy="93" rx="30" ry="4" fill="#4A2C2A" opacity=".15"/>'

ICONS = {
    "sol": ("el sol", "the sun", f'<circle cx="50" cy="50" r="34" fill="{CEMP}" opacity=".25"/>' + "".join(
        f'<rect x="47" y="8" width="6" height="14" rx="3" fill="{CEMP}" transform="rotate({a} 50 50)"/>' for a in range(0, 360, 45))
        + f'<circle cx="50" cy="50" r="22" fill="{CEMP}"/><circle cx="43" cy="47" r="2.5" fill="{CACAO}"/><circle cx="57" cy="47" r="2.5" fill="{CACAO}"/><path d="M42 56 Q50 63 58 56" stroke="{CACAO}" stroke-width="2.5" fill="none" stroke-linecap="round"/>'),
    "luna": ("la luna", "the moon", f'<path d="M62 14 A36 36 0 1 0 86 70 A28 28 0 1 1 62 14 Z" fill="{MOR}"/><circle cx="40" cy="58" r="3" fill="#fff" opacity=".5"/><circle cx="52" cy="76" r="2" fill="#fff" opacity=".5"/>'),
    "estrella": ("la estrella", "the star", f'<path d="M50 10 L61 37 L90 39 L67 57 L75 86 L50 70 L25 86 L33 57 L10 39 L39 37 Z" fill="{CEMP}" stroke="#E79A10" stroke-width="3" stroke-linejoin="round"/>'),
    "corazon": ("el corazón", "the heart", f'<path d="M50 86 C10 60 12 24 34 20 C44 18 50 26 50 32 C50 26 56 18 66 20 C88 24 90 60 50 86 Z" fill="{ROSA}"/><path d="M30 34 Q34 26 42 27" stroke="#fff" stroke-width="4" fill="none" stroke-linecap="round" opacity=".6"/>'),
    "casa": ("la casa", "the house", SH + f'<rect x="20" y="44" width="60" height="46" rx="4" fill="{TURQ}"/><path d="M12 48 L50 16 L88 48 Z" fill="{TERRA}"/><path d="M42 90 V66 a8 8 0 0 1 16 0 V90 Z" fill="#8A5A3B"/><rect x="26" y="54" width="12" height="12" rx="6" fill="#BFE8F2"/>'),
    "flor": ("la flor", "the flower", f'<path d="M50 52 V90" stroke="{JADE}" stroke-width="5"/><ellipse cx="38" cy="76" rx="10" ry="5" fill="{JADE}"/>' + "".join(
        f'<ellipse cx="50" cy="24" rx="9" ry="15" fill="{ROSA}" transform="rotate({a} 50 40)"/>' for a in range(0, 360, 60)) + f'<circle cx="50" cy="40" r="9" fill="{CEMP}"/>'),
    "arbol": ("el árbol", "the tree", SH + f'<rect x="44" y="56" width="12" height="36" rx="5" fill="#8A5A3B"/><circle cx="34" cy="48" r="20" fill="#2E8B57"/><circle cx="66" cy="48" r="20" fill="{JADE}"/><circle cx="50" cy="30" r="22" fill="{JADE}"/><circle cx="44" cy="24" r="8" fill="#6FCB8F"/>'),
    "globo": ("el globo", "the balloon", f'<path d="M50 70 Q44 80 52 94" stroke="{CACAO}" stroke-width="2" fill="none"/><ellipse cx="50" cy="38" rx="28" ry="32" fill="{MOR}"/><path d="M46 70 L54 70 L50 76 Z" fill="{MOR}"/><ellipse cx="38" cy="24" rx="5" ry="8" fill="#fff" opacity=".5"/>'),
    # D-023: placeholders técnicos de los slots nuevos (el arte definitivo llega en el Art Pack)
    "nopal": ("el nopal", "the prickly pear cactus", SH + f'<ellipse cx="50" cy="66" rx="16" ry="22" fill="{JADE}"/><ellipse cx="34" cy="38" rx="12" ry="16" fill="#2E8B57" transform="rotate(-20 34 38)"/><ellipse cx="66" cy="40" rx="11" ry="15" fill="{JADE}" transform="rotate(18 66 40)"/><circle cx="30" cy="22" r="5" fill="{ROSA}"/><circle cx="70" cy="25" r="5" fill="{ROSA}"/>'),
    "piramide": ("la pirámide", "the pyramid", SH + f'<path d="M14 90 H86 L80 76 H20 Z" fill="{TERRA}"/><path d="M22 76 H78 L72 60 H28 Z" fill="#C96A3B"/><path d="M30 60 H70 L64 44 H36 Z" fill="{TERRA}"/><path d="M38 44 H62 L58 30 H42 Z" fill="#C96A3B"/><rect x="44" y="20" width="12" height="10" fill="{TERRA}"/><rect x="46" y="44" width="8" height="46" fill="#E0B07A"/>'),
    "maceta": ("la maceta", "the flower pot", f'<path d="M50 50 V28" stroke="{JADE}" stroke-width="4"/>' + "".join(
        f'<circle cx="{50+dx}" cy="{24+dy}" r="7" fill="{CEMP}"/>' for dx, dy in [(-8, 0), (8, 0), (0, -8), (0, 8), (0, 0)]) + f'<path d="M28 52 H72 L66 90 H34 Z" fill="{TERRA}"/><rect x="24" y="46" width="52" height="10" rx="3" fill="#C96A3B"/><rect x="32" y="66" width="36" height="6" fill="{CREMA}"/>'),
    "ajolote": ("el ajolote", "the axolotl", '<image href="../characters/milo.svg" x="2" y="0" width="96" height="100"/>'),
    "aguacate": ("el aguacate", "the avocado", f'<path d="M50 10 C70 10 80 40 82 60 C84 82 68 92 50 92 C32 92 16 82 18 60 C20 40 30 10 50 10 Z" fill="#2F6B3A"/><path d="M50 18 C66 18 74 44 75 61 C76 79 64 85 50 85 C36 85 24 79 25 61 C26 44 34 18 50 18 Z" fill="#B8D86B"/><circle cx="50" cy="62" r="15" fill="#8A5A3B"/>'),
    "tortuga": ("la tortuga", "the turtle", SH + f'<ellipse cx="80" cy="64" rx="10" ry="8" fill="#7CC66B"/><ellipse cx="30" cy="80" rx="8" ry="5" fill="#7CC66B"/><ellipse cx="66" cy="82" rx="8" ry="5" fill="#7CC66B"/><ellipse cx="48" cy="62" rx="32" ry="22" fill="{JADE}"/><path d="M36 50 L48 44 L60 50 L60 66 L48 72 L36 66 Z" fill="#2E8B57"/><circle cx="83" cy="62" r="2" fill="{CACAO}"/>'),
    "mariposa": ("la mariposa", "the butterfly", f'<ellipse cx="32" cy="36" rx="20" ry="22" fill="#F28C28"/><ellipse cx="68" cy="36" rx="20" ry="22" fill="#F28C28"/><ellipse cx="34" cy="68" rx="15" ry="16" fill="#F28C28"/><ellipse cx="66" cy="68" rx="15" ry="16" fill="#F28C28"/><g fill="none" stroke="{CACAO}" stroke-width="3"><ellipse cx="32" cy="36" rx="20" ry="22"/><ellipse cx="68" cy="36" rx="20" ry="22"/><ellipse cx="34" cy="68" rx="15" ry="16"/><ellipse cx="66" cy="68" rx="15" ry="16"/></g><rect x="46" y="22" width="8" height="62" rx="4" fill="{CACAO}"/><g fill="#fff"><circle cx="20" cy="26" r="3"/><circle cx="80" cy="26" r="3"/><circle cx="26" cy="74" r="2.5"/><circle cx="74" cy="74" r="2.5"/></g>'),
    "pez": ("el pez", "the fish", f'<path d="M78 50 L94 34 L94 66 Z" fill="{CEN}"/><ellipse cx="46" cy="50" rx="36" ry="24" fill="{CEN}"/><path d="M40 30 Q50 40 40 70" stroke="#fff" stroke-width="3" fill="none" opacity=".5"/><circle cx="24" cy="46" r="4" fill="#fff"/><circle cx="23" cy="46" r="2" fill="{CACAO}"/>'),
    "pinata": ("la piñata", "the piñata", f'<path d="M50 4 V20" stroke="{CACAO}" stroke-width="2"/><circle cx="50" cy="50" r="22" fill="{ROSA}"/>' + "".join(
        f'<path d="M50 50 L{50+30*c} {50+30*s} " stroke="{col}" stroke-width="12" stroke-linecap="round"/>' for (c, s, col) in [(0, -1, CEMP), (0.95, -0.31, TURQ), (0.59, 0.81, MOR), (-0.59, 0.81, JADE), (-0.95, -0.31, CEN)])
        + f'<circle cx="50" cy="50" r="18" fill="{ROSA}"/><circle cx="50" cy="50" r="7" fill="{CEMP}"/>'),
    "taco": ("el taco", "the taco", SH + f'<path d="M14 74 A36 36 0 0 1 86 74 Z" fill="#F3D27A"/><path d="M22 64 Q30 52 40 60 Q50 48 60 60 Q70 52 78 64" stroke="{JADE}" stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="38" cy="66" r="4" fill="{ROSA}"/><circle cx="58" cy="64" r="4" fill="{ROSA}"/><path d="M14 74 A36 36 0 0 1 86 74" stroke="#D9A441" stroke-width="4" fill="none"/>'),
}


# Vocabulario bilingüe de la lotería (16 cartas, en orden). FUENTE DE VERDAD de las palabras.
# D-023 (aprobado por el fundador): árbol → nopal, globo → pirámide; la flor se ilustra como dalia;
# el cempasúchil se reserva para el mundo Día de Muertos. «arbol» y «globo» siguen existiendo solo como
# placeholders de íconos de mundo (asset_manifest.json), no como cartas.
LOTERIA = ["sol", "luna", "estrella", "corazon", "casa", "flor", "nopal", "piramide",
           "maceta", "ajolote", "aguacate", "tortuga", "mariposa", "pez", "pinata", "taco"]
NOTES = {"flor": {"es": "dalia", "en": "dahlia"}}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for key, (es, en, body) in ICONS.items():
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" role="img" aria-label="{es} / {en}">'
               f'<title>{es} / {en} — arte original provisional</title>{body}</svg>\n')
        (OUT / f"{key}.svg").write_text(svg, encoding="utf-8")
    index = []
    for key in LOTERIA:
        es, en, _ = ICONS[key]
        entry = {"id": key, "es": es, "en": en, "asset_id": f"vocab.{key}"}
        if key in NOTES:
            entry["note"] = NOTES[key]
        index.append(entry)
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{len(index)} ilustraciones en {OUT}")


if __name__ == "__main__":
    main()
