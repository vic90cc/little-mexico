# Reserva de US$5 con Stripe: integración, QA en sandbox y paso a producción (D-038)

> **Estado (2026-12-18, actualizado tras las pruebas manuales del fundador):** QA de la reserva en **sandbox** completa, salvo conciliar la última transacción y probar un pago duplicado. El ZIP de producción **no tiene checkout** y sirve para restaurar la landing. No hay cobros reales, gasto ni campañas.
> **Leyenda de evidencia:** **[C]** ejecutado y verificado por Claude con Playwright · **[F]** hecho por el fundador en su Dashboard; Claude no tiene acceso, así que se registra como **reportado por el fundador**.
> Evidencias: `docs/evidence/stripe-sandbox/`.

## 1. Configuración visible del Payment Link (verificada el 2026-12-18 en el checkout real de Stripe)
Enlace: `https://buy.stripe.com/test_4gM28s5GS0yA86Ta5O7ss00` (cuenta «Little Mexico QA», insignia **Sandbox**).

| Esperado | Visto en Stripe | Estado |
|---|---|---|
| Producto «Little México – Early Access Reservation» | 1.ª revisión: «ittle México…» · **re-verificación [C]**: «Little México – Early Access Reservation» (`reverificacion-checkout-*.png`) | ✅ corregido |
| Precio 5 USD | **$5.00** (EN) · **USD 5.00** (ES) | ✅ |
| Pago único, sin suscripción | Sin «per month»; descripción «No subscription» | ✅ |
| Reembolsable / en desarrollo | Descripción «Currently in development. Fully refundable reservation.» | ✅ |
| Nombre público del negocio | «Little Mexico QA.»: es el nombre visible y también el del estado de cuenta | ⚠️ En producción: «Little México» |
| Datos mínimos | **Re-verificación [C]:** sin Link y sin campo de teléfono; solo correo, tarjeta, titular, país y ZIP | ✅ |
| Después del pago | Redirige a `gracias.html` **[F]**, comprobado por el fundador | ✅ (reportado) |

Capturas: `stripe-checkout-escritorio.png`, `stripe-checkout-movil.png`, `stripe-checkout-movil-es.png`.

## 2. Qué cambió en la landing
- **CTA:** EN «**Reserve Early Access — $5**» · ES «**Reserva tu acceso anticipado — $5 USD**». El monto sale de `catalog.json`.
- **Términos visibles junto al CTA:**
  - qué recibe: lugar prioritario en la beta y un voto por el primer mundo;
  - que la app está **en desarrollo, sin fecha de lanzamiento**;
  - que no es compra de mundos ni suscripción: es **un solo pago**;
  - reembolso total, con un nuevo punto «**cómo pedir el reembolso**» por correo a playlittlemexico@gmail.com, de 5 a 10 días hábiles del banco;
  - reembolso automático a los 120 días;
  - **solo adultos 18+** con casilla obligatoria;
  - que Stripe procesa el pago y nunca vemos la tarjeta.
- **Después de registrarse en la beta:** aparece un enlace a la reserva opcional. El formulario `beta-padres` no cambia.
- **Honestidad:** con la reserva activa, los textos «no cobramos nada / nada a la venta» cambian a «reserva opcional y reembolsable».
- **`gracias.html` (nueva):** página bilingüe que toma el idioma del navegador. Incluye:
  - agradecimiento;
  - **«esta página no confirma pagos; el recibo de Stripe sí»**;
  - etapa de desarrollo;
  - reembolso;
  - correo;
  - botón para volver a la landing.

  No lee parámetros del pago, no tiene rastreadores y es `noindex`.
- **Guardas contra enlaces equivocados (en dos capas):**
  1. **Al generar la build** (`build_netlify.py`):
     - la build pública no lleva enlace;
     - `--qa` solo acepta enlaces `test_`;
     - un enlace live exige A5, la revisión legal y fiscal y términos sin BORRADOR;
     - `--qa` no se combina con `--enable-reservation`.
  2. **En el navegador** (`app.js`): oculta la reserva si un enlace test llega marcado como live, si un enlace live llega en QA o si el dominio no es `buy.stripe.com`.
