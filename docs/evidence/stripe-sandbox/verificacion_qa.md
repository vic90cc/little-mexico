# Verificación de la versión de QA (Stripe sandbox) y de la página de gracias

Fecha: 2026-12-18 · `dist/netlify-qa` y `dist/netlify` · servidor local que imita un sitio PRIVADO de Netlify.
La navegación a Stripe se **intercepta**: esta verificación comprueba el enlace y los parámetros, no la página de Stripe ni pagos.

**Resultado: 105/105 comprobaciones OK**

| Comprobación | Resultado |
|---|---|
| build QA: Payment Link de modo TEST y bandera reservationQa | ✅ |
| build QA: sin enlaces live ni reservationLive | ✅ |
| build QA: formulario separado beta-padres-qa | ✅ |
| build QA: banner «QA PRIVADA», robots Disallow / y X-Robots-Tag | ✅ |
| builds QA y pública: sin claves de Stripe (sk_/rk_/pk_/whsec_) | ✅ |
| builds QA y pública: sin rastreadores (gtag, GTM, fbq, píxel de Meta, analytics) | ✅ |
| build PÚBLICA: checkout apagado (reservationUrl null) | ✅ |
| QA es/movil: sin desbordamiento horizontal | ✅ |
| QA es/movil: reserva visible con aviso de sandbox | ✅ |
| QA es/movil: CTA aprobado | ✅ |
| QA es/movil: CTA táctil ≥ 44 px de alto | ✅ |
| QA es/movil: precio US$5 visible y sin cobro recurrente | ✅ |
| QA es/movil: «en desarrollo» y sin fecha de lanzamiento | ✅ |
| QA es/movil: qué recibe, reembolso total, procedimiento y correo | ✅ |
| QA es/movil: solo adultos (18+) | ✅ |
| QA es/movil: sin aceptar 18+ y términos no se va a Stripe | ✅ |
| QA es/movil: redirige al Payment Link TEST con client_reference_id <anuncio>__<idioma> | ✅ |
| QA es/movil: 0 solicitudes externas (fuera de Stripe) y 0 errores JS | ✅ |
| QA es/escritorio: sin desbordamiento horizontal | ✅ |
| QA es/escritorio: reserva visible con aviso de sandbox | ✅ |
| QA es/escritorio: CTA aprobado | ✅ |
| QA es/escritorio: CTA táctil ≥ 44 px de alto | ✅ |
| QA es/escritorio: precio US$5 visible y sin cobro recurrente | ✅ |
| QA es/escritorio: «en desarrollo» y sin fecha de lanzamiento | ✅ |
| QA es/escritorio: qué recibe, reembolso total, procedimiento y correo | ✅ |
| QA es/escritorio: solo adultos (18+) | ✅ |
| QA es/escritorio: sin aceptar 18+ y términos no se va a Stripe | ✅ |
| QA es/escritorio: redirige al Payment Link TEST con client_reference_id <anuncio>__<idioma> | ✅ |
| QA es/escritorio: 0 solicitudes externas (fuera de Stripe) y 0 errores JS | ✅ |
| QA en/movil: sin desbordamiento horizontal | ✅ |
| QA en/movil: reserva visible con aviso de sandbox | ✅ |
| QA en/movil: CTA aprobado | ✅ |
| QA en/movil: CTA táctil ≥ 44 px de alto | ✅ |
| QA en/movil: precio US$5 visible y sin cobro recurrente | ✅ |
| QA en/movil: «en desarrollo» y sin fecha de lanzamiento | ✅ |
| QA en/movil: qué recibe, reembolso total, procedimiento y correo | ✅ |
| QA en/movil: solo adultos (18+) | ✅ |
| QA en/movil: sin aceptar 18+ y términos no se va a Stripe | ✅ |
| QA en/movil: redirige al Payment Link TEST con client_reference_id <anuncio>__<idioma> | ✅ |
| QA en/movil: 0 solicitudes externas (fuera de Stripe) y 0 errores JS | ✅ |
| QA en/escritorio: sin desbordamiento horizontal | ✅ |
| QA en/escritorio: reserva visible con aviso de sandbox | ✅ |
| QA en/escritorio: CTA aprobado | ✅ |
| QA en/escritorio: CTA táctil ≥ 44 px de alto | ✅ |
| QA en/escritorio: precio US$5 visible y sin cobro recurrente | ✅ |
| QA en/escritorio: «en desarrollo» y sin fecha de lanzamiento | ✅ |
| QA en/escritorio: qué recibe, reembolso total, procedimiento y correo | ✅ |
| QA en/escritorio: solo adultos (18+) | ✅ |
| QA en/escritorio: sin aceptar 18+ y términos no se va a Stripe | ✅ |
| QA en/escritorio: redirige al Payment Link TEST con client_reference_id <anuncio>__<idioma> | ✅ |
| QA en/escritorio: 0 solicitudes externas (fuera de Stripe) y 0 errores JS | ✅ |
| QA es: registro llega como form-name beta-padres-qa con consentimiento | ✅ |
| QA es: el registro no lleva campos de menores | ✅ |
| QA es: tras registrarse se ofrece la reserva opcional | ✅ |
| QA en: registro llega como form-name beta-padres-qa con consentimiento | ✅ |
| QA en: el registro no lleva campos de menores | ✅ |
| QA en: tras registrarse se ofrece la reserva opcional | ✅ |
| gracias QA es/movil: idioma según el navegador | ✅ |
| gracias QA es/movil: no confirma pagos (el recibo de Stripe sí) | ✅ |
| gracias QA es/movil: etapa de desarrollo, reembolso y correo | ✅ |
| gracias QA es/movil: enlace de regreso a la landing | ✅ |
| gracias QA es/movil: banner de sandbox visible | ✅ |
| gracias QA es/movil: sin desbordamiento, 0 externas, 0 errores, 0 recursos rotos | ✅ |
| gracias QA es/escritorio: idioma según el navegador | ✅ |
| gracias QA es/escritorio: no confirma pagos (el recibo de Stripe sí) | ✅ |
| gracias QA es/escritorio: etapa de desarrollo, reembolso y correo | ✅ |
| gracias QA es/escritorio: enlace de regreso a la landing | ✅ |
| gracias QA es/escritorio: banner de sandbox visible | ✅ |
| gracias QA es/escritorio: sin desbordamiento, 0 externas, 0 errores, 0 recursos rotos | ✅ |
| gracias QA en/movil: idioma según el navegador | ✅ |
| gracias QA en/movil: no confirma pagos (el recibo de Stripe sí) | ✅ |
| gracias QA en/movil: etapa de desarrollo, reembolso y correo | ✅ |
| gracias QA en/movil: enlace de regreso a la landing | ✅ |
| gracias QA en/movil: banner de sandbox visible | ✅ |
| gracias QA en/movil: sin desbordamiento, 0 externas, 0 errores, 0 recursos rotos | ✅ |
| gracias QA en/escritorio: idioma según el navegador | ✅ |
| gracias QA en/escritorio: no confirma pagos (el recibo de Stripe sí) | ✅ |
| gracias QA en/escritorio: etapa de desarrollo, reembolso y correo | ✅ |
| gracias QA en/escritorio: enlace de regreso a la landing | ✅ |
| gracias QA en/escritorio: banner de sandbox visible | ✅ |
| gracias QA en/escritorio: sin desbordamiento, 0 externas, 0 errores, 0 recursos rotos | ✅ |
| gracias pública es/movil: idioma según el navegador | ✅ |
| gracias pública es/movil: no confirma pagos (el recibo de Stripe sí) | ✅ |
| gracias pública es/movil: etapa de desarrollo, reembolso y correo | ✅ |
| gracias pública es/movil: enlace de regreso a la landing | ✅ |
| gracias pública es/movil: banner de sandbox oculto | ✅ |
| gracias pública es/movil: sin desbordamiento, 0 externas, 0 errores, 0 recursos rotos | ✅ |
| gracias pública es/escritorio: idioma según el navegador | ✅ |
| gracias pública es/escritorio: no confirma pagos (el recibo de Stripe sí) | ✅ |
| gracias pública es/escritorio: etapa de desarrollo, reembolso y correo | ✅ |
| gracias pública es/escritorio: enlace de regreso a la landing | ✅ |
| gracias pública es/escritorio: banner de sandbox oculto | ✅ |
| gracias pública es/escritorio: sin desbordamiento, 0 externas, 0 errores, 0 recursos rotos | ✅ |
| gracias pública en/movil: idioma según el navegador | ✅ |
| gracias pública en/movil: no confirma pagos (el recibo de Stripe sí) | ✅ |
| gracias pública en/movil: etapa de desarrollo, reembolso y correo | ✅ |
| gracias pública en/movil: enlace de regreso a la landing | ✅ |
| gracias pública en/movil: banner de sandbox oculto | ✅ |
| gracias pública en/movil: sin desbordamiento, 0 externas, 0 errores, 0 recursos rotos | ✅ |
| gracias pública en/escritorio: idioma según el navegador | ✅ |
| gracias pública en/escritorio: no confirma pagos (el recibo de Stripe sí) | ✅ |
| gracias pública en/escritorio: etapa de desarrollo, reembolso y correo | ✅ |
| gracias pública en/escritorio: enlace de regreso a la landing | ✅ |
| gracias pública en/escritorio: banner de sandbox oculto | ✅ |
| gracias pública en/escritorio: sin desbordamiento, 0 externas, 0 errores, 0 recursos rotos | ✅ |
