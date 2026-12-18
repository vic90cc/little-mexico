# CLAUDE.md — Little México

**Brief maestro:** [Little_Mexico_Prompt_Maestro_Claude_Code.md](Little_Mexico_Prompt_Maestro_Claude_Code.md). Es la fuente de verdad; este archivo lo resume sin copiarlo.

## Qué es
Little México (nombre de trabajo; marca pendiente) es un parque cultural mexicano digital para niños de 3 a 5 años (D-033). El comprador es una persona adulta: primero familias mexicoamericanas en EUA (piloto en LA) y México como control.

**Modelo comercial (v2, D-011):** un mundo gratis + mundos y paquetes de **pago único**; sin suscripción obligatoria, anuncios ni monedas virtuales. Regla: `.claude/rules/monetization.md`.

**Contexto estratégico vigente (Recovery V3.1, 2026-12-17):**
- **Público:** niños de 2 a 6 años; las actividades se diseñan para 3 a 5 y la landing, los anuncios y Muse dicen «3 a 5 años» (D-033, reemplaza a D-027). El personaje principal es Milo, un ajolote rosa.
- **Mercados:** EUA es el principal, con piloto aprobado en Los Ángeles; México es el secundario.
- **Mundos:** *Mi pueblito mágico* es el mundo gratuito. *La cocina de la abuela* es el primer candidato premium, sujeto a validación.
- **Precios EUA (hipótesis, en `catalog.json`):** 1 mundo US$4.99 · 2 por US$8.99 · 3 por US$12.99 · 6 por US$22.99 · 12 por US$39.99.
- **Compras:** todas dentro del área parental, sin anuncios ni presión a menores, offline-first. Sin suscripción en el MVP.
- **Presupuesto:** $5,000 MXN para toda la validación, de los cuales $2,000 MXN como máximo van a publicidad. La primera tanda cuesta ≤ $600 MXN con IVA: **experimento LA14** (D-025), con 3 ángulos bilingües (A Raíces, B Español, C Pago único) a $172 MXN cada uno, 14 días y oferta US$4.99 con aviso «en desarrollo». Plan en `business/campaigns/la-14d/PLAN.md`.
- **Roles:** Claude Code desarrolla. Muse (Meta) se encarga de investigación comercial, contenido, campañas y análisis, mediante archivos (`business/muse/`).
- **Fuera de alcance:** **Etsy** y los imprimibles son otro proyecto independiente (D-020). No incorporar sus métricas, presupuesto ni tareas.

**Principio rector:** encontrar adultos que paguen por una experiencia infantil mexicana original y segura, operable con 4 horas por semana y $5,000 MXN. No se trata de hacer un juego enorme.

## Fase actual: **0 — Validación comercial** (ver PROJECT_STATUS.md)
- **Permitido:** trabajo local y reversible (docs, landing, arte, análisis, pruebas).
- **Prohibido hasta el GO:** construir el juego Flutter (`apps/mobile/` está en pausa), un backend, compras reales o cuentas de tienda. La lógica de compras se desarrolla solo como paquete Dart simulado.
- **Gate GO (D-031):** ≥5 hogares independientes confirmados **por el procesador** y la aprobación del fundador permiten **solo un vertical slice**. Las reservas no son ingreso. Menos de 100 clics por prueba = INCONCLUSO, no STOP (business/VALIDATION_PLAN.md §0 y §4).
- **Diseño y funcionalidades congelados** (Final Commercial Readiness): solo lo necesario para publicar, cobrar reservas con A5 y medir. No mundos, personajes, juegos ni Flutter.
- **Cobros reales deshabilitados (D-028):** solo modo test (Payment Link de sandbox en la versión privada de QA, D-038; `docs/STRIPE_SANDBOX_QA.md`); para activarlos hacen falta A5, revisión legal y fiscal, términos bilingües y pruebas satisfactorias.

## Siempre requiere aprobación del fundador
Gastar, publicar, contactar a personas, captar datos, cobrar, hacer push, desplegar, instalar herramientas globales o aceptar licencias. Ver `.claude/rules/approvals-and-budget.md` y la lista A1–A8 en VALIDATION_PLAN.md §6.

## Seguridad infantil (bloqueante)
Ver `.claude/rules/child-safety.md`. Resumen:
- ningún dato de menores en ninguna parte;
- sin trackers;
- la prueba con la niña de 3 años no deja datos en el repositorio.

