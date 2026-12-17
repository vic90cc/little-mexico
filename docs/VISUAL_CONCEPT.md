# Concepto visual (Fase 0)

> **D-022 (2026-12-17):** la dirección artística y el arte definitivo se hacen **fuera de este repositorio, con ChatGPT** (Little México Art Pack). Todo lo descrito aquí es **placeholder temporal** y no se sigue rediseñando. Formatos y requisitos de integración: [ART_PACK_SPEC.md](ART_PACK_SPEC.md).

**Estado:** concepto y prototipo. Todo el arte es **original**: vectores escritos en código por el equipo. Es **provisional**: no es arte final ni pasó revisión cultural o pedagógica. Cada mockup lleva una etiqueta visible «CONCEPTO · PROTOTIPO».

## Milo (protagonista)

- **Archivo:** `content/art/characters/milo.svg` (viewBox 200×220).
- **Especie:** ajolote rosa (*Ambystoma mexicanum*, especie endémica de Xochimilco).
- **Silueta:** cabeza ancha y redonda con 3 pares de branquias externas a cada lado, con puntas redondeadas de color rosa mexicano. Ojos grandes con dos brillos y sonrisa abierta. Pañoleta turquesa como seña de identidad y cola con aleta suave.
- **Paleta:**
  - cuerpo: #F7A1C4 → #E83E8C;
  - branquias: #E83E8C;
  - pañoleta: #19B5B0;
  - línea: #3A2A3E.
- **Proporciones:** la cabeza ocupa ~55% de la altura (lectura «bebé» a 3–5 años).
- **Reglas de consistencia (iniciales):**
  - siempre lleva la pañoleta turquesa;
  - siempre muestra 3 branquias por lado;
  - no lleva ropa estereotipada (sombrero de charro, sarape) como chiste;
  - tiene expresiones amables;
  - nunca da miedo ni muestra sarcasmo.
- **Pendiente:** Character Bible completa (vistas, expresiones, poses y voz) en la Fase 1.

## Mapa — «Mi pueblito mágico» (`content/art/mockups/map.svg`)

El mapa muestra:

- una plaza con kiosco;
- casas de colores: rosa, amarillo, turquesa y morado, con puertas redondas;
- papel picado en la parte superior;
- macetas;
- un puesto con toldo;
- Milo como guía, con una burbuja de diálogo.

Es un mapa para explorar, no un menú de botones.

## Tres pantallas de juego (las del vertical slice)

| Archivo | Juego | Mecánica | Objetivo educativo |
|---|---|---|---|
| `mockups/color_houses.svg` | Las casas de colores | Clasificar: llevar cada globo a la casa de su color. El color va acompañado de un **símbolo**, por accesibilidad | Discriminar colores y emparejar |
| `mockups/build_house.svg` | Construye tu casita | Puzzle de 2 a 4 piezas con silueta guía | Relación parte-todo y coordinación |
| `mockups/count_pots.svg` | Cuenta las macetas | Contar de 1 a 3; las respuestas muestran número y puntos | Correspondencia uno a uno y cardinalidad |

Reglas comunes:

- botones de 64 px o más;
- un solo objetivo por pantalla;
- sin temporizadores ni castigos;
- botones de casa y audio en la esquina.

## Vocabulario (lead magnet y anuncio B1)

Son 16 ilustraciones en `content/art/vocab/` con su palabra en español y en inglés: sol, luna, estrella, corazón, casa, flor, árbol, globo, maceta, ajolote, aguacate, tortuga, mariposa, pez, piñata y taco. Están en el PDF `business/lead_magnet/loteria-de-milo.pdf`, que es un **borrador no publicable** hasta la revisión cultural.

## Guion de video de demo (20 s, ES; versión EN con subtítulos)

**Rótulo permanente en la esquina:** «Concepto · prototipo».

| Tiempo | Imagen | Audio / texto |
|---|---|---|
| 0–3 s | Banda de papel picado y Milo aparece saludando | Marimba suave (original o con licencia). Texto: «¿Tus hijos crecen lejos de México?» |
| 3–8 s | Zoom al mapa del pueblito; se ilumina la casa rosa | Voz adulta: «Estamos creando un pedacito de México para jugar». |
| 8–12 s | *Las casas de colores*: un globo vuela a su casa | Efecto suave. Texto: «Colores, números y primeras palabras». |
| 12–16 s | *Cuenta las macetas*: toque en «3» y Milo celebra | Voz: «Sin anuncios, para jugar en familia». |
| 16–20 s | Logo Little México y botón | Texto: «En desarrollo · Únete a la beta para padres». |

**Producción:** se puede animar desde los SVG existentes con herramientas locales (por ejemplo, Playwright para grabar una animación CSS). Pendiente: elegir la voz (el fundador u otra persona adulta, con su consentimiento) y la música (original o con licencia verificable).

## Cómo regenerar

```bash
python3 tools/art/build_vocab_svgs.py && python3 tools/art/build_mockups.py && bash tools/art/sync_landing_assets.sh
```
