# Integración del Little México Art Pack 2.0 — 2026-12-17

**Paquete:** `Little_Mexico_Art_Pack_v2.zip`. Contiene 16 PNG de vocabulario (512×512, RGBA, 202–313 KB), `pack.json` (versión 2.0, ChatGPT) y `NOTAS.md`.

## 0. Migración previa (D-023, decisión del fundador)
Commit separado, antes de importar:
- `vocab.arbol` → `vocab.nopal` («el nopal / the prickly pear cactus»);
- `vocab.globo` → `vocab.piramide` («la pirámide / the pyramid», interpretación ilustrada mesoamericana);
- `vocab.casa`: fachada colonial mexicana;
- `vocab.flor`: dalia; la carta muestra el detalle «dalia · dahlia»;
- el cempasúchil se reserva para Día de Muertos (una prueba impide que aparezca en la lotería);
- el vocabulario bilingüe se genera desde la lista `LOTERIA` de `tools/art/build_vocab_svgs.py` y se referencia por `asset_id`;
- `arbol.svg` y `globo.svg` se conservan solo como placeholders de dos íconos de mundo.

## 1. Validación (sin aplicar)
`python3 tools/art/assets.py import <zip>`: **16 reconocidos, 0 errores**; 11 slots requeridos siguen en placeholder (íconos de mundo). Salida: `validation_dry_run.txt`.

## 2. Integración (`--apply`)
- 16 slots `final` con `pack_version: 2.0`; salida en `validation_apply.txt`.
- Los 8 recursos de la 1.0 no cambian (prueba `test_art_pack_v1_partial_integration`).
- Regenerados: la lotería (HTML + PDF, 7 páginas), la landing (sincronizada), las imágenes de anuncios y `og.png`, y los 4 videos.
- `catalog.js`, `catalog.json`, precios y compras: **sin diferencias**.

## 3. Pruebas
`bash scripts/check.sh` → exit 0 (`check.txt`):
- pytest: 124 passed;
- E2E: 37 pass, 0 fail (incluye la nueva verificación de vocabulario final en la landing).

`dart analyze` + `dart test` con Flutter en el PATH: sin hallazgos; 35 passed.

## 4. Capturas
- `loteria-p1…p7.png`: portada, 4 tablas y 2 hojas de cartas;
- `landing-{desktop,mobile}-{full,vocab}.png`;
- `landing-{es,en}-{movil,escritorio}.png` (prueba E2E);
- `video-*.png`: fotogramas de los 4 videos.

0 imágenes rotas en la lotería y en la landing.

## 5. Pendiente
- 11 íconos de mundo (los 10 premium + Xochimilco).
- Revisión cultural y de derechos: según `pack.json`, el fundador aprobó mariposa, pez, piñata, taco, casa, dalia, nopal y pirámide; **faltan sol, luna, estrella, corazón, maceta, ajolote, aguacate y tortuga**.
- ART-6, peso: el arte final en la landing ya suma ~11 MB.
