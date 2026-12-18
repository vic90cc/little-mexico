# SESSION_CHECKPOINT — Little México

> Léelo **primero** al iniciar cada sesión y actualízalo después de cada incremento relevante (D-021).

**Última actualización:** 2026-12-18 · QA de la reserva en Stripe sandbox completada (C: exitoso, rechazado, abandono y re-verificación de nombre y Link; F: After payment → gracias.html, reembolso Refunded, punta a punta). ZIP de producción **sin cobros** listo para restaurar la landing. NO-GO: los 9 bloqueantes están en `docs/STRIPE_SANDBOX_QA.md` §10 (compuerta G1–G8 con `progress` en `campaign.json`).

## Fase actual
**Fase 0 — Validación comercial.** El gate GO **no** se ha superado: no hay pagos ni datos reales. El juego Flutter sigue pausado (`apps/mobile/PAUSED.md`). No se desarrollan mundos nuevos.

## Último checkpoint funcional
- **Repositorio:** `vic90cc/little-mexico` (**público**), rama `main`. Copia local de trabajo: `/home/user/radar-competitivo-ai-saas-de-inteligencia-competitiva` (remoto `origin` = little-mexico; `radar-old` = respaldo privado anterior). El historial se reescribió el 2026-12-17 para quitar un commit con un correo personal, así que los hashes citados en documentos anteriores a esa fecha ya no coinciden.
- **Commit:** el último de `main` («Prelaunch Readiness…»), ya subido.
- **Verificación:** `PATH=/opt/flutter/bin:$PATH bash scripts/check.sh` con exit 0:
  - pytest 169;
  - E2E 56/56;
  - reservas en modo test 10/10;
  - `dart analyze` sin hallazgos y `dart test` 35.
  - Log: `docs/evidence/prelaunch-readiness/check_2026-12-17.log`.

## Tarea en ejecución
Ninguna interrumpida. Se espera al fundador: `docs/OPERATIONS_GUIDE.md`, empezando por el paso 1 (correo del proyecto).
- **Verificación:** `check.sh` con exit 0: pytest 180, E2E 57/57 y dart 35. Log: `docs/evidence/final-readiness/`.

**Netlify:** https://playlittlemexico.netlify.app (privado). Responsable visible «playlittlemexico» (`private/site.config.json`, fuera de git). El fundador debe desplegar el ZIP nuevo y confirmar el registro en el panel; con eso se marcan G2 y G3. Si persiste un 401 con la protección activa, probar el sitio público (LAUNCH_GUIDE §5b).
**Stripe (D-038):** el enlace de sandbox está en `deploy/reservation.qa.json`. El entorno de la sesión «little-mexico» permite los dominios de Stripe necesarios para el checkout. Hecho por el fundador: nombre del producto, Link desactivado, After payment, reembolso. Pendiente: conciliar la última transacción y un pago duplicado (G4), restaurar la landing con el ZIP sin cobros, cuenta live, A5.
**Build QA:** `python3 tools/deploy/build_netlify.py --config private/site.config.json --qa && node tools/review/verify_qa_build.js`
**Regenerar la build:** `python3 tools/deploy/build_netlify.py --config private/site.config.json && node tools/review/verify_netlify_build.js`

**Al llegar el resumen de Stripe test:** compararlo con `docs/STRIPE_TEST_MODE.md` §3 y marcar G4 en `launch_gate` (con fecha y evidencia).

## Sprint Final Commercial Readiness (2026-12-17)
- **D-033, edad 3–5:** landing, `campaign.json`, `experiments.json`, videos A2 y B2, kit de Muse, docs y prueba.
- **D-034, imprimibles y reservas:**
  - imprimibles fuera del incentivo: textos de la reserva, lotería movida después del formulario, validador de anuncios;
  - `stripe_ledger.py` con origen, categorías, conocidos, fechas límite, idioma y CLI con varios archivos.
- **D-035, fuente única:**
  - `campaign.json` con `schedule`, `stop_rules`, `winner_rule`, `metrics_schema`, `reservation_attribution` y `launch_gate`;
  - `CONFIG.md` generado y `--gate`;
  - PLAN y VALIDATION_PLAN sin cifras repetidas;
  - `tools/muse/build_la14_kit.py`.
- **D-036, reservas reales:**
  - `build_netlify.py --enable-reservation` y `deploy/reservation.config.example.json`;
  - `RES_ON` y textos honestos en `app.js`;
  - `docs/RESERVATIONS_LIVE.md`;
  - `STRIPE_TEST_MODE.md` §3 reescrito.
- **Guías:** `docs/OPERATIONS_GUIDE.md` y `FOUNDER_ACTIONS.md` simplificado.

