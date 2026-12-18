# Backlog priorizado (modelo v2 — compras únicas)

**Actualizado:** 2026-12-17 (sprint Final Commercial Readiness) · **Fase:** 0 (validación comercial).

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

## Commercial Readiness Sprint V3.0 — estado verificado en Recovery V3.1

| # | Entregable | Estado | Dónde |
|---|---|---|---|
| 1 | Landing lista para publicar | ✅ código y pruebas; ⛔ faltan tus 3 datos y A1/A2 | `tools/deploy/build_netlify.py`, `deploy/site.config.json` |
| 2 | Comparación y recomendación de hosting | ✅ Netlify Drop + Netlify Forms (D-016) | `docs/HOSTING_AND_FORMS.md` |
| 3 | Formulario real de captación de adultos | ✅ implementado (Netlify Forms, 18+, consentimiento, sin datos de menores); ⛔ se activa al publicar (A2) | `apps/landing/app.js`, `tests/landing/live.test.js` |
| 4 | Medición de campañas con UTM | ✅ `msg`, `offer`, `lang` y `utm_campaign` llegan con cada registro; sin píxel (las visitas = clics de Meta) | `03_URLS.csv`, D-019 |
| 5 | Mecanismo de validación comercial | 🟡 registro con mundo favorito y preferencia de pago, listo; reserva de US$5 solo en modo prueba local; ⛔ cobro real (A5) | `tools/test_server/`, VALIDATION_PLAN §4 |
| 6 | Recursos gráficos publicitarios | 🟡 7 imágenes 1080×1080 + og.png; falta tu revisión | `content/ads/` |
| 7 | Videos conceptuales | 🟡 4 sin voz (A1-ES, B1-EN 20 s, **A2-roots-en** y **B2-words-en** para la primera tanda); falta tu revisión | `content/video/` |
| 8 | MUSE_CAMPAIGN_KIT.zip | ✅ con la revisión y la respuesta a Muse | `dist/` (se rearma con `tools/muse/build_kit.py`) |
| 9 | MUSE_NEXT_PROMPT.md | ✅ (Muse ya respondió) | `business/muse/` |
| 10 | Checklist de lanzamiento | ✅ | `docs/LAUNCH_GUIDE.md`, CAMPAIGN_PLAN §5, `FOUNDER_ACTIONS.md` |
| 11 | Pruebas y evidencias | ✅ 102 / 33 / 35 | `docs/evidence/test-runs/` |
| 12–13 | PROJECT_STATUS y BACKLOG | ✅ | este archivo |

## Arte externo (D-022)

| # | Tarea | Resp. | Estado |
|---|---|---|---|
| ART-1 | Manifiesto de recursos por asset_id, importador con validación y especificación para ChatGPT | C | ✅ `docs/ART_PACK_SPEC.md` |
| ART-2 | Producir el Little México Art Pack (35 slots requeridos; entregas parciales aceptadas) | F (ChatGPT) | ✅ v1.0–4.1: 35 de 35 + logotipo + `brand.app_icon` (4.1, D-032) |
| ART-3 | Integrar el paquete: validar, `--apply`, regenerar anuncios, videos y lotería, pruebas, capturas | C | ✅ v1.0–4.1 (`docs/evidence/art-pack-v1/`, `…-v2/`, `…-v3-v4/`, `…-v4_1/`); repetir con cada entrega |
| ART-4 | Revisión visual, cultural y de derechos del arte integrado (A6) | F | ⏳ aprobados: Milo, mariposa, pez, piñata, taco, casa, dalia, nopal y pirámide. Faltan: pantallas, 13 íconos de mundo, logotipo, sol, luna, estrella, corazón, maceta, ajolote, aguacate y tortuga |
| ART-5 | Íconos de mundo (Art Pack 3.0) | F (ChatGPT) | ✅ integrados (D-026) |
| ART-6 | Rendimiento: variantes web ligeras del arte generadas al sincronizar (D-024) | C | ✅ arte descargado 7.5 MB → 0.8 MB; presupuesto vigilado por pruebas (`docs/evidence/art-6-web-variants/`) |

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
| 9 | Aprobar **A3** y lanzar **LA14** (D-025): 3 conjuntos × $172 MXN, días 3–9, 6 anuncios | F | 60 | Checklist de `business/campaigns/la-14d/PLAN.md` §9 completo | ⛔ A3 · todo preparado (anuncios, Reels, calendario, CSV para Ads Manager) |
| 9b | Corregir la incongruencia de edades entre anuncios y landing | F → C | 5 | Decisión del fundador | ✅ 3 a 6 años (D-027) |
| 10 | Decidir **A5**: reserva reembolsable de US$5 (Stripe) | F | 30 | Payment Link probado en test; términos revisados | ⛔ A5 · parte C ✅ (D-028): confirmación por evento firmado, 10/10 flujos, cobros reales bloqueados en el build |
| 10b | Stripe **sandbox** con el Payment Link real (D-038) | C+F | 30 | Pagado, fallido, cancelado, duplicado y reembolsado | 🟡 C ✅ exitoso, rechazado y abandono · F ✅ After payment, reembolso *Refunded* y punta a punta (2026-12-18) · ⏳ conciliar la última transacción y el pago duplicado |
| 10c | Revisión legal y fiscal de la reserva y de los términos bilingües (`docs/RESERVATION_TERMS.md`, BORRADOR) | F | — | Términos aprobados por escrito | ⏳ (posible costo: pedir aprobación) |

