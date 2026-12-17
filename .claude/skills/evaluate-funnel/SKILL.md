---
name: evaluate-funnel
description: Analiza las métricas REALES del embudo de Little México (business/analytics/experiment_metrics.csv), calcula CTR/CPC/CPL/CAC por variante y propone GO/PIVOT/STOP según los gates.
---
# evaluate-funnel

## Pasos
1. `python3 business/analytics/analyze.py`: si dice «Sin filas», repórtalo y para.
2. `python3 -m pytest -q tests/python`: el análisis debe pasar sus pruebas antes de confiar en él.
3. Compara con `business/VALIDATION_PLAN.md` §1 (umbrales) y §4 (gates).
4. Revisa las exclusiones en `attribution_notes` (familia y amistades no cuentan).
5. Escribe una propuesta en DECISIONS.md con números, denominadores y limitaciones. La decisión es del fundador.

## Restricciones
- Nunca uses `--synthetic` para decidir.
- No mezcles cohortes (visitas, leads, instalaciones).
- Cero pagos con poco tráfico es un resultado inconcluso.