## Sprint Prelaunch Readiness (2026-12-17)
- **D-028, reserva:**
  - `tools/reservations/stripe_ledger.py` y `evidence_test_mode.py`;
  - en `tools/test_server/server.py`, el webhook firmado y `/api/reservation/status`;
  - en `apps/landing/app.js`, el estado de la reserva consultado al servidor (nunca por URL);
  - `build_netlify.py` bloquea los cobros;
  - `docs/STRIPE_TEST_MODE.md` y `docs/RESERVATION_TERMS.md` (BORRADOR).
- **D-029, CRO móvil:** `apps/landing/{index.html,styles.css,app.js}`, `tools/landing/measure_mobile.js`, `docs/evidence/cro-movil/` y `tests/landing/cro.test.js`.
- **D-030, idiomas:**
  - `tools/video/ad.html` y `render.js` (13 videos);
  - `tools/art/stills.html` y `build_ad_stills.js`;
  - `creative_by_lang` y `language_strategy` en `campaign.json`.
- **D-031, gates:** `business/analytics/analyze.py` (`decide()`) y `VALIDATION_PLAN.md` §0 y §4.
- **D-032, arte:** `content/art/final/brand/brand.app_icon.png`.
- **Auditoría:** `tests/landing/audit.test.js` y `docs/review/AUDITORIA_PRELAUNCH.md`. Checklist: `docs/LAUNCH_CHECKLIST.md`.
- **Revisión:** `tools/review/capture_landing.js` → `docs/evidence/prelaunch/` y `dist/Little_Mexico_Prelaunch_Review_v2.zip`.
- **Decisión de edad:** el brief pedía 3–5, pero el fundador ratificó **3 a 6** (D-027).

## Presupuesto y autorizaciones
- **Gasto:** $0 MXN.
- **Pendientes:** A8, A2, A1, A6, A3, A5 y A7. Los cobros reales están deshabilitados.

## Paquete de auditoría (después de LA14)
- `tools/review/build_review_zip.py` → `dist/Little_Mexico_Prelaunch_Review_v2.zip` (v1 enviado a ChatGPT; su revisión originó este sprint). Las fuentes nuevas están en `docs/review/` (README, ESTADO_FORMULARIO_Y_RESERVA y BLOQUEOS_Y_APROBACIONES); las capturas y el log, en `docs/evidence/prelaunch/`.
- `docs/TEST_MODE.md` §3 decía que el modo live no existía. Ya se corrigió, según D-017.

## Archivos del incremento LA14 + Art Packs 3.0 y 4.0
- **Campaña:**
  - `business/campaigns/la-14d/`: `campaign.json` (fuente única), `PLAN.md` y los generados `ADS.md`, `ORGANIC_CALENDAR.md`, `ads_manager_setup.csv`, `urls.csv` y `organic_calendar.csv`;
  - `tools/campaign/build_campaign.py` y `tests/python/test_campaign.py` (20 pruebas).
- **Creativos:**
  - Reels LA14-A/B/C en `tools/video/ad.html` y `render.js` (7 videos);
  - estáticos 4:5 LA14-A/B/C en `tools/art/stills.html` y `build_ad_stills.js`;
  - todos los videos y estáticos anteriores se regeneraron con el logotipo.
- **Medición:** `utm_content` en `index.html`, `app.js`, `test_server/server.py` y `build_netlify.py`; E2E de las 6 URL en `tests/landing/live.test.js`.
- **Arte:**
  - `content/art/final/worlds/*` (11 íconos) y `brand.logo.horizontal`;
  - manifiesto, variantes web y logotipo en el encabezado de la landing (`styles.css`);
  - `tests/python/test_assets.py` ajustado porque ya no queda ningún requerido pendiente.
- **Muse:** `tools/muse/build_kit.py` (carpeta `09_EXPERIMENTO_LA14/`, Reels, estáticos y arte final) y `business/muse/MUSE_NEXT_PROMPT.md` reescrito.
- **Documentación:** `DECISIONS.md` (D-025, D-026), `CLAUDE.md`, `business/CAMPAIGN_PLAN.md`, `VALIDATION_PLAN.md` §3 y §6, `PROJECT_STATUS.md`, `BACKLOG.md` y `NEXT_ACTIONS.md`.

## Archivos del incremento ART-6
- **Código:**
  - `tools/art/assets.py`: `web_src`, `webp_size`, `landing_weight`, el comando `weight`, y `sync` ya sin copiar `final/`;
  - `tools/landing/build_catalog_js.py`: íconos de mundo de 128 px.
- **Generados:**
  - `apps/landing/assets/art/web/*` (13 variantes);
  - se eliminó `apps/landing/assets/art/final/` (eran copias de los originales);
  - `index.html` y `catalog.js`.
- **Pruebas:** `tests/python/test_assets.py` (+4) y `tests/landing/artpack.test.js`.
- **Documentación:** `docs/ARCHITECTURE.md`, `docs/ART_PACK_SPEC.md`, `docs/TEST_STRATEGY.md`, `DECISIONS.md` (D-024) y `CLAUDE.md`.

