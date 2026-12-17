---
name: create-world-product
description: Añade un mundo nuevo y su producto individual al catálogo de Little México (world_id permanente, product_id separado, store ids, manifiesto) y verifica con pruebas. Úsala al proponer o dar de alta un mundo.
---
# create-world-product

1. En `business/catalog/catalog.json` añade el mundo en `worlds` (`world_id` snake_case permanente, títulos es/en, `tier`, `status: concept`, `planned_activities`, `skills`, `art`, aprobaciones `pending`).
2. Añade el producto `world_<world_id>` en `products` con `price_tier: single`, `type: non_consumable` y store ids `mx.littlemexico.world.<id>` (Apple) y `world_<id>` (Google).
3. Si existe contenido, crea `apps/mobile/content/worlds/<world_id>/world.json` con el mismo título y `product_id`.
4. Añade su fila de puntajes en `business/prioritization/world_scores.csv` (HIPÓTESIS) y regenera con `--write`.
5. `python3 tools/landing/build_catalog_js.py && python3 -m pytest -q tests/python && (cd packages/little_commerce && dart test)`.

Nunca cambies el `world_id` de un mundo existente: las compras previas dependen de él.
