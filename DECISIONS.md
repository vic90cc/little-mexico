# Decisiones

Formato: ID · fecha · decisión · alternativas · razón · evidencia · aprobación.

## D-001 · 2026-12-17 · Little México sustituye a «Mágico México Kids» y a «Radar Competitivo AI»
- **Decisión:** el repositorio activo es `little-mexico/`. Los dos proyectos anteriores quedan **pausados** y sin cambios, en `/home/user/magico-mexico-kids` y `/home/user/radar-competitivo-ai`.
- **Razón:** el fundador entregó un brief nuevo y pidió continuar con él.
- **Aprobación:** fundador («Continúa con este»).

## D-002 · 2026-12-17 · Pausar Flutter hasta el GO
- **Decisión:** el prototipo Flutter se copió a `apps/mobile/` como referencia, **sin compilar ni probar** (ver PAUSED.md). No se trabajará en él durante la Fase 0.
- **Alternativa:** terminarlo ahora. Se descartó porque el brief (§24) lo prohíbe antes de validar la voluntad de pago.
- **Aprobación:** implícita en el brief.

## D-003 · 2026-12-17 · Ciudad piloto: Los Ángeles
- **Alternativas:** Houston; dos ciudades a la vez.
- **Razón:** es la audiencia absoluta más grande, con un perfil generacional afín al segmento A. El T1 (US$33) no permite comparar dos ciudades. Ver CUSTOMER_SEGMENTS.md.
- **Riesgo:** CPC alto. Regla de cambio a Houston en VALIDATION_PLAN.md.
- **Aprobación:** ✅ fundador, 2026-12-17.

## D-004 · 2026-12-17 · Fuente única de la oferta: `business/offer.json` — **reemplazada por D-013**
- **Decisión:** la landing usa `offer.js`, generado desde ese archivo, y los documentos y anuncios lo citan. Un test falla si alguno diverge.
- **Razón:** evita precios inconsistentes entre los anuncios, la landing y las finanzas.

## D-005 · 2026-12-17 · Landing sin red: formulario en modo demo
- **Decisión:** la landing no tiene backend, cookies, analítica ni píxeles, y su CSP pone `connect-src 'none'`. El formulario valida y confirma, pero **no** envía ni guarda nada.
- **Razón:** el brief prohíbe captar datos sin aprobación.
- **Siguiente paso:** activar el envío requiere la aprobación A2 y elegir proveedor.

## D-006 · 2026-12-17 · T1 con solo 2 creativos
- **Razón:** con $600 MXN (≈ US$33), cuatro creativos recibirían ~US$8 cada uno y no darían señal. A2 y B2 quedan en reserva.

## D-007 · 2026-12-17 · Reserva de US$5 diseñada como «Familia Fundadora», no como compra de la app
- **Razón:** no prometer una equivalencia con compras dentro de la app (reglas de tiendas), reembolso garantizado y honestidad sobre lo que todavía no existe.
- **Estado:** simulación local lista (D-010). En modo real sigue **desactivada**: activarla requiere la aprobación A5.

## D-008 · 2026-12-17 · Arte original generado por código (SVG)
- **Alternativas:** generación con IA de imágenes o banco de imágenes.
- **Razón:** costo $0, licencia propia clara, consistencia y regeneración reproducible.
- **Limitación:** la calidad es de concepto, no de arte final.

## D-009 · 2026-12-17 · Precios de offer.json aprobados para la prueba — **reemplazada por D-011**
- **Decisión:** se aprueban los precios (gratis / US$3.99 / US$5.99 / US$39.99) y la reserva de US$5 para el experimento. Siguen siendo hipótesis de mercado.
- **Aprobación:** ✅ fundador, 2026-12-17. Registrado en `business/offer.json` → `approval`.

## D-010 · 2026-12-17 · Formulario y reserva en modo prueba con un servidor local (sin terceros)
- **Decisión:** `tools/test_server/server.py` (solo librería estándar de Python, en 127.0.0.1) sirve la landing en modo `test`:
  - registro real, pero solo con correos de dominios de prueba;
  - doble opt-in simulado y borrado de datos;
  - checkout de reserva simulado con reembolso.
  - Opcionalmente acepta un Payment Link de Stripe **solo en modo test**.
- **Alternativas descartadas:**
  - integrar ya un proveedor de formularios o Stripe con claves, porque requiere cuentas a tu nombre y no hay credenciales;
  - un backend propio en la nube, porque sería infraestructura y gasto innecesarios.
