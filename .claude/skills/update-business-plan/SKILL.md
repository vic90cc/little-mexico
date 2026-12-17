---
name: update-business-plan
description: Actualiza BUSINESS_PLAN, FINOPS y VALIDATION_PLAN de Little México tras un cambio de catálogo, precios o evidencia, manteniendo hechos e hipótesis separados.
---
# update-business-plan

1. Lee DECISIONS.md (decisiones vigentes) y `business/catalog/catalog.json`.
2. Ejecuta `python3 business/finops/scenarios.py` y copia los números a `business/FINOPS.md` §3 sin redondear de más.
3. Actualiza `business/BUSINESS_PLAN.md` (modelo, precios, gate) y `business/VALIDATION_PLAN.md` si cambian experimentos o gates.
4. Etiqueta cada cifra (HECHO / ESTIMACIÓN / HIPÓTESIS / PENDIENTE). Sin ventas reales, no hay ingresos.
5. `python3 -m pytest -q tests/python` (incluye la prueba de frases prohibidas).
