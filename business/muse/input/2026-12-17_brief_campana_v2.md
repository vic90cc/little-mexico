# Brief para Muse — campaña de validación v2 (Little México)

**Fecha:** 2026-12-17 · **De:** fundador (preparado por Claude Code) · **Estado:** borrador, nada se publica sin aprobación del fundador.

## 1. Producto (lo que es verdad hoy)
- Little México es un **concepto** de app infantil (3–5 años) sobre cultura mexicana y primeras palabras en español. **La app no existe todavía** y **nada está a la venta**.
- Modelo previsto: un mundo gratis (*Mi pueblito mágico*) y mundos o paquetes de **pago único**, sin mensualidades obligatorias, sin anuncios. Precios hipotéticos: US$4.99 un mundo; US$12.99 un paquete de 3.
- Mercado: adultos de Los Ángeles (EUA), en inglés y español. México es secundario.
- Lo que pedimos a las familias: unirse a la **beta para padres** (formulario en la landing).

## 2. Qué queremos probar
| Experimento | Variante 1 | Variante 2 | URL de destino |
|---|---|---|---|
| EXP-C (mensaje) | Identidad mexicana: «Un pedacito de México para las grandes aventuras de tus hijos» | Español: «Descubre el español jugando» | `?msg=roots` / `?msg=spanish` |
| EXP-D (mensaje) | Valor educativo | Sin mensualidades: «Compra tus aventuras favoritas una sola vez» | `?msg=edu` / `?msg=nofee` |
| EXP-A / B (oferta) | Un mundo US$4.99 | Paquete familiar de 3 mundos US$12.99 | `&offer=single` / `&offer=bundle3` |

URL completa: `https://<dominio-pendiente>/?msg=<msg>&offer=<offer>&lang=<es|en>&utm_source=meta&utm_medium=paid_social&utm_campaign=lm_val_la_<msg>_<offer>&utm_content=<creative_id>`

## 3. Material disponible (original del proyecto)
- Videos verticales de concepto, sin audio: `content/video/A1-plaza-es.mp4` (15 s) y `content/video/B1-palabras-en.mp4` (20 s).
- Arte SVG: Milo (`content/art/characters/milo.svg`), mapa y escenas (`content/art/mockups/`), 16 íconos (`content/art/vocab/`).
- Lotería imprimible (borrador, **no usar** hasta su revisión cultural).

## 4. Lo que pedimos a Muse
1. **4 variantes de copy por experimento** (C y D), ES y EN, para Feed y Reels: texto principal (≤ 125 caracteres), título (≤ 40), CTA.
2. **Guion de voz** de 15 s para A1 (ES) y B1 (EN), para que el fundador lo grabe.
3. Recomendación de qué 2 creativos usar en T1 (≈ US$33) y por qué.
4. Después de la campaña: resultados en las plantillas de `business/muse/templates/` (CSV/JSON), con `evidence_type` en cada fila.

## 5. Reglas obligatorias
- Decir siempre «concepto», «en desarrollo» o «beta»; nunca «descárgala», «disponible» ni fechas.
- Sin afirmaciones de aprendizaje («mejora…», «comprobado»), sin testimonios ni cifras inventadas, sin «100% privado».
- Sin urgencia («solo hoy», contadores), sin precios tachados, sin «acceso de por vida a todos los mundos».
- Ninguna imagen de niños reales; ningún mensaje dirigido a niños.
- Segmentación: adultos, ubicación e idioma. **Nunca** por etnia, afinidad hispana ni datos de menores.
- Sin datos personales en lo que nos devuelvas: solo agregados (sin correos, nombres ni teléfonos).
- Respeto cultural: nada de estereotipos (sombrero y sarape como chiste, etc.).

## 6. Cómo validamos lo que llegue
`python3 business/muse/validate.py <archivos>`. Una recomendación sin evidencia o sin `requires_founder_approval: true` se rechaza.