- **Razón:**
  - permite probar el flujo completo y sus estados hoy, a costo $0, sin captar datos reales;
  - el repositorio sigue en modo `demo` y el modo `live` no existe en el código;
  - un Payment Link evita guardar secretos en el repositorio.
- **Aprobación:** ✅ fundador («prepara formulario y reserva en modo prueba»). Para «live» siguen haciendo falta A1, A2 y A5.

## D-011 · 2026-12-17 · Cambio estratégico: compras únicas por mundo y paquetes; sin suscripción en el MVP
- **Decisión:** modelo Free Explorer + mundo individual (US$4.99 / $89 MXN) + paquetes de 2, 3, 6 y 12 mundos (US$8.99, 12.99, 22.99, 39.99 / $159, 229, 399, 699 MXN). Todos no consumibles, de precio fijo, configurables en `catalog.json`. La suscripción solo se mide como interés (EXP-E).
- **Alternativas:** mantener pasaporte mensual/anual (v1).
- **Razón:** Strategic Update v2.0 del fundador; además, el modelo v1 dependía de una permanencia que no se puede medir en Fase 0 y la objeción «otra suscripción» era central (MARKET_RESEARCH).
- **Riesgo:** con CAC US$10, una sola compra de US$4.99 no recupera el CAC (se necesitan 3; FINOPS §3). La rentabilidad depende de paquetes y recompra.
- **Aprobación:** ✅ fundador (Strategic Update v2.0). Precios: hipótesis.

## D-012 · 2026-12-17 · Lógica de compras en un paquete Dart puro (`packages/little_commerce`)
- **Razón:** se puede probar hoy sin Flutter ni tiendas, se reutiliza en la app al retomarla y aísla al proveedor (in_app_purchase o RevenueCat) detrás de `PurchaseProvider`.
- **Alternativa:** modificar `apps/mobile/lib/integrations/purchases` (pausado, sin compilar): se migrará en Fase 1.

## D-013 · 2026-12-17 · `business/catalog/catalog.json` reemplaza a `offer.json`
- **Decisión:** una sola fuente para mundos, productos, paquetes, store ids, reglas y reserva; `experiments.json` para mensajes y ofertas A–E. La landing usa `catalog.js` generado; las pruebas verifican coherencia con manifiestos.

## D-014 · 2026-12-17 · Paquetes de precio fijo + asesor de solapamiento (sin precios dinámicos ni créditos)
- **Razón:** Apple no ofrece precio por propiedad previa en compras dentro de la app; los créditos serían una moneda virtual. Ver docs/MONETIZATION.md §3–4.
- **Mitigación:** mostrar qué es nuevo, ocultar paquetes sin contenido nuevo, exigir confirmación con solapamiento y recomendar individuales si salen más baratos.

## D-015 · 2026-12-17 · Muse vía archivos, no integración
- **Decisión:** `business/muse/` con plantillas y `validate.py`; sin API ni credenciales. Toda recomendación lleva `requires_founder_approval: true`.

## D-016 · 2026-12-17 · Hosting y formulario: Netlify (Drop) + Netlify Forms; dominio en Cloudflare Registrar
- **Decisión (recomendación definitiva, pendiente de tu aprobación A1/A2):** publicar la carpeta generada en Netlify Drop (sin subir el repo), formulario con Netlify Forms; dominio opcional en Cloudflare Registrar (al costo) con CNAME a Netlify.
- **Alternativas:** Cloudflare Pages + Formspree (50 envíos/mes, dos proveedores); GitHub Pages (términos restrictivos para fines comerciales y exige push); Tally (iframe, rompe diseño y CSP).
- **Razón:** una sola cuenta, $0, sin scripts de terceros, sin límite práctico de envíos, despliegue arrastrando una carpeta. Ver docs/HOSTING_AND_FORMS.md.
- **Limitación:** Netlify no hace doble opt-in → en el sitio publicado se oculta la casilla de novedades; los datos quedan en Netlify (EUA), declarado en el aviso.

## D-017 · 2026-12-17 · El modo «live» existe solo en la carpeta de publicación
- **Decisión:** `apps/landing/config.js` sigue en `demo`. `tools/deploy/build_netlify.py` genera `dist/netlify/` con `mode: "live"` y exige responsable, correo de contacto y URL. Si faltan, el sitio muestra «Configuración incompleta» y bloquea el formulario. Incluye trampa anti-spam, cabeceras de seguridad (`_headers`) y etiquetas para compartir.
- **Razón:** que nada se capte por accidente desde el repo y que publicar sea un acto explícito del fundador.

