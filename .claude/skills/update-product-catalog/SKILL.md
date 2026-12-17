---
name: update-product-catalog
description: Cambia precios, estados o aprobaciones en business/catalog/catalog.json de Little México y propaga el cambio (catalog.js, manifiestos, pruebas). Úsala para cualquier cambio del catálogo comercial.
---
# update-product-catalog

1. Edita solo `business/catalog/catalog.json` (sube `catalog_version` con semver: precio = minor, nuevo producto = minor, cambio de esquema = major).
2. `python3 tools/landing/build_catalog_js.py`.
3. `bash scripts/check.sh`.
4. Un mundo pasa a `released` solo con la Definition of Done y las aprobaciones cultural y pedagógica.
5. Registra cambios de precio en DECISIONS.md (son hipótesis aprobadas por el fundador).