## Sprint Final Commercial Readiness (2026-12-17): congelado salvo publicar, cobrar con A5 y medir

| # | Entregable | Estado |
|---|---|---|
| FR-1 | Edad 3 a 5 en todo (D-033) | ✅ |
| FR-2 | `campaign.json` como fuente única, `CONFIG.md`, compuerta G1–G8 (D-035) | ✅ |
| FR-3 | Kit ligero de Muse `MUSE_LA14_KIT.zip` | ✅ |
| FR-4 | Build de Netlify: vista previa ✅; final ⏳ (faltan tus 3 datos) | 🟡 |
| FR-5 | Prueba real de Stripe en modo test | 🟡 casi completa (D-038): falta conciliar y probar el duplicado |
| FR-6 | Despliegue mínimo de reservas reales (D-036): diseñado y bloqueado sin A5 | ✅ C · ⛔ A5 |
| FR-7 | Imprimibles fuera del incentivo (D-034) | ✅ |
| FR-8 | Clasificación de reservas: prueba, conocidos, duplicados, reembolsos (D-034) | ✅ |
| FR-9 | No iniciar LA14 sin la compuerta (`--gate`) | ✅ (cerrada) |
| FR-10 | Guía operativa simplificada | ✅ `docs/OPERATIONS_GUIDE.md` |

## Sprint Prelaunch Readiness (2026-12-17) — hecho por C

| # | Entregable | Estado |
|---|---|---|
| PR-1 | Art Pack 4.1: solo `brand.app_icon` | ✅ D-032 |
| PR-2 | Edad 3 a 6 en landing, documentación, anuncios, videos y campañas (el fundador ratificó D-027) | ✅ |
| PR-3 | CRO de la landing móvil | ✅ D-029 · `cro.test.js` |
| PR-4 | Versiones ES / EN / bilingüe de los 3 ángulos, sin más conjuntos ni presupuesto | ✅ D-030 |
| PR-5 | Netlify + formulario listos; solo faltan 3 datos del fundador | ✅ código · ⛔ A1/A2 |
| PR-6/7 | Stripe en modo test (simulación firmada) y cobros reales deshabilitados | ✅ D-028 · ⏳ 10b y 10c |
| PR-8 | Escalera de evidencia y gates (vertical slice, INCONCLUSO ≠ STOP) | ✅ D-031 |
| PR-10 | Auditoría: privacidad, a11y, derechos, formulario, bilingüe y transparencia | ✅ `docs/review/AUDITORIA_PRELAUNCH.md` · `audit.test.js` |
| PR-11 | Pruebas y evidencia reproducible | ✅ check.sh exit 0 |
| PR-12 | Checklist de lanzamiento, acciones del fundador y ZIP de revisión v2 | ✅ |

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