## D-018 · 2026-12-17 · ~~Dos líneas: Little México Play (principal) y Print (complementaria)~~ — SUSTITUIDA por D-020
- **Decisión (del fundador, comunicada mediante el plan de Muse):**
  - Play, la app, es la prioridad de validación.
  - Print, imprimibles en Etsy, es una línea aparte, con $0 de pauta, criterios propios y operada con Muse.
  - Una venta de Print **no valida** Play.
  - Las dos comparten personajes y arte; no comparten presupuesto, embudo ni criterio de éxito.
- **Alcance de este repositorio:** solo Play. La tienda de Etsy y su pack no viven aquí.
- **Alertas:**
  - Publicar a Milo en Etsy expone la propiedad intelectual antes de la búsqueda de marca (A8) y de la revisión cultural (A6).
  - La lotería gratuita de la landing debe diferenciarse del pack de pago.
  - Las cifras de Etsy son de Muse y no se verificaron.

## D-019 · 2026-12-17 · T1 final tras la revisión de Muse (pendiente de A3)
- **Decisión propuesta:**
  - Dos creativos en inglés de 15 s: A2-roots-en (raíces, lotería) y B2-words-en (primeras palabras).
  - `offer=single` ($4.99) y `utm_campaign` de Muse.
  - Copy sin «ever» y con «Coming soon».
  - Marca «Little México» en T1.
  - Visitas medidas con los clics en el enlace (no hay píxel).
  - Reglas de paro combinadas.
  - El criterio de Muse (CTR ≥ 1 % y ≤ $60 MXN por correo) habilita T2, pero no es el GO.
- **Razón:**
  - el mismo idioma en ambos creativos aísla la variable del mensaje;
  - ninguna promesa absoluta contradice D-011;
  - la honestidad sobre el estado de la app;
  - la regla de no rastrear.
- **Detalle:** `business/muse/reports/2026-12-17_revision_claude_code.md`.

## D-020 · 2026-12-17 · Etsy es un proyecto independiente; no forma parte de Little México
- **Decisión (del fundador, Recovery V3.1):** sustituye a D-018. Etsy y los imprimibles pertenecen a otro proyecto completamente independiente. Little México **no** incorpora Etsy, tiendas de imprimibles, sus métricas ni su presupuesto.
- **Se conserva de la revisión de Muse:** solo lo que corresponde a la app (D-019: primera tanda A Raíces / B Español en inglés, US$4.99, $300 + $300 MXN, «en desarrollo», reglas de paro).
- **Qué cambió en el repositorio:**
  - FOUNDER_ACTIONS, la respuesta a Muse y la revisión ya no contienen tareas ni alertas de Etsy;
  - la copia de la respuesta de Muse se conserva como registro histórico, con una nota de alcance;
  - la lotería gratuita de la landing sigue siendo el regalo de Little México (sin cambios).

## D-021 · 2026-12-17 · Checkpoint de continuidad obligatorio
- **Decisión:** `SESSION_CHECKPOINT.md` registra fase, último checkpoint funcional, tarea en curso, archivos modificados, bloqueos, decisiones, presupuesto, autorizaciones y siguiente acción exacta. Se lee al iniciar cada sesión (CLAUDE.md) y se actualiza después de cada incremento relevante.
- **Razón:** se perdió contexto entre sesiones; el repositorio debe bastar para continuar.

## D-022 · 2026-12-17 · Arte definitivo externo (ChatGPT) y recursos desacoplados por asset_id
- **Decisión (del fundador):** la dirección artística y el arte definitivo se hacen fuera, con ChatGPT, y llegarán como **Little México Art Pack**. Claude Code no rediseña personajes, logotipos, escenarios ni ilustraciones; el arte actual queda como **placeholder temporal**.
- **Implementación:**
  - `content/art/asset_manifest.json` define 45 slots (35 requeridos, 10 opcionales) con su especificación técnica;
  - el código usa `asset_id`: el catálogo guarda `art_id`, `index.html` usa `data-asset` y los generadores usan `asset_paths.js`;
  - `tools/art/assets.py` valida e integra el paquete;
  - la especificación para ChatGPT está en docs/ART_PACK_SPEC.md.