## Archivos del incremento anterior (Art Pack 2.0)
- **Migración (commit propio):**
  - `tools/art/build_vocab_svgs.py`: lista `LOTERIA`, nota «dalia» y placeholders `nopal.svg` y `piramide.svg`;
  - `content/art/vocab/index.json` (ahora con `asset_id`);
  - `asset_manifest.json`: slots renombrados;
  - `docs/ART_PACK_SPEC.md`, `docs/VISUAL_CONCEPT.md`, `DECISIONS.md` (D-023);
  - `tests/python/test_assets.py` (prueba de vocabulario D-023).
- **Integración:**
  - `content/art/final/vocab/*` (16 PNG) y su copia en la landing; manifiesto (`art_packs[1]`) y `asset_paths.js`; `index.html`;
  - `tools/lead_magnet/build_loteria.py`: `asset_id`, detalle «dalia · dahlia», leyenda «arte en revisión»;
  - regenerados: la lotería (HTML + PDF), `content/ads/*`, `og.png` y `content/video/*`;
  - `tests/landing/artpack.test.js`: vocabulario final; evidencia en `art-pack-v2`.
- **Sin cambios:** `catalog.json`, `catalog.js`, `packages/little_commerce`, la tienda parental y los precios.

## Pruebas pendientes (no ejecutables sin el fundador)
- Netlify real: publicación, detección del formulario y correo de notificación.
- Dominio: DNS y HTTPS.
- Teléfonos reales y lector de pantalla.
- Sandbox de las tiendas.

## Bloqueos
- **A1/A2:** faltan el responsable, el correo de contacto y la URL en `deploy/site.config.json`, la cuenta de Netlify y la publicación.
- **A3:** cuenta de Meta Ads, pago y aprobación de la primera tanda.
- **A8:** búsqueda de marca. **A6:** revisión cultural.
- **Muse:** falta su copy final y checklist corregidos según `08_RESPUESTA_A_MUSE.md`.

## Decisiones aprobadas (vigentes)
| Decisión | Contenido |
|---|---|
| D-003 | Piloto en LA |
| D-010 | Formulario y reserva en modo prueba |
| D-011 | Compras únicas por mundo y paquetes; sin suscripción en el MVP |
| D-016 | Netlify, pendiente de A1/A2 |
| D-017 | Modo live solo en `dist/` |
| D-020 | Etsy fuera de Little México |
| D-021 | Este checkpoint |
| D-022 | Arte definitivo externo (ChatGPT); recursos por asset_id. Art Pack 1.0 integrado (Milo oficial aprobado por el fundador) |
| D-024 | Variantes web ligeras del arte en la landing (ART-6) |
| D-025 | Experimento LA14 **listo para aprobar** (sustituye la propuesta D-019): 3 ángulos × $172 MXN, ≤ $600 con IVA |
| D-027 | Edad anunciada: 3 a 6 años (catálogo sin cambios) |
| D-026 | Art Packs 3.0 y 4.0: 35/35 requeridos finales y logotipo; `brand.app_icon` pendiente por peso |
| D-023 | Vocabulario de la lotería: nopal, pirámide, flor = dalia, casa colonial; cempasúchil reservado para Día de Muertos. Art Pack 2.0 integrado |

**Propuesta pendiente de tu aprobación:** D-019, la primera tanda:
- A2-roots-en + B2-words-en, $300 MXN cada uno;
- oferta US$4.99 (`offer=single`), con aviso «en desarrollo»;
- reglas de paro combinadas.

## Presupuesto utilizado
**$0 MXN** de $5,000 (medios: $0 de $2,000). Sin servicios contratados, sin publicación, sin contactos y sin cobros. Push autorizado solo al repositorio privado del proyecto.

## Autorizaciones pendientes (en orden)
1. A8, búsqueda de marca.
2. A2: responsable y correo del aviso.
3. A1: dominio (opcional, con gasto) y publicación en Netlify.
4. Aprobar el plan LA14 (D-025) y entregar el kit a Muse.
5. A3: Meta Ads, ≤ $600 MXN con IVA.
6. A6: revisión cultural y de derechos. Del Art Pack 2.0 faltan sol, luna, estrella, corazón, maceta, ajolote, aguacate y tortuga.
7. A5: reserva de US$5, más adelante.

## Siguiente acción exacta
- **Si el fundador aprueba LA14 y manda los 3 datos del aviso:**
  1. `python3 tools/deploy/build_netlify.py` y entregar el ZIP para Netlify Drop;
  2. con la URL publicada, sustituir `{DOMINIO}` en `campaign.json` → `landing.base_url`;
  3. `python3 tools/campaign/build_campaign.py`, `bash scripts/check.sh`, commit y push.
- **Si llega la respuesta de la auditoría de ChatGPT:** revisarla punto por punto contra el código, como se hizo con la de Muse (`business/muse/reports/`). Corregir lo verificable sin aprobación y listar lo que sí la requiere.
- **Si llega un `brand.app_icon` ≤ 1500 KB:** `python3 tools/art/assets.py import <zip>`, después `--apply`.
