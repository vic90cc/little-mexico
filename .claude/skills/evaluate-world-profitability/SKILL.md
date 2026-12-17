---
name: evaluate-world-profitability
description: Calcula costo, punto de equilibrio y margen de un mundo de Little México con business/finops/world_profitability.py, separando hipótesis de ventas reales.
---
# evaluate-world-profitability

1. Edita la fila del mundo en `business/finops/world_profitability.csv` (horas, valor hora, arte, audio, revisión cultural, pruebas, mantenimiento, precio, comisión, reembolsos).
2. `actual_units` solo con ventas reales de la consola de la tienda; vacío = sin datos.
3. `python3 business/finops/world_profitability.py` y `python3 -m pytest -q tests/python/test_world_profitability.py`.
4. Reporta costo en efectivo y costo total (con tiempo valorado) por separado, con el equilibrio en unidades.