- **Garantía:** integrar arte no modifica `catalog.json`, precios, compras ni textos. Una prueba lo verifica con un paquete sintético.
- **Formatos:** PNG o SVG, sRGB; transparencia donde aplica; proporciones exactas (1:1, 16:9, 4:1). Los SVG no pueden tener scripts ni recursos externos, y los metadatos de los PNG se eliminan.

## D-023 · 2026-12-17 · Vocabulario de la lotería y Art Pack 2.0
- **Decisión (del fundador):**
  - la casa se rediseña con arquitectura colonial mexicana;
  - la flor se ilustra como **dalia** (la carta dice «la flor», con el detalle «dalia / dahlia»);
  - el **nopal** sustituye al árbol y la **pirámide mesoamericana** sustituye al globo;
  - el **cempasúchil se reserva** para el mundo Día de Muertos.
- **Implementación:**
  - slots `vocab.arbol` → `vocab.nopal` y `vocab.globo` → `vocab.piramide` en `asset_manifest.json` (siguen siendo 16 cartas y 35 slots requeridos);
  - el vocabulario bilingüe sale de la lista `LOTERIA` de `tools/art/build_vocab_svgs.py` → `content/art/vocab/index.json`, ahora referenciado por `asset_id`;
  - `arbol.svg` y `globo.svg` se conservan solo como placeholders de íconos de mundo;
  - el Art Pack 2.0 no reemplaza arte de la 1.0 (prueba `test_art_pack_v1_partial_integration`).
- **Sin cambios:** catálogo, precios, compras y estrategia comercial.

## D-024 · 2026-12-17 · Variantes web ligeras del arte en la landing (ART-6)
- **Decisión (aprobada por el fundador):** la landing sirve variantes WebP generadas al sincronizar, no los originales del Art Pack. El favicon es un PNG de 64 px.
- **Medición** (Chromium, `?lang=es`; evidencia en `docs/evidence/art-6-web-variants/`):
  - arte descargado en escritorio: 7534 KB → **825 KB**;
  - página completa: 8555 KB → **1846 KB**;
  - arte de carga inicial (sin `loading=lazy`), según `assets.py weight`: 1952 KB → **114 KB**;
  - carpeta `apps/landing`: 18 MB → 8 MB.
- **Detalles:**
  - WebP calidad 82, al doble del ancho mostrado;
  - se escala en RGBA antes de codificar para evitar alfa residual (se veía un cuadro tenue detrás de Milo);
  - el hash en el nombre evita cachés viejas;
  - para generar variantes nuevas hace falta ffmpeg; si no está, se reutilizan las versionadas.
- **Compatibilidad:** WebP funciona en Safari 14+, Chrome y Firefox. No hay fallback a PNG para navegadores anteriores a 2020.
- **Sin cambios:** el arte original, los anuncios, los videos, la lotería, el catálogo, los precios y las compras.

## D-025 · 2026-12-17 · Experimento LA14: 3 ángulos, 14 días, ≤ $600 MXN con IVA
- **Decisión (pedida por el fundador; publicación y gasto pendientes de A1–A3):** la primera tanda pagada pasa de 2 ángulos en inglés (D-019) a **3 ángulos bilingües**: A Raíces (`roots`), B Español (`spanish`) y C Pago único (`nofee`). Son 6 anuncios, 3 Reels de 15 s y 14 días orgánicos.
- **Presupuesto:** $172 MXN *lifetime* por conjunto (ABO), días 3–9. Total $516 MXN, ≈ $599 con un IVA del 16 % (VERIFICAR). Sustituye el reparto de $300 + $300 de D-019. El tope de $600 MXN no cambia.
- **Público:** adultos de 25–49 años, LA ciudad + 25 mi, categorías de padres (VERIFICAR). Mismo público en todos los conjuntos y nunca segmentación étnica.
- **Reglas de paro adaptadas al tamaño:** $50 sin clics; CTR < 0.4 % tras 800 impresiones; CPC > US$1.50 tras $100.
- **Regla de ganador:** CTR ≥ 1.5× el del segundo, con ≥ 15 clics.
- **Medición:** el formulario agrega `utm_content` (id del anuncio).
- **Fuente única:** `business/campaigns/la-14d/campaign.json`. `tools/campaign/build_campaign.py` la valida: aviso «en desarrollo», sin testimonios ni urgencia, precios del catálogo marcados como experimentales y sin Etsy.
- **Sin cambios:** catálogo, precios, compras y landing (salvo `utm_content`).

