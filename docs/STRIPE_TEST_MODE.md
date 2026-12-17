# Reserva de US$5 con Stripe en MODO TEST (D-028)

> **Estado:** cobros reales **DESHABILITADOS**. Este documento cubre solo el modo test, que no mueve dinero.
> Para activar cobros reales hacen falta: aprobación **A5**, revisión legal y fiscal, términos bilingües aprobados (`docs/RESERVATION_TERMS.md`, hoy BORRADOR), política de reembolso y esta prueba superada.

## 1. Principio: confirma el procesador, no la URL
- Una reserva cuenta solo si el procesador emite un evento `checkout.session.completed` con `payment_status=paid`. En la prueba local además va firmado con `Stripe-Signature`.
- Un `?reserva=ok` o `?session_id=…` en la URL **no confirma nada**:
  - en modo `test` local, la landing consulta `/api/reservation/status`;
  - en la landing publicada (estática, sin servidor), muestra «esta página no confirma pagos; tu recibo de Stripe es la confirmación».
- Se rechazan los eventos con `livemode: true`, la firma inválida o vencida (más de 300 s) y el `event.id` repetido (idempotencia).
- **Hogar** = hash del correo del pagador. Un segundo pago del mismo hogar es **duplicado**: no suma hogares y debe reembolsarse.
- Las reservas **no son ingreso**: `ingreso_reconocido_usd` = 0 (D-031).

## 2. Evidencia local (HECHO, 2026-12-17, sin red ni cuenta de Stripe)
Comando: `python3 tools/reservations/evidence_test_mode.py`. Resultado: **10/10 flujos**, en `docs/evidence/stripe-test/flujos.json`.

| Flujo | Resultado esperado y obtenido |
|---|---|
| Pago exitoso (tarjeta simulada 4242) | `paid`; cuenta 1 hogar |
| Pago rechazado (tarjeta simulada 0002) | `failed`; 0 hogares |
| Cancelado en el checkout | `cancelled`; 0 hogares |
| Segundo pago del mismo hogar | `duplicate`; sigue siendo 1 hogar |
| Reembolso | 200 y estado `refunded`; el hogar deja de contar |
| Segundo reembolso | 404 (no se reembolsa dos veces) |
| URL falsificada (`session_id` inexistente) | No confirma |
| Webhook con firma inválida | 400 |
| Evento `livemode` | 400 (cobros reales deshabilitados) |

E2E en el navegador: `tests/landing/testmode.test.js`. Capturas en `docs/evidence/stripe-test/`.

## 3. Prueba con Stripe real en modo test (la hace el fundador; unos 30 min, $0)
1. Crea una cuenta en stripe.com y **deja activado «Test mode»**. No actives la cuenta para cobros reales.
2. Crea un producto «Reserva Familia Fundadora · Founding Family deposit» de **US$5** y un **Payment Link** en modo test.
3. Prueba en el Payment Link:
   - pago exitoso con la tarjeta de prueba `4242 4242 4242 4242` (cualquier fecha futura y CVC);
   - rechazo con `4000 0000 0000 0002`;
   - cancelación: cierra o regresa desde el checkout;
   - duplicado: paga dos veces con el mismo correo de prueba;
   - reembolso: en el panel, Payments → el pago → Refund.
   Las tarjetas de prueba de Stripe están en su documentación (VERIFICAR).
4. Exporta los eventos de esas pruebas como lista JSON (panel de Developers → Events, o Stripe CLI) a `private/stripe_events.json`. Esa carpeta está ignorada por git y nunca se sube.
5. Concilia: `python3 tools/reservations/stripe_ledger.py private/stripe_events.json`. Debe mostrar 1 hogar, 1 duplicado, 1 fallido, 1 cancelado o vencido y los reembolsos, sin imprimir correos.
6. Me dices el resultado. **No** me mandes claves (`sk_test_…`) ni el contenido de los eventos por chat.

**Claves:**
- nunca van al repositorio ni a `deploy/site.config.json`; `build_netlify.py` rechaza claves de pago;
- si en el futuro se usa un webhook real, el secreto `whsec_…` va en variables de entorno del hosting.

## 4. Antes de cobrar en real (A5)
- [ ] Prueba del §3 conciliada sin discrepancias.
- [ ] Revisión legal: preventa reembolsable de una app no disponible, términos ES/EN y política de reembolso (120 días o antes si se cancela el proyecto).
- [ ] Revisión fiscal en México (contador): cómo se registra un anticipo reembolsable.
- [ ] Textos de la landing: dejar de decir «no cobramos nada en esta etapa» y actualizar la prueba de honestidad.
- [ ] Aprobación escrita del fundador (A5) y registro en DECISIONS.md.
