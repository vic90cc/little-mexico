---
name: create-product-bundle
description: Crea o ajusta un paquete de mundos de Little México en catalog.json, comprobando que sus mundos existan, que cueste menos que los individuales y que no se venda antes de tiempo.
---
# create-product-bundle

1. Elige el `price_tier` (explorer_bundle 2, family_bundle 3, adventures_collection 6, grand_collection 12) y lista exactamente esos `world_ids` premium.
2. `product_id` con prefijo `bundle_` o `collection_`; store ids propios; `type: non_consumable`.
3. Verifica: precio < suma de individuales; sin el mundo gratuito; sin duplicados; sin texto que prometa mundos futuros.
4. La disponibilidad la calcula `little_commerce` (`comingSoon` hasta que todos sus mundos estén `released`). No la fuerces a mano.
5. Ejecuta `python3 -m pytest -q tests/python` y `dart test` en `packages/little_commerce`.
6. Revisa con el asesor (`advise()`) el caso de un comprador que ya tiene uno de sus mundos.