## D-026 · 2026-12-17 · Art Pack 3.0 (íconos de mundo) y 4.0 (logotipo)
- **3.0:** se integraron los 11 íconos de mundo pendientes. Los **35 slots requeridos ya son arte final**.
- **4.0:** se integró `brand.logo.horizontal`, que ahora aparece en el encabezado de la landing, los anuncios y los videos.
- **`brand.app_icon` rechazado:** pesa 1575 KB y el máximo de la especificación es 1500 KB. La recompresión sin pérdida no lo bajó del límite y el límite **no se relajó**. Hay que pedir a ChatGPT una versión que cumpla. Es opcional en la fase 0.
- **Paquetes v1_4 y v2 reenviados:** idénticos a los ya integrados; no se hizo nada.

## D-027 · 2026-12-17 · Edad anunciada: 3 a 6 años
- **Decisión (del fundador):** la landing, los anuncios y el kit de Muse dicen «3 a 6 años» («ages 3 to 6»). Así se corrige la incongruencia con LA14, donde la landing decía 3–5.
- **Cambios:**
  - textos de la landing: eyebrow ES/EN, meta description y el lead del mensaje `edu`;
  - videos A1/B1 regenerados;
  - ficha de producto del kit de Muse;
  - prueba `test_ad_age_range_matches_landing_d027`.
- **Sin cambios:** `catalog.json` (`age_range: "3-5"` es la edad de **diseño** de las actividades, no se muestra al público y el fundador pidió no tocar el catálogo), precios y compras. La edad de diseño sigue siendo «inicialmente 3 a 5» dentro del público de 2 a 6 años.

## D-028 · 2026-12-17 · Reserva US$5: confirmación del procesador (Stripe en modo test); cobros reales deshabilitados
- **Principio:** una reserva cuenta solo si la confirma el procesador mediante un evento firmado (`checkout.session.completed` con `payment_status=paid`). Los parámetros de URL **nunca** confirman: la landing muestra «pendiente» o «esta página no confirma pagos».
- **Implementado:**
  - `tools/reservations/stripe_ledger.py`: firma `Stripe-Signature` (HMAC-SHA256, tolerancia de 300 s), idempotencia por `event.id`, rechazo de `livemode` y deduplicación de hogares por hash del correo;
  - estados que distingue: pagado, fallido, cancelado o vencido, duplicado y reembolsado;
  - `ingreso_reconocido_usd` siempre es 0;
  - el servidor de prueba local emite eventos firmados, con webhook y estado en `/api/reservation/status`;
  - `build_netlify.py` falla si `reservation.enabled=true` o si la configuración trae claves de pago.
- **Evidencia:** `tools/reservations/evidence_test_mode.py` produce **10/10 flujos** (`docs/evidence/stripe-test/flujos.json`), más los E2E de `testmode.test.js`.
- **Pendiente del fundador:** correr Stripe en modo test real con su cuenta (`docs/STRIPE_TEST_MODE.md` §3).
- **Cobros reales:** se habilitan solo con aprobación A5, revisión legal y fiscal, términos bilingües aprobados (`docs/RESERVATION_TERMS.md`, BORRADOR) y una prueba satisfactoria.

## D-029 · 2026-12-17 · CRO de la landing móvil
- **Orden de secciones:** hero → beneficios → vistazo a las actividades → estado «en desarrollo» → mundos → precios → lotería → formulario.
- **Encabezado y personaje más compactos;** misma identidad visual.
- **Móvil:**
  - galería y mundos en carrusel;
  - CTA fijo con «App en desarrollo · nada a la venta», que aparece solo a mitad de página y nunca sobre el formulario;
  - objetivos táctiles ≥ 44 px.
- **Medido en ES (390 px):**
  - alto total de 11 740 a 7 185 px;
  - encabezado de 142 a 114 px;
  - el formulario sube de 8 994 a 4 499 px;
  - el aviso «en desarrollo» ya entra en la primera pantalla.
- **Evidencia:** `docs/evidence/cro-movil/`.
- **Pruebas:** `tests/landing/cro.test.js` y `audit.test.js`.
- **Sin cambios:** precios, catálogo y modelo de compra única.