- **Separación QA / producción:**

  | Variante | Enlace | Formulario | Señales | Salida |
  |---|---|---|---|---|
  | **QA** | `deploy/reservation.qa.json` (solo test) | `beta-padres-qa` | banner «QA PRIVADA», `noindex` y `Disallow: /` | `dist/netlify-qa/` |
  | **Producción** | `deploy/reservation.config.json` (live; no existe hasta A5) | `beta-padres` | — | `dist/netlify/` |

## 3. Resultados de QA
**Fuentes:**
- **[A]** automatizado con Playwright contra la build (`node tools/review/verify_qa_build.js`, **105/105**, `verificacion_qa.md`);
- **[S]** ejecutado con Playwright **en el checkout real de Stripe sandbox**, con tarjetas de prueba (sin dinero real);
- **[F]** lo tiene que hacer el fundador en el Dashboard, porque aquí no hay acceso a la cuenta ni claves.

| # | Prueba | Fuente | Resultado |
|---|---|---|---|
| 1 | Validación del CTA (texto ES/EN, ≥44 px, exige 18+ y términos) | A | ✅ |
| 2 | Redirección a Stripe con `client_reference_id=<anuncio>__<idioma>` | A + S | ✅ La build redirige al enlace exacto (A). Stripe aceptó la URL con `client_reference_id` (S) |
| 3 | Precio de 5 USD | S | ✅ $5.00 / USD 5.00 |
| 4 | Sin suscripciones | S + A | ✅ sin cobro recurrente en Stripe ni en la landing |
| 5 | Pago exitoso (4242 4242 4242 4242) | S + F | ✅ «Thanks for your payment», Visa ••••4242 — $5.00 (`pago-exitoso-despues.png`). El fundador hizo además una reserva de punta a punta desde la landing de QA |
| 6 | Pago rechazado (4000 0000 0000 0002) | S | ✅ «Your credit card was declined», sin cobro (`pago-rechazado-despues.png`) |
| 7 | Abandono del checkout | S | ✅ Se abrió el checkout y se cerró sin pagar; no hubo cargo. La sesión vence sola en Stripe. Nota: Stripe no muestra un enlace de regreso a la landing |
| 8 | Confirmación posterior al pago | A + F | ✅ `gracias.html` ES/EN probada (A, 105/105). ✅ Redirección configurada y comprobada **[F]** |
| 9 | Reembolso completo | F | ✅ Reembolso de US$5 con estado **Refunded** **[F]**. ⏳ Falta conciliar la última transacción en el Dashboard |
| 10 | Móvil y escritorio | A + S | ✅ 390 px y 1366 px: sin desbordamiento, en landing, reserva, gracias y checkout |
| 11 | Regresión del formulario | A | ✅ `beta-padres-qa` en QA, `beta-padres` en la pública (54/54, D-037), 25/25 E2E en `live.test.js` |
| 12 | Prevención de enlaces reales | A | ✅ pruebas de build (pytest) y de navegador (E2E D-038) |
| 13 | Privacidad infantil | A | ✅ sin campos de menores, sin rastreadores ni claves (`sk_`/`rk_`/`pk_`/`whsec_`) en ninguna build, 0 solicitudes externas salvo Stripe |
| 14 | Inglés y español | A + S | ✅ todo bilingüe. El checkout de Stripe se traduce, pero la descripción del producto está solo en inglés (⚠️ opcional: añadir una línea en español) |

**Pagos de prueba creados en tu sandbox:** 1 exitoso (`qa-exitoso@example.com`, US$5), 1 rechazado (`qa-rechazado@example.com`) y 1 sesión abandonada. Las tres llevan `client_reference_id` que empieza con `QA-`. Son de prueba y nunca cuentan en las métricas.

