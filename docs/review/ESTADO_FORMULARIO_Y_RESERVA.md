# Estado del formulario y de la reserva reembolsable

> 2026-12-17 · Little México (nombre de trabajo) · Fase 0, validación comercial. **Nada está publicado ni cobra.**

## 1. Formulario de la beta para padres
| Modo | Dónde vive | Qué hace | Estado |
|---|---|---|---|
| `demo` | `apps/landing/config.js`: el que está en el repo y en este ZIP | Valida el formulario y muestra «gracias» **sin enviar nada** | ✅ El que abre `index.html` |
| `test` | `tools/test_server/server.py` (solo local, 127.0.0.1) | Guarda los envíos en `private/` (ignorado por git), simula la confirmación por correo y muestra la reserva **simulada** | ✅ Probado (pytest + E2E) |
| `live` | `tools/deploy/build_netlify.py` → `dist/netlify/` (no versionado) | Envía a **Netlify Forms**, con trampa anti-spam, aviso con responsable, cabeceras de seguridad y sin reserva | ✅ Implementado y probado contra un servidor local que imita a Netlify. ⛔ **No publicado:** faltan A1 y A2 y los 3 datos del responsable |

**Campos (solo de adultos):**
- `email`, `interest` (raíces / español / ambos), `worlds` (máximo 3) y `pay_pref` (singles / bundle / subscription / unsure);
- casillas `adult` (18+) y `privacy` (obligatorias); `news` opcional y desmarcada (en `live` no aparece hasta que exista el doble opt-in);
- atribución: `msg`, `offer`, `lang`, `utm_campaign` y `utm_content`.

**Lo que nunca pide:** nombre, edad ni datos del niño, teléfono ni ubicación.

**Lo que no se probó:**
- el Netlify real (detección del formulario y correo de notificación);
- DNS y HTTPS del dominio;
- el doble opt-in real.

## 2. Reserva reembolsable «Familia Fundadora» (US$5)
- **Catálogo:** `reservation.enabled: false`, `test_mode_only: true`, `refund_deadline_days: 120`.
- **Implementado:** el checkout y el reembolso **simulados** en modo `test` (sin cobro, sin procesador). Opcionalmente se puede usar un Payment Link de Stripe en **modo test** con una cuenta del fundador (docs/TEST_MODE.md §2). No se ha hecho.
- **No implementado (a propósito):** el cobro real. En `live`, `reservationUrl: null`.
- **Diseño y términos (borrador; requiere revisión legal):** business/VALIDATION_PLAN.md §5.
- **Para activarla hace falta:**
  1. aprobación **A5**;
  2. elegir procesador (propuesta: Stripe Payment Link);
  3. probarlo en modo test;
  4. revisar los términos de preventa reembolsable;
  5. alta fiscal en México (contador);
  6. cambiar los textos de la landing que hoy dicen «no cobramos nada en esta etapa», junto con su prueba de honestidad.

## 3. Embudo completo (experimento LA14)
Anuncio → landing con `?msg=…&offer=single&utm_*` → formulario → «gracias» → [A5, inactiva] reserva → [pendiente] correo solo con consentimiento → gate GO.

**Detalle:** `business/campaigns/la-14d/PLAN.md` §8.