## D-030 · 2026-12-17 · Versiones ES, EN y bilingüe de los 3 ángulos sin más conjuntos
- **Creativos:** cada anuncio de LA14 tiene una versión bilingüe, otra en español y otra en inglés (Reels de 15 s y estáticos 4:5), declaradas en `creative_by_lang` de `campaign.json`.
- **Recomendado:**
  - un solo anuncio por ángulo con la opción de varios idiomas de Meta (EN por defecto y traducción ES; VERIFICAR en Ads Manager);
  - alternativa: la versión bilingüe.
- **No se multiplican conjuntos:** con $516 MXN, separarlos por idioma dejaría unos $86 por conjunto, sin lectura posible.
- **Medición del idioma:** con el campo `lang` del formulario.
- **Presupuesto:** sin cambios.

## D-031 · 2026-12-17 · Escalera de evidencia y gates refinados
- **Qué no es validación de pago:** impresiones, clics y registros.
- **Qué no es ingreso:** las reservas reembolsables.
- **Qué se mide:** hogares pagadores independientes, CAC por hogar, conversión, reembolsos e intención por módulo y por paquete.
- **Gates:**
  - **≥ 5 hogares verificados por el procesador** → solo se considera un **vertical slice**, no los 13 mundos;
  - **< 100 clics por prueba** → **INCONCLUSO**, nunca STOP automático;
  - **STOP o pausa** solo con ≥ 2 pruebas razonables, 0 hogares y < 20 leads.
- **Implementado en:** `business/analytics/analyze.py` (`decide()`) y `VALIDATION_PLAN.md` §0 y §4.

## D-032 · 2026-12-17 · Art Pack 4.1: `brand.app_icon`
- **Integrado:** solo el slot `brand.app_icon`, que pasó la validación con 0 errores y ya cumple el límite de peso de D-026.
- **Sin cambios:** los demás recursos aprobados.
- **Evidencia:** `docs/evidence/art-pack-v4_1/validacion.txt`.

## D-027 (ratificada) · 2026-12-17
El brief del sprint pedía 3 a 5 años, pero el fundador confirmó **3 a 6** («Ajusta todo a de 3 a 6»). La landing, los anuncios, los videos y las campañas dicen 3 a 6. El `age_range` de diseño del catálogo no cambia.

## D-033 · 2026-12-17 · Edad objetivo: 3 a 5 años (reemplaza a D-027)
- **Decisión (del fundador, sprint Final Commercial Readiness):** landing, anuncios, videos, campañas, kit de Muse y documentación dicen «3 a 5 años», el mismo rango que usa Muse.
- **Segmentación:** solo la categoría de padres de preescolar; se quitó la de 6 a 8 años.
- **Regenerado:** videos A2 y B2, `catalog.js` y los archivos de la campaña.
- **Prueba:** `test_ad_age_range_matches_landing_d033` busca restos de «3 a 6» en las fuentes.

## D-034 · 2026-12-17 · Los imprimibles no son el incentivo; reservas clasificadas
- La reserva incluye solo el acceso prioritario a la beta de la app y un voto sobre el primer mundo de pago único. Ya **no** incluye imprimibles.
- La lotería pasa a ser un extra gratuito, descargable sin registro, **después** del formulario y con el aviso «no es parte de la app ni de la reserva».
- `build_campaign.py` rechaza anuncios que mencionen imprimibles o la lotería.
- **Libro de reservas:**
  - origen: simulación local, Stripe test o Stripe live;
  - categorías: independiente, conocido (lista privada `private/known.txt`), prueba, duplicado, reembolsado, fallido o cancelado;
  - solo los hogares independientes de Stripe live cuentan para el gate;
  - avisa de las fechas límite de reembolso y desglosa por anuncio y por idioma.

## D-035 · 2026-12-17 · `campaign.json` es la única fuente de LA14
- **Qué guarda:** presupuesto, segmentación, ids, idiomas, UTM, calendario (`schedule`), reglas de paro (`stop_rules`), regla de ganador (`winner_rule`), esquema de métricas (`metrics_schema`), atribución de reservas y **compuerta de lanzamiento** (`launch_gate`, G1–G8).
- **Vistas generadas:** `CONFIG.md` es la vista legible.
- **Sin cifras repetidas:** `PLAN.md` y `VALIDATION_PLAN.md` ya no repiten cifras; el validador falla si reaparecen.
- **Contradicciones eliminadas en `VALIDATION_PLAN.md`:**
  - T1 con 2 creativos A1/B1;
  - H3 con 2 propuestas;
  - términos de la reserva duplicados.
