# Integración del Little México Art Pack 1.0 (parcial) — 2026-12-17

**Paquete:** `Little_Mexico_Art_Pack_v1.zip`, con 8 PNG, `pack.json` (versión 1.0, ChatGPT) y `NOTAS.md`.

## 1. Validación con el importador (antes de aplicar)
`python3 tools/art/assets.py import <zip>`: **8 archivos reconocidos, 0 errores**; 27 slots requeridos siguen con placeholder. Salida completa en `validacion-importador.txt`.

| asset_id | Medidas | Fondo | Peso | Spec |
|---|---|---|---:|---|
| character.milo.main | 1024×1024 | RGBA | 851 KB | 1:1, ≥900, ≤1200 KB ✅ |
| brand.favicon | 512×512 | RGBA | 133 KB | 1:1, ≥512, ≤200 KB ✅ |
| screen.map | 1280×720 | RGB | 1409 KB | 16:9, ≥1280, ≤1500 KB ✅ |
| screen.color_houses | 1280×720 | RGB | 884 KB | ✅ |
| screen.build_house | 1280×720 | RGB | 1418 KB | ✅ |
| screen.count_pots | 1280×720 | RGB | 1390 KB | ✅ |
| world.magical_village.icon | 512×512 | RGBA | 282 KB | 1:1, ≥512, ≤400 KB ✅ |
| world.mexican_kitchen.icon | 512×512 | RGBA | 321 KB | ✅ |

**Revisión visual previa:**
- sin niños reales ni marcas de terceros;
- las 4 pantallas coinciden con lo que describe la landing (color + símbolo, rompecabezas de 4 piezas, conteo de 1 a 3 con puntos, mapa con 3 estaciones);
- el favicon se reconoce a 32 px.

## 2. Integración (`--apply`)
Archivos en `content/art/final/`; los placeholders se conservan; manifiesto actualizado (`status: final`, `pack_version: 1.0`).
Regenerados:
- `catalog.js` (rutas de 2 íconos);
- `index.html`;
- la lotería (HTML + PDF);
- las 7 imágenes de anuncios y `og.png`;
- los **4** videos (A1, B1, A2, B2).

## 3. Regresión
`bash scripts/check.sh`, con exit 0 (`check.txt`):
- pytest **123 passed**;
- E2E **37/37** (+4 de `artpack.test.js`);
- dart **35 passed**.

`catalog.json`, `packages/little_commerce` y la tienda parental: **sin cambios**.

## 4. Capturas
- **Landing:** `inicio-es-escritorio.png`, `inicio-es-movil.png`, `landing-{es,en}-{movil,escritorio}.png` (página completa).
- **Pantallas y mundos:** `pantallas-{es,en}-{movil,escritorio}.png`, con la etiqueta «Concepto ilustrado» / «Illustrated concept»; `mundos-es-escritorio.png`.
- **Anuncios y videos:** `anuncios-regenerados.png`, `videos-cuadros.png` (A1, A2, B1, B2: 4 cuadros cada uno).
