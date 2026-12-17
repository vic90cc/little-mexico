# Arquitectura y modelo de datos (v2)

## Componentes
```
business/catalog/catalog.json ──► tools/landing/build_catalog_js.py ──► apps/landing/catalog.js (landing)
            │
            └──► packages/little_commerce (Dart puro, sin Flutter)
                   catalog.dart          ProductCatalog, World, DigitalProduct, disponibilidad
                   transactions.dart     StoreTransaction (Purchase/PurchaseTransaction)
                   entitlements.dart     resolveEntitlements → PurchaseEntitlement por mundo
                   purchase_advisor.dart solapamiento de paquetes y sugerencias
                   purchase_provider.dart interfaz PurchaseProvider + StoreProduct
                   mock_purchase_provider.dart simulador
                   purchase_service.dart orquestación: puerta parental, almacén, restauración, offline
apps/mobile/ (PAUSADO) ── en Fase 1 dependerá de little_commerce (path dependency) y reemplazará
                          lib/integrations/purchases/* (modelo de suscripción v1).
```
Principio: el acceso se decide **por mundo**. Un producto (individual o paquete) solo es un conjunto de `world_ids`; añadir un mundo o paquete es un cambio de datos, no de código (probado).

## Recursos gráficos desacoplados (D-022)
- **Identificadores:** el código usa un `asset_id` estable (`character.milo.main`, `screen.map`, `vocab.sol`, `world.<world_id>.icon`…), nunca una ruta. `content/art/asset_manifest.json` resuelve cada id a su archivo vigente, con su estado (placeholder / final), su especificación técnica y quién lo usa.
- **Consumidores:**
  - el catálogo guarda `art_id`, y `build_catalog_js.py` le pasa a la landing y a la tienda parental la ruta ya resuelta;
  - `index.html` marca cada imagen con `data-asset`, y `assets.py sync` reescribe `src` y ajusta el alto proporcional;
  - los generadores de videos e imágenes usan `asset_paths.js`, que se genera desde el manifiesto;
  - la lotería imprimible resuelve por id.
- **Integración:** `python3 tools/art/assets.py import <pack> [--apply]` valida el Art Pack (formato, proporción, tamaño, transparencia, seguridad del SVG, procedencia) y copia los archivos a `content/art/final/`. Los placeholders se conservan. Ver docs/ART_PACK_SPEC.md.
- **Variantes web ligeras (ART-6, D-024):**
  - la landing no sirve los originales del Art Pack;
  - `assets.py sync` genera con ffmpeg una variante por uso: WebP al doble del `width` de la etiqueta (retina), íconos de mundo a 128 px y favicon PNG de 64 px;
  - el nombre lleva el hash del original y de la receta (`<asset_id>-<ancho>-<hash>.webp`): solo se regenera si el arte cambia y no hay caché vieja;
  - las variantes se versionan, así que sin ffmpeg se reutilizan; se borran las huérfanas;
  - los anuncios, los videos y la lotería impresa siguen usando los originales de `content/art/final/`;
  - presupuesto de peso: ≤ 300 KB de arte inicial y ≤ 1.5 MB en total (prueba `test_landing_art_weight_budget`); medir con `python3 tools/art/assets.py weight`.
- **Flutter (en pausa):** cuando se reanude, el `pubspec.yaml` y las rutas del juego se generarán desde el mismo manifiesto.

## Entidades del brief §5 → implementación
| Entidad | Dónde | Estado |
|---|---|---|
| World | `catalog.json:worlds` + `World` | Implementado |
| Activity | manifiestos `apps/mobile/content/worlds/*/activities` | Prototipo pausado |
| DigitalProduct | `catalog.json:products` + `DigitalProduct` | Implementado |
| ProductBundle / BundleItem | `DigitalProduct(kind: bundle, worldIds)` | Implementado (BundleItem = elemento de `world_ids`) |
| ProductCatalog | `ProductCatalog.fromJson` con validación | Implementado |
| StoreProductMapping | `store_ids` {apple, google} por producto; búsqueda `byStoreId` | Implementado |
| Purchase / PurchaseTransaction | `StoreTransaction` (estado, `originalTransactionId`, verificada) | Implementado |
| PurchaseEntitlement | `Entitlements.sources` (mundo → transacciones) | Implementado |
| PurchaseRestoration | `PurchaseService.restore` → `RestorationResult` | Implementado (simulado) |
| ProductAvailability | `ProductAvailability` calculada (released + aprobaciones) | Implementado |
| ContentManifest / ContentVersion | `world.json` con `version` y `product_id`; prueba de coherencia con el catálogo | Parcial (validador en pytest) |

## Persistencia local (Fase 1, diseñada)
SQLite en el dispositivo: tabla `purchase_transactions` (dedupe_key PK, product_id, state, verified, purchased_at) y `entitlement_snapshot` (JSON, catalog_version). El progreso del niño vive en tablas separadas y nunca se borra por cambios de compras. Sin cuentas ni servidor.

## Reglas de resolución
- Gana el último estado por `originalTransactionId`; duplicados no suman.
- Solo `purchased` + verificada otorga acceso; `pending` no; `refunded` y `revoked` retiran.
- Producto retirado sigue otorgando acceso; producto desconocido o suscripción → anomalía sin acceso.
- Arranque sin red: snapshot local primero; la tienda actualiza después.
