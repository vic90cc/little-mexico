# Estado del proyecto

**Actualizado:** 2026-12-18 (QA de la reserva en Stripe sandbox completada con el fundador; ZIP de producción sin cobros listo; bloqueantes de LA14 en `docs/STRIPE_SANDBOX_QA.md` §10) · **Gate:** pendiente. Sin pagos ni datos reales, **no hay validación**.

**Aprobado por el fundador:** ciudad piloto LA (D-003), formulario y reserva en modo prueba (D-010) y el **cambio a compras únicas por mundo y paquetes** (D-011, que reemplaza los precios de suscripción de D-009). Los precios v2 son hipótesis.

## Qué existe (implementado ≠ diseñado)

| Área | Estado | Evidencia |
|---|---|---|
| **Reserva US$5 con Stripe Payment Link (D-038)** | 🟡 integrada y probada en **sandbox**: pago exitoso, rechazado y abandono ejecutados en el checkout real de Stripe; QA automatizada 105/105. Fundador (2026-12-18): nombre del producto corregido, Link desactivado (re-verificados por C), «After payment» → gracias.html, reembolso *Refunded* y reserva de punta a punta ✅. Falta conciliar la última transacción y probar un pago duplicado (G4). Checkout **apagado** en la landing pública (A5) | `docs/STRIPE_SANDBOX_QA.md`, `docs/evidence/stripe-sandbox/`, `dist/little-mexico-landing-QA-stripe-test.zip` |
| **Landing en Netlify** (https://playlittlemexico.netlify.app, privada; responsable «playlittlemexico») | 🟡 desplegada por el fundador; error del formulario: causa raíz corregida (D-037). Falta desplegar el ZIP nuevo y confirmar el registro en el panel | `dist/little-mexico-landing-netlify.zip`, `docs/evidence/netlify-fix/` |
| Medición del embudo sin rastreadores + resumen de registros | ✅ diseño y herramienta (2 pruebas) | `docs/FUNNEL_MEASUREMENT.md`, `tools/analytics/leads_summary.py` |
| Pendientes legales y comerciales del lanzamiento público | ✅ identificados | `docs/LAUNCH_BLOCKERS.md` |
| **Sprint Final Commercial Readiness (D-033–D-036)** | ✅ hecho y probado; ⛔ todo lo que sigue es del fundador (`docs/OPERATIONS_GUIDE.md`) | ver filas siguientes |
| Edad 3 a 5 en landing, anuncios, videos, campañas, Muse y docs (D-033) | ✅ prueba que busca restos de «3–6» | `tests/python/test_campaign.py` |
| `campaign.json` fuente única + `CONFIG.md` + compuerta G1–G8 (`--gate`) (D-035) | ✅ PLAN y VALIDATION_PLAN sin cifras duplicadas (validado); compuerta **cerrada** | `business/campaigns/la-14d/` |
| Kit ligero y definitivo para Muse | ✅ 38 archivos, 23.9 MB | `dist/MUSE_LA14_KIT.zip`, `tools/muse/build_la14_kit.py`, `business/muse/MUSE_LA14_PROMPT.md` |
| Imprimibles fuera del incentivo; reservas clasificadas (prueba / conocido / duplicado / reembolso / fecha límite / idioma) (D-034) | ✅ | `tools/reservations/stripe_ledger.py`, landing |
| Despliegue mínimo de reservas reales (D-036) | 📐 diseñado + ✅ build bloqueada sin A5 (probada); ⛔ A5, legal y fiscal | `docs/RESERVATIONS_LIVE.md`, `build_netlify.py --enable-reservation` |
| Paquete de despliegue Netlify | 🟡 vista previa lista; la final requiere tus 3 datos | `dist/little-mexico-landing-netlify-PREVIEW.zip` |
| Guía operativa paso a paso (≤ 4 h/semana) | ✅ | `docs/OPERATIONS_GUIDE.md`, `FOUNDER_ACTIONS.md` |
| **Sprint Prelaunch Readiness (D-028–D-032)** | ✅ hecho y probado localmente; ⛔ publicación, gasto y cobros | ver filas siguientes |
| Art Pack 4.1: `brand.app_icon` (único slot cambiado) | ✅ validado (0 errores) e integrado | `docs/evidence/art-pack-v4_1/` |
| **CRO de la landing móvil (D-029):** encabezado compacto, beneficios en 2×2, carruseles, CTA fijo con aviso «en desarrollo» | ✅ alto total 11 740 → 7 185 px; el formulario sube de 8 994 a 4 499 px; el aviso queda en la primera pantalla | `docs/evidence/cro-movil/`, `tests/landing/cro.test.js` |
| **Versiones ES / EN / bilingüe de los 3 ángulos (D-030)** | ✅ 9 estáticos 4:5 y 9 Reels (13 videos en total); sin nuevos conjuntos ni más presupuesto | `campaign.json` → `creative_by_lang`, `ADS.md` |
| **Reserva US$5, confirmación del procesador (D-028)** | ✅ simulación local estilo Stripe (firma, idempotencia, pagado / fallido / cancelado / duplicado / reembolso): 10/10 flujos; ⛔ **cobros reales deshabilitados** (A5, legal y fiscal, términos); Stripe real en modo test pendiente del fundador | `tools/reservations/`, `docs/STRIPE_TEST_MODE.md`, `docs/RESERVATION_TERMS.md` (BORRADOR), `docs/evidence/stripe-test/` |
| **Escalera de evidencia y gates (D-031)** | ✅ `decide()`: GO a vertical slice / INCONCLUSO / PIVOT / STOP; reservas ≠ ingreso | `business/analytics/analyze.py`, VALIDATION_PLAN §0 y §4 |
| **Auditoría de prelanzamiento** (privacidad infantil, a11y, derechos del arte, seguridad del formulario, paridad ES/EN, transparencia) | ✅ automatizada (`audit.test.js`) + informe; se corrigió el contraste de la etiqueta «gratis» (3.25:1 → AA) | `docs/review/AUDITORIA_PRELAUNCH.md` |
| **Checklist de lanzamiento** | ✅ | `docs/LAUNCH_CHECKLIST.md`, `FOUNDER_ACTIONS.md` |
| **ZIP de revisión v2** | ✅ | `dist/Little_Mexico_Prelaunch_Review_v2.zip` (`tools/review/build_review_zip.py`) |
| Catálogo comercial v2 (13 mundos, 12 individuales, 5 paquetes) | ✅ implementado (datos) | `business/catalog/catalog.json`; nada está a la venta |
| Lógica de compras (entitlements, paquetes, asesor de solapamiento, restauración, reembolso, revocación, offline) | ✅ implementado y probado **con proveedor simulado** | `packages/little_commerce` |
| Compras reales (StoreKit / Play Billing / RevenueCat) | 📐 solo diseñado | docs/MONETIZATION.md §5; requiere A5 |
| Tienda parental «Nuevas aventuras» | ✅ prototipo HTML navegable (compras simuladas); 📐 sin UI Flutter | `apps/parent-store-prototype/`, docs/PARENT_STORE.md |
| Persistencia SQLite de compras | 📐 diseñada | docs/ARCHITECTURE.md |
| Landing v2 (mundos, precios de pago único, experimentos A–E, formulario con mundos y preferencia de pago) | ✅ local; ⛔ publicación (A1) | `apps/landing/` |
| **Modo live para Netlify** (envío a Netlify Forms, trampa anti-spam, aviso de privacidad con responsable, cabeceras de seguridad, Open Graph, bloqueo si faltan datos) | ✅ implementado y probado con servidor local que imita Netlify; ⛔ publicación (A1/A2) y tus 3 datos | `tools/deploy/build_netlify.py`, `deploy/site.config.json`, `docs/LAUNCH_GUIDE.md` |
| Kit de campaña para Muse (brief, hechos de producto, URLs con UTM, reglas de copy, assets, plantillas, prompt) | ✅ | `dist/MUSE_CAMPAIGN_KIT.zip`, `tools/muse/build_kit.py`, `business/muse/MUSE_NEXT_PROMPT.md` |
| Imágenes fijas 1080×1080 (6 de mensaje ES/EN + 1 de colores) y og.png | 🟡 regeneradas con el Art Pack 2.0 (Milo, pantallas, 2 íconos y 16 ilustraciones de vocabulario finales); falta tu revisión | `content/ads/`, `tools/art/build_ad_stills.js` |
| Lista de acciones del fundador | ✅ | `FOUNDER_ACTIONS.md` |
| **Arquitectura de recursos para el Art Pack externo** (45 slots por asset_id, importador con validación, especificación para ChatGPT) | ✅ implementado y probado |
| **Art Pack 1.0 integrado (parcial):** Milo oficial (aprobado por el fundador), favicon, 4 pantallas de concepto, íconos de *Mi pueblito mágico* y *La cocina de la abuela* | ✅ validado (0 errores), integrado, con landing, anuncios, 4 videos y lotería regenerados; ⏳ faltan 27 slots requeridos (placeholders) y la revisión cultural (A6) | `content/art/final/`, `docs/evidence/art-pack-v1/` | `content/art/asset_manifest.json`, `tools/art/assets.py`, `docs/ART_PACK_SPEC.md` (D-022) |
| **Art Pack 2.0 integrado:** las 16 ilustraciones de la lotería; vocabulario D-023 (nopal, pirámide, flor = dalia, casa colonial; cempasúchil reservado para Día de Muertos) | ✅ validado (0 errores) e integrado; lotería, landing, anuncios y 4 videos regenerados. Faltan 11 íconos de mundo y la revisión cultural de 8 ilustraciones | `docs/evidence/art-pack-v2/` |
| **Experimento LA14 (D-025):** 3 ángulos (Raíces, Español, Pago único), 6 anuncios bilingües, 3 Reels de 15 s, 14 días orgánicos, segmentación solo de adultos, $516 MXN + IVA ≈ $599, reglas de paro y de ganador, embudo hasta la reserva (A5) | ✅ preparado y validado por `tools/campaign/build_campaign.py` + 20 pruebas; las 6 URL probadas E2E en ES/EN con `utm_content`; ⛔ publicación y gasto (A1–A3) | `business/campaigns/la-14d/`, `docs/evidence/la14/` |
| **Paquete de auditoría externa** `Little_Mexico_Prelaunch_Review.zip` v1 (estado, catálogo, landing ejecutable, capturas, Art Packs, anuncios y videos, lotería, plan, formulario y reserva, bloqueos y pruebas) | ✅ 190 archivos, 67 MB; sin secretos ni correos reales (escaneo automático); la landing extraída abre offline con 0 imágenes rotas | `tools/review/build_review_zip.py`, `docs/review/`, `docs/evidence/prelaunch/` |
| **Art Packs 3.0 y 4.0 (D-026):** 11 íconos de mundo y logotipo horizontal | ✅ los 35 slots requeridos son finales; el logotipo aparece en la landing, los anuncios y los videos; ⏳ `brand.app_icon` rechazado (1575 KB > 1500 KB) | `docs/evidence/art-pack-v3-v4/` |
| **Arte web ligero (ART-6, D-024):** la landing sirve variantes WebP generadas al sincronizar | ✅ arte descargado 7534 → 825 KB; carga inicial 1952 → 114 KB; sin pérdida visible; presupuesto vigilado por pruebas | `docs/evidence/art-6-web-variants/` |
| Respuesta de Muse revisada; T1 final propuesto (D-019). Etsy fuera de alcance (D-020) | ✅ revisión; ⛔ A3 | `business/muse/reports/`, videos `A2-roots-en.mp4` y `B2-words-en.mp4` |
| Formulario y reserva en modo prueba local | ✅ local; ⛔ «live» (A1, A2, A5) | `tools/test_server/`, docs/TEST_MODE.md |
| FinOps de compra única y rentabilidad por mundo | ✅ (hipótesis) | `business/finops/`, FINOPS.md §3 |
| Priorización de mundos | ✅ (hipótesis; sin demanda observada) | `business/WORLD_PRIORITIZATION.md` |
| Intercambio con Muse | ✅ plantillas + validador + brief de campaña v2; sin integración | `business/muse/` |
| Videos de concepto A1, B1, A2-roots-en y B2-words-en | 🟡 regenerados con el Art Pack 2.0, **sin voz**; falta tu revisión | `content/video/`, `tools/video/` |
| Hosting y formularios (para A1/A2) | ✅ recomendación definitiva (D-016): Netlify Drop + Netlify Forms; dominio opcional en Cloudflare | docs/HOSTING_AND_FORMS.md |
| Reseñas de la competencia | 🟡 parcial: quejas anecdóticas con fuente; muestra de 30 bloqueada por la red | MARKET_RESEARCH §2 |
| Agentes y skills | ✅ 5 agentes, 16 skills, 3 reglas | `.claude/` |
| Investigación de mercado, concepto visual, lotería, campaña | ✅ con PENDIENTES / borradores | `business/`, `docs/VISUAL_CONCEPT.md` |
| Juego Flutter | ⏸ pausado hasta el GO; sin compilar; usa todavía el modelo v1 | `apps/mobile/PAUSED.md` |

## Pruebas ejecutadas (2026-12-17, contenedor Linux, Python 3.13, Node 22, Dart 3.14.3, Chromium de Playwright)

Salidas completas: `docs/evidence/test-runs/2026-12-17/` (índice en su README.md).

| Comando | Resultado |
|---|---|
| **`bash scripts/check.sh` (Stripe sandbox, D-038, 2026-12-18)** | exit 0: **pytest 186**, **E2E 60/60**, reservas 10/10, dart 35; QA `verify_qa_build.js` **105/105**; pública `verify_netlify_build.js` **54/54** |
| `bash scripts/check.sh` (corrección Netlify, D-037) | exit 0: **pytest 182**, **E2E 59/59**, reservas 10/10, dart 35; build final verificada **54/54**. Reporte: `docs/evidence/netlify-fix/REPORTE.md` |
| `bash scripts/check.sh` (Final Commercial Readiness) | exit 0: **pytest 180 passed**, **E2E 57/57**, reservas 10/10, `dart analyze` sin hallazgos, **dart 35 passed**, kit LA14 armado. Salida: `docs/evidence/final-readiness/check_2026-12-17.log` |
| `bash scripts/check.sh` (Prelaunch Readiness) | exit 0: **pytest 169 passed**, **E2E 56/56**, reservas modo test **10/10 flujos**, `dart analyze` sin hallazgos, **dart 35 passed**. Salida: `docs/evidence/prelaunch-readiness/check_2026-12-17.log` |
| `bash scripts/check.sh` (tras LA14) | exit 0: **pytest 149 passed**, **E2E 49/49**, `dart analyze` sin hallazgos, **dart 35 passed**. Salida: `docs/evidence/la14/check_2026-12-17.log` |
| `python3 -m pytest -v tests/python` | **149 passed** (+20 de campaña, +1 de `utm_content`) |
| `node --test tests/landing/*.test.js` | **49 pass, 0 fail** (+12: las 6 URL de LA14 en es-MX y en-US). Antes, 37: 15 demo + 4 modo prueba + 9 modo live/Netlify + 5 tienda parental + **4 Art Pack** (arte final, vocabulario final y «Concepto ilustrado» visibles en ES/EN, móvil y escritorio) |
| `dart analyze` + `dart test` (`packages/little_commerce`) | **No issues; 35 passed** |
| `python3 tools/deploy/build_netlify.py` | Se niega con `deploy/site.config.json` vacío (esperado); `--preview` arma la carpeta con franja «NO PUBLICAR» |
| `python3 tools/muse/build_kit.py` | Kit de 105 archivos (incluye `09_EXPERIMENTO_LA14/`, Reels, estáticos 4:5 y arte final); validado por `test_muse_kit.py` |

**Capturas:** `docs/evidence/landing/` (generadas por las pruebas) y `docs/entrega/capturas/` (12 capturas de entrega: secciones ES/EN, escritorio y móvil).

**Defectos encontrados y corregidos en v2:** import sin uso en Dart; manifiesto del pueblito con `product_id: null`; títulos inconsistentes entre catálogo y manifiestos; la prueba de precios detectaba «/month» de la tarjeta de suscripción oculta; imágenes diferidas (lazy) se marcaban como rotas en la prueba móvil.

**No probado:** Netlify real, DNS/HTTPS del dominio, entrega de correos de notificación; sandbox de Apple/Google y Family Sharing reales; la app Flutter; dispositivos reales; lectores de pantalla; Stripe real en modo test (sin cuenta ni red hacia Stripe; se probó la simulación firmada); el servidor en tu Mac.

## Presupuesto

Gastado: **$0 MXN** de $5,000. No se contrataron servicios, no se publicó nada, no se contactó a nadie y no hay compras reales.

## Otros proyectos en este entorno (pausados, sin cambios)

`/home/user/magico-mexico-kids` y `/home/user/radar-competitivo-ai`. Ver D-001.
