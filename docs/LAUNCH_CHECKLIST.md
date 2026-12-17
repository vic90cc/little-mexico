# Checklist de lanzamiento: validación comercial LA (fase 0)

> Objetivo: estar listos para conseguir los **primeros 5 hogares** que paguen o reserven. **Nada se publica, gasta ni cobra sin tu aprobación.**
> **Leyenda:** ✅ listo (lo hizo Claude) · 👤 lo haces tú · ⛔ bloqueado hasta aprobar.

## A. Antes de publicar la landing
- [x] ✅ Landing optimizada para móvil (D-029): propuesta, beneficios, actividades y CTA primero. Aviso «en desarrollo» siempre visible.
- [x] ✅ Arte final integrado (Art Packs 1.0–4.1), versiones web ligeras.
- [x] ✅ Auditoría automática de privacidad, accesibilidad, seguridad y transparencia (`docs/review/AUDITORIA_PRELAUNCH.md`).
- [x] ✅ Sitio publicable con Netlify Forms, probado localmente (`tools/deploy/build_netlify.py`).
- [ ] 👤 **A8:** búsqueda de marca «Little México» (USPTO, IMPI, tiendas, redes).
- [ ] 👤 **A2:** mandar 3 datos: responsable, correo de contacto y el subdominio deseado (`<nombre>.netlify.app`).
- [ ] ✅ Con esos datos, Claude genera la carpeta `dist/netlify/` y te la envía.
- [ ] 👤 **A1:** crear la cuenta de Netlify, arrastrar la carpeta a Netlify Drop y activar la detección de formularios y los avisos por correo (`docs/LAUNCH_GUIDE.md` §3).
- [ ] 👤 Prueba final con tu propio correo en ES y EN, luego borrar esos envíos (`LAUNCH_GUIDE.md` §5).
- [ ] 👤 Revisar 5 minutos con VoiceOver o TalkBack en tu teléfono.

## B. Antes de pagar anuncios
- [x] ✅ Experimento LA14: 3 ángulos, 6 anuncios con versiones ES, EN y bilingüe, 3 Reels y 14 días orgánicos (`business/campaigns/la-14d/`).
- [x] ✅ Reglas de paro, regla de ganador y decisión GO, PIVOT, STOP o INCONCLUSO (`PLAN.md` §6–7, VALIDATION_PLAN §4).
- [ ] ✅ Sustituir `{DOMINIO}` en `campaign.json` con la URL publicada y volver a generar `urls.csv`.
- [ ] 👤 **A6:** revisión cultural y de derechos del arte de los anuncios.
- [ ] 👤 **A3:** cuenta de Meta Ads y método de pago. Aprobar ≤ $600 MXN con IVA. Configurar con `ads_manager_setup.csv` y la opción de idiomas.
- [ ] 👤 Verificar en Ads Manager las categorías de padres, la opción multi-idioma, el IVA de la cuenta y la etiqueta de contenido IA.

## C. Reserva de US$5 (después de que haya registros)
- [x] ✅ Flujo en modo test con confirmación del procesador: éxito, rechazo, cancelación, duplicado y reembolso (`docs/STRIPE_TEST_MODE.md`, `docs/evidence/stripe-test/`).
- [x] ✅ Términos y política de reembolso bilingües, en **borrador** (`docs/RESERVATION_TERMS.md`).
- [ ] 👤 Prueba con Stripe real en **modo test** (`STRIPE_TEST_MODE.md` §3, unos 30 min).
- [ ] 👤 Revisión legal y fiscal de la preventa reembolsable.
- [ ] ⛔ **A5:** aprobación expresa para cobros reales. Hasta entonces el sitio publicable rechaza cualquier enlace de pago.

## D. Durante y después de los 14 días
- [ ] 👤 Revisión diaria de las reglas de paro (días 3–9) y del formulario.
- [ ] 👤 Pasar totales sin correos a `business/analytics/experiment_metrics.csv`. Las reservas salen del registro de Stripe (`stripe_ledger.py`), nunca de la landing.
- [ ] ✅ El día 14, Claude corre `analyze.py`: nivel de evidencia, CAC por hogar, reembolsos y la decisión **GO_VERTICAL_SLICE / PIVOT / STOP_O_PAUSA / INCONCLUSO**.
- **Recordatorio:** 5 hogares verificados permiten **considerar** un vertical slice, no los 13 mundos.
