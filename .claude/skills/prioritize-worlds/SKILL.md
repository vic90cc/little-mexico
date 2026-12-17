---
name: prioritize-worlds
description: Recalcula la matriz de priorización de mundos de Little México (pesos del brief v2) y propone cambios de orden; el roadmap solo cambia con aprobación del fundador.
---
# prioritize-worlds

1. Ajusta puntajes 0–5 en `business/prioritization/world_scores.csv` citando la evidencia (`observed_demand` > 0 solo con registros, reservas o ventas reales).
2. `python3 business/prioritization/prioritize.py` para ver el ranking.
3. Con aprobación: `--write` para regenerar `business/WORLD_PRIORITIZATION.md` y `python3 -m pytest -q tests/python/test_prioritization.py`.
4. Los pesos viven en `weights.json`; cambiarlos es una decisión del fundador (DECISIONS.md).