## Estructura
```
apps/landing/        landing estática ES/EN (index.html, styles.css, app.js, catalog.js generado)
apps/parent-store-prototype/  prototipo HTML de la tienda parental (compras simuladas)
apps/mobile/         prototipo Flutter PAUSADO (sin compilar; ver PAUSED.md)
business/            investigación, segmentos, plan, validación, campaña, FinOps, WORLD_PRIORITIZATION.md
  catalog/catalog.json   FUENTE ÚNICA de mundos, productos, paquetes, precios y reserva (hipótesis)
  experiments/       mensajes y ofertas EXP-A…E
  prioritization/    pesos + puntajes → WORLD_PRIORITIZATION.md
  muse/              intercambio por archivos con Muse + validate.py
  analytics/         experiment_metrics.csv (SOLO REAL) + analyze.py
  finops/            escenarios de compra única + rentabilidad por mundo
  lead_magnet/       lotería de Milo (HTML → PDF; borrador)
content/art/         asset_manifest.json (slots por asset_id, D-022); final/ = Art Pack integrado (v1.0–4.0: los 35 requeridos + logotipo; falta el app_icon, opcional); vocab/index.json = vocabulario de la lotería (D-023); el resto es PLACEHOLDER
content/video/       videos de concepto para anuncios (generados; sin voz)
content/ads/         imágenes fijas 1080×1080 para anuncios (generadas)
deploy/              site.config.json (datos del responsable para publicar; vacío en el repo)
dist/                builds de publicación y kit de Muse (ignorado por git)
docs/                MONETIZATION, ARCHITECTURE, PARENT_STORE, TEST_STRATEGY, TEST_MODE, VISUAL_CONCEPT, evidence/
packages/little_commerce/  Dart puro: catálogo, entitlements, asesor de paquetes, PurchaseProvider simulado
tests/               python/ (pytest), landing/ (node:test + Playwright), fixtures/ (SINTÉTICOS)
tools/               generadores de arte, catalog.js y PDF; test_server/ (modo prueba local)
private/             datos de prueba locales (ignorado por git; nunca se sube)
.claude/             agents (5 roles), skills (16), rules (seguridad infantil, aprobaciones, monetización)
```

## Comandos
```bash
bash scripts/check.sh                          # todo: catalog.js, pytest, E2E, análisis, FinOps y dart test
python3 -m pytest -q tests/python              # catálogo, análisis, FinOps, priorización, Muse, servidor
node --test tests/landing/*.test.js            # E2E de la landing (Chromium local de Playwright)
python3 tools/landing/build_catalog_js.py      # tras editar catalog.json o experiments.json
(cd packages/little_commerce && dart test)     # lógica de compras (PATH=/opt/flutter/bin:$PATH en este contenedor)
python3 tools/art/assets.py check|report|sync|weight  # registro por asset_id (D-022); sync genera las variantes web ligeras con ffmpeg (D-024)
python3 tools/art/assets.py import <pack.zip> [--apply]  # validar / integrar el Little México Art Pack (docs/ART_PACK_SPEC.md)
python3 tools/lead_magnet/build_loteria.py && node tools/lead_magnet/print_pdf.js && bash tools/art/sync_landing_assets.sh
python3 business/analytics/analyze.py [--synthetic]
python3 business/finops/scenarios.py && python3 business/finops/world_profitability.py
python3 business/prioritization/prioritize.py [--write]
python3 business/muse/validate.py <archivos>
python3 tools/campaign/build_campaign.py [--check|--gate]  # LA14: campaign.json = fuente única (D-035) → CONFIG.md, ADS.md, calendario, CSVs; --gate = compuerta G1–G8
node tools/video/render.js                     # los 13 videos (A1, B1, A2, B2 + Reels LA14-A/B/C en bilingüe, ES y EN; D-030) → content/video/ (Playwright + ffmpeg)
node tools/art/build_ad_stills.js              # imágenes fijas de anuncios → content/ads/ y og.png
python3 tools/deploy/build_netlify.py --config private/site.config.json [--enable-reservation]  # build REAL (datos del responsable fuera de git; reserva solo con A5, D-036)
python3 tools/deploy/build_netlify.py --config private/site.config.json --qa  # versión PRIVADA de QA: Stripe sandbox, formulario beta-padres-qa, noindex (D-038)
node tools/review/verify_qa_build.js            # QA: CTA, términos, redirección a Stripe test, gracias.html, privacidad: 105 comprobaciones (D-038)
node tools/review/verify_netlify_build.js       # verifica dist/netlify como sitio privado de Netlify: 54 comprobaciones (D-037)
python3 tools/analytics/leads_summary.py private/netlify/beta-padres.csv --known private/known.txt  # registros agregados, sin correos
python3 tools/review/build_review_zip.py        # dist/Little_Mexico_Prelaunch_Review_v2.zip (auditoría externa; escanea secretos y correos)
node tools/review/capture_landing.js           # 8 capturas ES/EN · escritorio/móvil → docs/evidence/prelaunch/
node tools/landing/measure_mobile.js           # mediciones del layout móvil (CRO, D-029)
python3 tools/reservations/evidence_test_mode.py  # 10 flujos de la reserva en modo test → docs/evidence/stripe-test/ (D-028)
python3 tools/reservations/stripe_ledger.py private/stripe/*.json [--spend-usd N] [--known private/known.txt] [--allow-live]  # conciliación (D-034/D-036)
python3 tools/muse/build_la14_kit.py           # dist/MUSE_LA14_KIT.zip: kit ligero y definitivo para Muse (D-035)
python3 tools/muse/build_kit.py                # dist/MUSE_CAMPAIGN_KIT.zip (kit grande, historial)
python3 -m http.server -d apps/landing 8080    # vista previa en modo demo: http://localhost:8080/?lang=en&msg=spanish&offer=bundle3
python3 tools/test_server/server.py            # MODO PRUEBA local (formulario y reserva simulada): http://127.0.0.1:8787/ (docs/TEST_MODE.md)
```