### 3b. Pruebas manuales del fundador (2026-12-18, reportadas)
| Acción | Estado |
|---|---|
| Nombre del producto corregido | ✅ y re-verificado por C en el checkout |
| Stripe Link deshabilitado | ✅ y re-verificado por C: sin Link ni teléfono |
| «After payment» → `gracias.html` | ✅ [F] |
| Reembolso de US$5 → *Refunded* | ✅ [F] |
| ZIP de QA desplegado en Netlify (privado), imágenes y mundos verificados | ✅ [F] |
| Reserva de punta a punta (landing QA → Stripe → `gracias.html`) | ✅ [F] |
| Conciliar la última transacción en el Dashboard | ⏳ [F] |
| Pago duplicado (mismo correo dos veces) y su reembolso | ⏳ no probado. Lo exige G4 |

**Nota:** las re-verificaciones abrieron 2 sesiones de checkout (`QA-reverificacion__en/es`) sin pago. Vencen solas, no generan cargo y no cuentan.

## 4. Instrucciones exactas para «After payment»
En Stripe (todavía en **Sandbox «Little Mexico QA»**):
1. Abre **Payment Links**, elige el enlace «Early Access Reservation» y pulsa **Edit** (o **…** → **Edit**).
2. En la pestaña **After payment** (en español: «Después del pago»), selecciona **Don't show confirmation page → Redirect customers to your website**.
3. URL: `https://playlittlemexico.netlify.app/gracias.html`. No agregues parámetros: la página no los necesita.
4. En **Options** (Opciones):
   - **Collect customers' addresses** y **Require customers to provide a phone number**: apagados;
   - **Allow promotion codes**: apagado;
   - **Let customers adjust quantity**: apagado;
   - **Limit the number of payments** (si aparece): apagado.
5. Pulsa **Update link** (o **Save**).
6. **Settings → Payments → Link**: desactívalo para que el checkout no pida teléfono. Recomendado, no obligatorio.
7. **Product catalog** → el producto:
   - corrige el nombre a «**Little México – Early Access Reservation**», sin punto final;
   - opcional: añade a la descripción «Reserva reembolsable de acceso anticipado. App en desarrollo. Sin suscripción.».
8. **Settings → Business → Public details** (Configuración → Detalles públicos):
   - en sandbox puede quedarse como «Little Mexico QA»;
   - en producción usa «Little México», el correo playlittlemexico@gmail.com y el descriptor de estado de cuenta «LITTLEMEXICO».
9. **Settings → Customer emails** (Correos a clientes): activa **Successful payments** y **Refunds**. En sandbox Stripe no envía recibos reales: verifícalo en producción con tu propio pago de humo.

**Verificación:** paga otra vez en el sandbox con 4242. Debes llegar a `…/gracias.html`, en tu idioma y con el banner de QA si desplegaste la versión QA.

## 5. Reembolso de prueba (5 min, tú)
1. Dashboard (Sandbox) → **Payments** → el pago de `qa-exitoso@example.com` → **Refund** → monto completo → motivo *Requested by customer* → **Refund**.
2. Comprueba que el estado cambie a **Refunded**.
3. Haz una captura (sin datos personales) y guárdala en `private/evidence/`.
4. Opcional: exporta los eventos (`docs/RESERVATIONS_LIVE.md` §3) y corre `python3 tools/reservations/stripe_ledger.py private/stripe/*.json`. Debe clasificarlo como **reembolsado** y **prueba**.

## 6. Cómo desplegar la versión de QA
- ZIP: `dist/little-mexico-landing-QA-stripe-test.zip`, generado con `python3 tools/deploy/build_netlify.py --config private/site.config.json --qa`.
- Despliégalo **solo en un sitio privado**:
  - Opción 1: tu sitio actual `playlittlemexico`, que hoy es privado. Antes de hacerlo público, despliega el ZIP de producción encima.
  - Opción 2: un segundo sitio de Netlify (p. ej. `playlittlemexico-qa`) con protección por contraseña.
- Los registros de QA llegan a un formulario distinto, `beta-padres-qa`, y no se mezclan con los reales.

