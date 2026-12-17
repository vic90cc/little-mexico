---
name: design-experiment
description: Diseña o ajusta un experimento de validación comercial de Little México (hipótesis, variantes A/B, métricas, umbrales, tramos de gasto y gates) en business/VALIDATION_PLAN.md.
---
# design-experiment

**Entrada:** la hipótesis que se quiere probar y el presupuesto disponible.
**Salida:** una sección en `business/VALIDATION_PLAN.md` con hipótesis, métrica, umbral, tamaño esperado, regla de gasto y criterio GO/PIVOT/STOP.

## Pasos
1. Cambia **una sola** variable por experimento (mensaje, precio o canal).
2. Calcula el tamaño realista: presupuesto ÷ CPC hipotético = clics esperados. Si el tamaño es pequeño, declara que los resultados serán direccionales.
3. Define las exclusiones (familia y amistades) y cómo se atribuye cada resultado.
4. Usa los mensajes y ofertas de `business/experiments/experiments.json` (EXP-A…E; ids `msg`/`offer`) y los precios de `business/catalog/catalog.json`. El experimento E (suscripción opcional) solo mide interés: nunca cobra.
5. Lista las aprobaciones necesarias.

## Restricciones
No hay significancia estadística con muestras pequeñas, no se simulan ventas y los leads no cuentan como validación.
