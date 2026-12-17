---
name: build-landing
description: Modifica la landing estática de Little México (apps/landing) manteniendo ES/EN, variantes A/B, catálogo desde catalog.json, cero red y cero trackers; ejecuta las pruebas E2E.
---
# build-landing

## Pasos
1. Los textos van en `apps/landing/app.js` (diccionario I18N, `es` y `en`, con las mismas claves). En el HTML, los textos se marcan con `data-i18n`.
2. Los precios, mundos y CTA nunca se escriben a mano: edita `business/catalog/catalog.json` o `business/experiments/experiments.json` y luego ejecuta `python3 tools/landing/build_catalog_js.py`.
3. Si cambias arte, ejecuta `bash tools/art/sync_landing_assets.sh`.
4. Ejecuta `node --test tests/landing/*.test.js`: deben pasar todas las pruebas. Revisa las capturas en `docs/evidence/landing/`.

## Restricciones
- No uses recursos externos (fuentes, CDN, analítica): la CSP y los tests lo impiden.
- El formulario permanece en modo demo hasta la aprobación A2.
- No añadas campos sobre menores.
- La landing no vende: no hay botones de compra de mundos; la compra futura ocurre solo en el área parental de la app.
