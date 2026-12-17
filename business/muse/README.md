# Intercambio con Muse (agente externo de marketing)

Muse trabaja **fuera** de este repositorio. No hay API ni integración automática: el intercambio es por archivos que el fundador copia a mano. Ningún archivo de Muse cambia el roadmap ni los precios por sí mismo.

| Carpeta | Dirección | Contenido |
|---|---|---|
| `input/` | repo → Muse | Briefs para Muse: catálogo, mensajes y ofertas vigentes (copiados de `catalog.json` y `experiments.json`). |
| `reports/` | Muse → repo | Reportes de campaña (plantilla `templates/report.md`). |
| `experiments/` | ambos | Diseño y validación de precio (`templates/price_validation.csv`). |
| `campaign_results/` | Muse → repo | Resultados por anuncio (`templates/campaign_results.csv`). |
| `product_recommendations/` | Muse → repo | Recomendaciones de producto (`templates/product_recommendation.json`), solicitudes, objeciones y ranking de mundos. |

## Reglas
- Cada fila lleva `evidence_type`: `opinion`, `intent`, `signup`, `paid_reservation` o `sale`. **Solo `paid_reservation` y `sale` cuentan para el gate GO.**
- Prohibido cualquier dato de menores (columnas `child_*`, nombres, edades exactas, fotos) y datos personales de adultos (correos, teléfonos). Solo agregados.
- Los datos sintéticos llevan el prefijo `SYN-` y viven en `tests/fixtures/`, nunca aquí.

## Validar antes de usar
```bash
python3 business/muse/validate.py business/muse/campaign_results/*.csv business/muse/product_recommendations/*.json
```
El agente `product-intelligence` (`.claude/agents/`) lee los archivos validados y propone cambios. El fundador aprueba.