## Convenciones
- Documentación en español mexicano; producto en ES-MX y EN-US.
- Etiqueta todo dato como HECHO / ESTIMACIÓN / HIPÓTESIS / PENDIENTE, y todo arte como concepto, prototipo o final.
- Los precios y productos solo se cambian en `business/catalog/catalog.json` (modelo v2 aprobado el 2026-12-17; precios = hipótesis). `product_id` ≠ `world_id`.
- `apps/landing/config.js` permanece en `demo` dentro del repositorio; el modo `test` solo lo inyecta el servidor local; el modo `live` solo lo genera `tools/deploy/build_netlify.py` en `dist/` (ignorado por git) con los datos del fundador (D-017). Publicar es acción del fundador.
- **Arte (D-022):** el arte definitivo viene de fuera (ChatGPT, Little México Art Pack). No se rediseña arte aquí. El código referencia arte **solo por `asset_id`** del manifiesto, nunca por ruta. Para un slot nuevo, agrega una entrada al manifiesto con su `spec` y documéntala en docs/ART_PACK_SPEC.md.
- Datos sintéticos solo en `tests/fixtures/`, con ids `SYN-`.
- Commits pequeños y descriptivos, sin datos personales ni secretos (`.env` está en .gitignore). Repositorio remoto: **`vic90cc/little-mexico` (PÚBLICO)**, rama `main`; el fundador autorizó subir ahí el trabajo. Al ser público, revisa antes de cada push que no haya correos, nombres personales ni secretos (`git log -p | grep -i gmail`). El repositorio anterior (`radar-competitivo-…`, privado) es solo respaldo histórico.

## Definition of Done (Fase 0)
Un entregable está terminado cuando:
- funciona de forma local;
- tiene pruebas ejecutadas en verde (con su comando y fecha en PROJECT_STATUS.md);
- está etiquetado con honestidad;
- no tiene recursos externos ni datos de menores;
- está documentado.

Lo que requiere aprobación queda «listo para aprobar», no «hecho».

## Al continuar una sesión
**Primero lee `SESSION_CHECKPOINT.md`** y la guía del fundador `docs/OPERATIONS_GUIDE.md` (D-021) y actualízalo después de cada incremento relevante: fase, último checkpoint, tarea en curso, archivos, bloqueos, autorizaciones y siguiente acción exacta. Después lee PROJECT_STATUS.md, NEXT_ACTIONS.md, BACKLOG.md y DECISIONS.md, y verifica con `bash scripts/check.sh`. Continúa solo con la fase autorizada. Termina con el formato del brief §22 y exactamente 3 siguientes acciones.