- **Compuerta:** `build_campaign.py --gate` sale con 1 mientras falte algún punto. **La campaña no empieza** sin el embudo completo verificado en producción, incluida la reserva aprobada.
- **Kit de Muse ligero:** `tools/muse/build_la14_kit.py` genera `dist/MUSE_LA14_KIT.zip`.

## D-036 · 2026-12-17 · Despliegue mínimo de reservas reales (diseñado; apagado)
- **Flujo:** Payment Link de Stripe con `client_reference_id=<anuncio>__<idioma>` → recibo de Stripe (la confirmación para la familia) → exportación semanal de eventos con una clave restringida de solo lectura → `stripe_ledger.py --allow-live --known`. Sin webhook ni backend, por ahora.
- **Build:** `build_netlify.py --enable-reservation` solo acepta un Payment Link `test_` en `--preview`. Un Payment Link live exige las fechas de A5, de la revisión legal y de la revisión fiscal, y términos sin BORRADOR. Por defecto la reserva sigue apagada.
- **Honestidad:** con la reserva activa, la landing ya no dice «no cobramos nada»; explica que solo existe la reserva opcional y reembolsable.
- **Documentos:** `docs/RESERVATIONS_LIVE.md` y `docs/STRIPE_TEST_MODE.md` §3 (prueba real en modo test, distinta de la simulación).

## D-037 · 2026-12-17 · Netlify Forms en sitio privado: causa raíz y medición sin rastreadores
- **Síntoma:** el formulario `beta-padres` se detectaba, pero cada envío mostraba error y no llegaba al panel.
- **Causa raíz:** el `fetch` usaba `credentials: "omit"`. Con el sitio privado, el POST salía sin la cookie de acceso y la respuesta era 401. **Corrección:** `same-origin`. El error ahora muestra el código HTTP. Hay pruebas de regresión con un sitio protegido simulado.
- **Responsable visible:** «playlittlemexico». Los datos del responsable viven solo en `private/site.config.json`, fuera de git.
- **Medición del embudo:** solo agregados de Meta, Netlify Forms y Stripe, sin píxel ni analítica (`docs/FUNNEL_MEASUREMENT.md`, `tools/analytics/leads_summary.py`). Netlify Analytics (de pago) no se usa sin aprobación.
- **Pendientes de lanzamiento público:** `docs/LAUNCH_BLOCKERS.md`. Destaca la revisión legal del aviso con un responsable seudónimo.

## D-038 · 2026-12-18 · Reserva de US$5 con Payment Link: QA en sandbox separada de producción
- **CTA aprobado por el fundador:** «Reserve Early Access — $5» / «Reserva tu acceso anticipado — $5 USD». Los términos junto al CTA dicen: en desarrollo, sin fecha de lanzamiento, sin suscripción, cómo pedir el reembolso, solo 18+.
- **QA y producción separadas:**
  - `build_netlify.py --qa` solo acepta enlaces `test_` de `deploy/reservation.qa.json`, usa el formulario `beta-padres-qa`, muestra un banner de QA y es `noindex`;
  - la build pública sigue **sin checkout** hasta A5;
  - el enlace live solo entra con `--enable-reservation` (D-036);
  - `app.js` rechaza en el navegador cualquier mezcla de enlace y modo.
- **Confirmación:** `gracias.html` («After payment») **no confirma pagos**. La confirmación es el recibo de Stripe y la conciliación se hace en el Dashboard o con `stripe_ledger.py`. Sin backend ni webhooks en producción durante la validación.
- **Métricas:**
  - clic en el CTA = sesión de checkout creada en Stripe;
  - `embudo_live` incluye bruto, reembolsos, comisiones estimadas, neto, familias únicas y CPA;
  - son prueba (nunca cuentan): eventos test, correos `@example.com` o `.test`, y referencias `QA-` o `prueba`.
- **Hallazgos en el sandbox real (2026-12-18):**
  - el nombre del producto dice «ittle México…» (lo corrige el fundador);
  - «After payment» todavía muestra la página de Stripe;
  - Link pide teléfono (se recomienda apagarlo).
- **GO/NO-GO:** NO-GO para la validación pagada hasta completar `docs/STRIPE_SANDBOX_QA.md` §8.
