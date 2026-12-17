# Plan de negocio (Fase 0 — breve)

**Estado:** precomercial. No hay producto descargable, ventas ni usuarios. Todo lo que sigue es una hipótesis hasta que el gate de VALIDATION_PLAN.md la confirme.

## Tesis

Hay familias de origen mexicano en EUA, sobre todo de 2.ª y 3.ª generación, que quieren transmitir tradiciones y español a peques de 3 a 5 años (D-027). Pagarían por una experiencia original, sin anuncios y útil para jugar en familia, distinta de las apps preescolares genéricas. Fuentes y límites: MARKET_RESEARCH.md.

## Producto (visión; no construido)

Little México es un parque cultural digital: un mapa ilustrado con mundos breves y Milo, un ajolote, como guía. El primer mundo, *Mi pueblito mágico*, será gratuito. La app funcionará sin conexión, sin cuentas infantiles y con un área adulta protegida. Un prototipo técnico en Flutter, pausado y sin compilar, está en `apps/mobile/` (ver PAUSED.md).

## Modelo de ingresos v2 (HIPÓTESIS — fuente única: `business/catalog/catalog.json`; D-011)

**«Explora México, aprende jugando y compra tus aventuras favoritas una sola vez.»** / *"Little adventures. Mexican roots. Buy your favorite adventures once."*

| Producto | Mundos | USD | MXN |
|---|---:|---:|---:|
| Free Explorer (*Mi pueblito mágico*) | 1 | 0 | 0 |
| Mundo individual | 1 | 4.99 | 89 |
| Explorer Bundle | 2 | 8.99 | 159 |
| Family Bundle | 3 | 12.99 | 229 |
| Mexican Adventures Collection | 6 | 22.99 | 399 |
| Grand Mexico Collection | 12 | 39.99 | 699 |

Compras únicas no consumibles, sin suscripción obligatoria, anuncios ni monedas virtuales. Un paquete solo se vende cuando todos sus mundos existen; ningún producto promete mundos futuros. Catálogo propuesto de 13 mundos y orden sugerido en `WORLD_PRIORITIZATION.md` (hipótesis; candidato premium: *La cocina de la abuela*). Detalle: docs/MONETIZATION.md.

Ingresos futuros: mundos, paquetes, colecciones estacionales (Día de Muertos, Posadas) y licencias escolares. Suscripción opcional solo en Fase 6 con evidencia.

## Economía unitaria

Ver FINOPS.md §3. Con comisión del 15% un mundo deja US$4.24; con un CAC de US$10 se necesitan **3 compras de un mundo** para recuperarlo. El negocio depende de que la primera compra sea un paquete o de que haya recompra; por eso la validación mide selección de mundos, preferencia de pago (individual / paquete / suscripción) y AOV.

## Plan de 14 días y gate

Ver VALIDATION_PLAN.md: GO con ≥5 hogares independientes que paguen o reserven por una vía legítima aprobada. Sin pagos no hay GO.

## Riesgos principales

1. **Demanda:** el interés cultural no se traduce en pago.
2. **CAC:** el CPC en LA podría ser alto.
3. **Producción:** con 4 h por semana, cada mundo de 12–20 actividades es caro; los paquetes grandes tardarán mucho en poder venderse.
7. **Recompra:** si las familias compran un solo mundo, el CAC no se recupera.
4. **Normativo:** COPPA, Kids Category y Families exigen revisión legal antes de lanzar.
5. **Marca:** la disponibilidad del nombre «Little México» está pendiente.
6. **Cultural:** el contenido necesita revisión por personas con conocimiento cultural antes de publicarse.
