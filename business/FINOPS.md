# FinOps — presupuesto y economía unitaria

## 1. Presupuesto de validación ($5,000 MXN): previsto y real

| Rubro | Tope MXN | Gastado real | Nota |
|---|---:|---:|---|
| Prototipo/concepto técnico | 800 | 0 | Hecho con herramientas locales |
| Recursos visuales | 700 | 0 | Arte vectorial original generado por código; fuentes OFL gratuitas |
| Landing | 300 | 0 | Pendiente: dominio (A1) |
| Publicidad EUA | 1,500 | 0 | T1 de 600 + T2 de ≤ 900, con aprobación |
| Publicidad México | 500 | 0 | Opcional |
| Imprevistos | 1,200 | 0 | No es una autorización de gasto |
| **Total** | **5,000** | **0** | Al 17-dic-2026 |

No se han contratado servicios. El costo en tokens de esta sesión de Claude Code entra en la suscripción del fundador y no se mide aquí.

Registro de gastos: cuando haya un gasto real, añadir una fila a `business/finops/expenses.csv` (crearlo en ese momento). Columnas: fecha, concepto, moneda original, monto, tipo de cambio, MXN, comisión, aprobación.

## 2. Métricas (definiciones del brief §8)

Las calcula `business/analytics/analyze.py` a partir del CSV real: CTR, CPC, visita→lead, CPL, lead→pago y CAC pagado. Las divisiones entre cero devuelven «n/d», nunca 0. Con el modelo v2 también calcula AOV, ARPPU, órdenes por comprador y mundos seleccionados por lead. Recompra y valor de vida **no son medibles** en 14 días.

## 3. Escenarios de compra única (HIPÓTESIS editables)

- Entradas: `business/finops/scenario_inputs.csv` (mezcla de primera compra por tipo de producto, comisión, reembolsos, costo variable, recompra, CAC, compradores nuevos por mes, costos fijos). Precios desde `catalog.json`.
- Cálculo: `python3 business/finops/scenarios.py`. Pruebas: `tests/python/test_finops.py`.
- La fila `brief_ejemplo` reproduce el ejemplo del brief: US$4.99 × 0.85 = **US$4.24** por mundo; con CAC de US$10 una compra deja **−US$5.76** y hacen falta **3** compras de un mundo para recuperar el CAC.

| Escenario | Supuestos clave | AOV 1ª compra | ARPPU | Neto − CAC por comprador | Contribución − fijos (MXN/mes) |
|---|---|---:|---:|---:|---:|
| Conservador | comisión 30%, 90% compra 1 mundo, recompra 10%, CAC US$18, 20 compradores/mes | 5.79 | 6.29 | −13.93 | −5,514 |
| Base | comisión 15%, 30% paquete familiar, recompra 25%, CAC US$10, 60/mes | 7.79 | 9.04 | −2.67 | −3,387 |
| Optimista | catálogo de 6+ mundos, recompra 40%, CAC US$7, 150/mes | 10.19 | 14.38 | +4.82 | +12,519 |

**Lectura:** con anuncios pagados, el modelo solo cierra si la primera compra suele ser un paquete, hay recompra y el CAC baja de ~US$8. Eso exige varios mundos publicados, lo que lleva tiempo con 4 h/semana. Canales orgánicos (comunidad, escuelas, temporadas) son clave. Ninguna cifra es pronóstico.

## 3b. Rentabilidad por mundo

`python3 business/finops/world_profitability.py` (entradas en `world_profitability.csv`). Ejemplo hipotético de *La cocina de la abuela*: costo en efectivo $0 (equilibrio 0 unidades); con el tiempo del fundador valorado en US$15/h más arte, voz, revisión cultural y mantenimiento (US$875 el primer año), el equilibrio es de **213 unidades** a US$4.11 netos (comisión 15%, reembolsos 3%). `actual_units` vacío = sin ventas; nunca se rellena con datos inventados.

## 4. Costos operativos futuros (no comprometidos; PENDIENTE verificar tarifas)

- Apple Developer Program: US$99 al año.
- Google Play: US$25, pago único.
- Dominio: unos $250–300 MXN al año.
- Hosting estático: gratis.

Ninguno se paga en Fase 0 sin aprobación. La publicación en ambas tiendas **no** cabe en los $5,000 MXN de validación junto con la publicidad; hará falta un nuevo presupuesto después del GO.
