# Backlog priorizado (modelo v2 — compras únicas)

**Actualizado:** 2026-12-17 (preparación de lanzamiento) · **Fase:** 0 (validación comercial).

**Prioridad:**

- **P0** desbloquea la primera señal de pago (GO);
- **P1** mejora la calidad de esa señal;
- **P2** prepara lo que sigue al GO;
- **P3** después del GO o más adelante.

**Responsable:**

- **F** = fundador;
- **C** = Claude Code, solo trabajo local.

**Estado:** ✅ hecho y verificado · 🟡 hecho, falta tu revisión · ⏳ pendiente · ⛔ bloqueado por una aprobación.

Presupuesto de tiempo del fundador: 4 h/semana. Gasto acumulado: $0 de $5,000 MXN.

## P0 — Llegar a la primera señal de pago

| # | Tarea | Resp. | Min F | Criterio de aceptación | Estado |
|---|---|---|---:|---|---|
| 1 | Revisar la landing v2, el catálogo de 13 mundos, los precios y la priorización | F | 45 | Aprobar o ajustar `catalog.json` y `world_scores.csv`; anotar en DECISIONS.md | 🟡 |
| 2 | Búsqueda de marca (USPTO, IMPI, dominios y tiendas) | F | 30 | Resultado en MARKET_RESEARCH §3; decidir si «Little México» sigue | ⏳ |
| 3 | Aprobar **A1**: dominio y hosting estático gratuito | F | 15 | Aprobación escrita | ⛔ A1 |
| 4 | Comparar 2–3 proveedores de hosting y formularios (política de datos, costo $0, sin trackers) | C | — | Tabla comparativa y recomendación | ✅ recomendación definitiva: Netlify Drop + Netlify Forms + Cloudflare Registrar (D-016) |
| 5 | Aprobar **A2**: proveedor de formulario y aviso de privacidad final | F | 20 | Aprobación escrita y revisión del aviso | ⛔ A2 · aviso ya integrado en el modo live; faltan tus datos de responsable |
| 6 | Conectar el formulario real y publicar la landing | C + F | 20 | Pruebas en verde; correo real de prueba recibido; publicación aprobada | 🟡 parte C ✅: modo live + build `tools/deploy/build_netlify.py` + 7 E2E en verde; parte F: `docs/LAUNCH_GUIDE.md` |
| 7 | Producir los videos de concepto A1 (raíces) y B1 (español) desde los SVG | C | — | MP4 de 15 y 20 s, rótulo «concepto», sin niños identificables | 🟡 hechos sin voz; falta tu revisión |
| 8 | Brief para Muse: mensajes C y D, ofertas A y B (`business/muse/input/`) | C | — | Brief validado; copy sin urgencia ni promesas | ✅ `dist/MUSE_CAMPAIGN_KIT.zip` + `business/muse/MUSE_NEXT_PROMPT.md` + 7 imágenes en `content/ads/`; tú se lo entregas a Muse |
| 9 | Aprobar **A3** y lanzar T1 en Meta (≤ $600 MXN, LA) | F | 60 | Checklist de CAMPAIGN_PLAN completo | ⛔ A3 |
| 10 | Decidir **A5**: reserva reembolsable de US$5 (Stripe) | F | 30 | Payment Link probado en test; términos revisados | ⛔ A5 |

## P1 — Mejorar la calidad de la señal

| # | Tarea | Resp. | Min F | Criterio de aceptación | Estado |
|---|---|---|---:|---|---|
| 11 | Analizar 30 reseñas de 1–3★ de la competencia, con foco en quejas por suscripción | C | — | Tabla por tema en MARKET_RESEARCH, con fuentes | 🟡 parcial: quejas anecdóticas con fuente; la muestra de 30 está bloqueada por la red (apps.apple.com) |
| 12 | Revisión cultural de la lotería y de los textos de los mundos | F | 30 | Aprobado o con cambios (A6) | ⏳ |
| 13 | Registrar métricas diarias en `experiment_metrics.csv` | F | 20 | Una fila por creativo y día, solo datos reales | ⏳ (tras 9) |
| 14 | Análisis intermedio por mensaje y oferta; decisión sobre T2 | C | — | `analyze.py` y recomendación en DECISIONS.md | ⏳ (tras 13) |
| 15 | Actualizar `observed_demand` con las selecciones reales de mundos | C | — | Agente `product-intelligence`; nuevo ranking con tu aprobación | ⏳ (tras 6) |
| 16 | Conversaciones breves con 3–5 adultos interesados | F | 40 | Notas anónimas de objeciones, fuera del repo | ⏳ |
| 17 | Cierre: GO / PIVOT / STOP con evidencia | F + C | 60 | DECISIONS.md con recibos verificables y tu aprobación | ⏳ |

## P2 — Preparar lo que sigue al GO (local, sin gasto)

| # | Tarea | Resp. | Criterio de aceptación | Estado |
|---|---|---|---|---|
| 18 | Prototipo HTML de la tienda parental «Nuevas aventuras» desde el catálogo | C | Respeta `validate-parent-store`; sin precios en el área infantil | ✅ `apps/parent-store-prototype/` (5 E2E en verde) |
| 19 | Verificar en documentación de Google Play si las ofertas por producto permiten un descuento según compras previas | C | Fuente oficial citada en MONETIZATION §3 | ⏳ |
| 20 | Verificar la tarifa vigente de RevenueCat y su compatibilidad con Kids Category y COPPA | C | MONETIZATION §5 actualizado con fuente | ⏳ |
| 21 | Revisión legal y fiscal: COPPA, LFPDPPP y régimen para cobrar desde México | F | Notas del especialista o contador | ⏳ |

## P3 — Después del GO

| # | Tarea | Fase |
|---|---|---|
| 22 | Retomar Flutter: renombrar el paquete, compilar e integrar `packages/little_commerce` en lugar del modelo v1 | 1 |
| 23 | Persistencia SQLite de transacciones y snapshot de derechos de acceso (docs/ARCHITECTURE.md) | 1 |
| 24 | Prueba familiar supervisada, sin datos en el repositorio | 1 |
| 25 | Mundo gratuito completo: 12 actividades y 5 motores | 2 |
| 26 | Primer mundo premium (candidato: *La cocina de la abuela*), tienda parental en Flutter y compra y restauración simuladas | 3 |
| 27 | Cuentas de desarrollador, productos no consumibles en sandbox y publicación (requiere un nuevo presupuesto) | 4 |

## Hecho en esta fase (referencia)

- Investigación de mercado.
- Ciudad LA (D-003).
- Concepto visual.
- Landing ES/EN.
- Formulario y reserva en modo prueba.
- Lotería (borrador).
- Plan de campaña.
- Análisis de métricas.
- **v2:**
  - catálogo de compra única;
  - lógica de compras simulada (35 pruebas);
  - landing con mundos, precios y experimentos A–E;
  - FinOps por compra;
  - rentabilidad por mundo;
  - priorización;
  - plantillas de Muse;
  - agentes y skills.
