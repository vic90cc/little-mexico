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

## 2. Reserva reembolsable «Familia Fundadora» (US$5): cobros reales DESHABILITADOS (D-028)
- **Catálogo:** `reservation.enabled: false`, `test_mode_only: true`. `build_netlify.py` **se niega** a generar el sitio si `enabled=true` o si la configuración trae claves de pago.
- **Principio:** la confirmación viene del **procesador** mediante un evento firmado. Un `?reserva=ok` en la URL no confirma nada: la landing muestra «pendiente» o «esta página no confirma pagos».
- **Implementado y probado (local, sin red):**
  - `tools/reservations/stripe_ledger.py`:
    - verifica `Stripe-Signature` (HMAC-SHA256, 300 s), es idempotente por `event.id` y rechaza `livemode`;
    - deduplica hogares por hash del correo;
    - estados: pagado, fallido, cancelado o vencido, duplicado y reembolsado;
  - el servidor de prueba emite eventos firmados al webhook `/api/stripe/webhook`; la landing consulta `/api/reservation/status`;
  - **evidencia:** `docs/evidence/stripe-test/flujos.json` (10/10) y capturas del checkout, la reserva confirmada y la duplicada.
- **Pendiente del fundador:**
  - correr el mismo flujo con **Stripe real en modo test** (`docs/STRIPE_TEST_MODE.md` §3);
  - revisión legal y fiscal;
  - aprobar los términos bilingües (`docs/RESERVATION_TERMS.md`, BORRADOR);
  - aprobación A5.

## 3. Embudo completo (experimento LA14)
Anuncio → landing con `?msg=…&offer=single&utm_*` → formulario → «gracias» → [A5, inactiva] reserva → [pendiente] correo solo con consentimiento → gate GO.

**Detalle:** `business/campaigns/la-14d/PLAN.md` §8.
