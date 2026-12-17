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