## 7. Métricas del embudo (detalle en `docs/FUNNEL_MEASUREMENT.md`)
| Métrica | Fuente | Cómo |
|---|---|---|
| Visitas a la landing | Meta: clics en el enlace (aproximación) | Sin analítica ni píxel. Netlify Analytics es de pago y requiere aprobación |
| Registros de padres | Netlify Forms `beta-padres` | `leads_summary.py` (sin correos, sin conocidos ni pruebas) |
| Clics en el CTA de reserva | Stripe: sesiones de checkout creadas, porque cada clic abre una | `stripe_ledger.py` → `embudo_live.reservas_iniciadas_clics_en_cta` |
| Pagos confirmados | Stripe (eventos del procesador, **nunca la URL**) | `embudo_live.pagos_confirmados` |
| Reembolsos | Stripe | `embudo_live.reembolsado_usd` |
| Familias únicas que pagaron | Stripe live, sin duplicados ni conocidos | `embudo_live.familias_unicas_que_pagaron` (gate de 5) |
| Conversión | clics → registro → reserva | por anuncio e idioma (`utm_content`, `client_reference_id`) |
| CPA | gasto ÷ pagos confirmados | `--spend-usd N` → `cpa_por_pago_usd` |
| CAC | gasto ÷ familias únicas | `cac_por_hogar_usd` |
| Ingreso bruto / neto | Stripe live | bruto − reembolsos − comisiones (ESTIMACIÓN 2.9 % + US$0.30; la cifra real está en Stripe → Balance). Son **depósitos**, no ingreso reconocido |

**Exclusión de pagos de prueba:**
- todo evento con `livemode=false` se etiqueta `stripe_test` y no cuenta;
- también se excluyen los correos `@example.com`, `client_reference_id` que empiece con `QA-` o `prueba`, y la lista `private/known.txt`.

**UTM y Muse:**
- el CTA envía `client_reference_id = <utm_content>__<idioma>` (p. ej. `LA14-B-reel__en`);
- Muse usa los mismos `utm_content` de `campaign.json`;
- el resumen por anuncio de `stripe_ledger.py` se cruza con el reporte de Meta por id del anuncio.

## 8. Checklist de transición a producción (en orden; nada se activa sin A5)
1. [x] Reembolso de prueba hecho (§5) y «After payment» configurado y verificado en sandbox (§4). Hecho por el fundador el 2026-12-18.
1b. [ ] Conciliar la última transacción y probar un pago duplicado en sandbox (G4).
2. [ ] Búsqueda de marca (G1) y revisión **legal**: aviso de privacidad (responsable seudónimo), términos de la reserva y preventa en California.
3. [ ] Revisión **fiscal**: cómo declarar depósitos reembolsables en USD desde México.
4. [ ] `docs/RESERVATION_TERMS.md` final, sin BORRADOR y con fecha.
5. [ ] Activar la cuenta **live** de Stripe (identidad, cuenta bancaria, datos fiscales). En live: crear el **mismo** producto y precio (US$5, pago único) y el Payment Link con la misma configuración de «After payment».
6. [ ] **A5** por escrito (fecha) y crear `deploy/reservation.config.json` con el enlace live y las fechas `a5_approved_on`, `legal_review_on` y `tax_review_on`.
7. [ ] Build: `python3 tools/deploy/build_netlify.py --config private/site.config.json --enable-reservation`. Se niega si falta algo.
8. [ ] Desplegar en el sitio **público** y hacer una prueba de humo: **un pago real tuyo de US$5** → recibo por correo → aparece en Dashboard live → **reembolso** → recibo de reembolso. Tu correo va en `known.txt`.
9. [ ] Verificar G1–G8: `python3 tools/campaign/build_campaign.py --gate`.
10. [ ] Solo entonces, con aprobación de gasto (A1 y A2), arrancar LA14.

## 9. Pendientes fiscales, legales y operativos
- **Legal:**
  - marca;
  - aviso de privacidad con responsable seudónimo (puede exigir identidad y domicilio);
  - términos de la preventa y reembolso (California: preventa de un producto no disponible);
  - COPPA no aplica a la landing (solo adultos), pero se revisa para la app;
  - reglas de Meta para anuncios de productos infantiles.
- **Fiscal:**
  - tratamiento de depósitos en USD en México (RFC, régimen, IVA en servicios digitales);
  - si Stripe live acepta tu país y entidad (persona física en México): **VERIFICAR** al activar la cuenta.
- **Operativo:**
  - atender los reembolsos desde el correo (≤ 15 min por semana);
  - revisar el Dashboard cada semana;
  - plazo de 120 días para el reembolso automático (`stripe_ledger.py` avisa 14 días antes);
  - corregir el nombre del producto.

## 10. Estado GO / NO-GO para la validación comercial de 14 días
**NO-GO (2026-12-18).** La parte técnica y la QA en sandbox están listas. Estos son los **únicos bloqueantes** que faltan, según la compuerta G1–G8 de `campaign.json` (`python3 tools/campaign/build_campaign.py --gate`):

| # | Bloqueante | Gate | Quién | Esfuerzo aprox. |
|---|---|---|---|---|
| 1 | **Restaurar la landing sin cobros**: desplegar `little-mexico-landing-netlify.zip` sobre el sitio QA | G2 | F | 5 min |
| 2 | **Conciliar en sandbox**: la última transacción y una prueba de pago duplicado (mismo correo dos veces, reembolsar uno) | G4 | F | 15 min |
| 3 | **Formulario de producción**: un registro real llega a Forms → `beta-padres` y el aviso por correo | G3 | F | 5 min |
| 4 | **Búsqueda de marca** «Little México» (USPTO, IMPI, tiendas, redes) | G1 | F | 30 min |
| 5 | **Revisión legal y fiscal**: aviso de privacidad (responsable seudónimo), términos de la reserva sin BORRADOR, preventa en California, depósitos en USD desde México | G3, G5 | F + asesor | externo |
| 6 | **Cuenta live de Stripe** activada (identidad, banco, datos fiscales), producto y Payment Link live con la misma configuración | G6 | F | 30–60 min + revisión de Stripe |
| 7 | **Aprobación A5** por escrito, `deploy/reservation.config.json` con el enlace live, build con `--enable-reservation` y **sitio público** | G2, G6 | F + C | 15 min |
| 8 | **Prueba de humo en producción**: un pago real tuyo de US$5 → recibo → reembolso → conciliación (tu correo en `known.txt`) | G7 | F | 15 min |
| 9 | **Meta Ads**: revisión de arte y anuncios (A6), cuenta publicitaria y aprobación de gasto ≤ $600 MXN (A3) | G8 | F | 30 min |

Los puntos 1 a 4 dependen solo de ti y suman alrededor de 1 hora. El 5 es la ruta crítica, porque depende de un tercero. **GO** cuando G1–G8 estén en `done: true` con fecha y evidencia.

## 11. Archivos modificados o creados (D-038; actualización del 2026-12-18: `campaign.json` → `launch_gate.progress`, `build_campaign.py` muestra el avance y nuevas capturas `reverificacion-checkout-*.png`)
- `apps/landing/app.js`: CTA, términos, reembolso, guardas de enlaces, QA y enlace tras el registro.
- `apps/landing/index.html`: elementos `res-qa`, `res-t6` y `ok-res`.
- `apps/landing/styles.css`: estilos de la página de gracias.
- `apps/landing/gracias.html` y `gracias.js`: **nuevos**.
- `tools/deploy/build_netlify.py`: `--qa`, `reservationQa` / `reservationLive` y CSP de gracias.
- `deploy/reservation.qa.json`: **nuevo**; solo la URL pública del enlace test.
- `tools/reservations/stripe_ledger.py`: `embudo_live` y CPA.
- `tools/review/verify_qa_build.js`: **nuevo**.
- Pruebas: `tests/landing/live.test.js`, `tests/python/test_build_netlify.py` y `tests/python/test_stripe_ledger.py`.
- Documentación: este archivo, `docs/FUNNEL_MEASUREMENT.md`, `DECISIONS.md` (D-038) y los documentos de estado.
