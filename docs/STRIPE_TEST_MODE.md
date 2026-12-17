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

## 3. Prueba REAL con Stripe en modo test (la hace el fundador; unos 40 min, $0)
**Distinción:** la §2 es una **simulación local** (eventos con `x_source: local_simulation`, sin Stripe). Esta prueba usa **Stripe de verdad en modo test**: el libro la etiqueta `stripe_test`. Ninguna de las dos cuenta para el gate.

1. Crea la cuenta en stripe.com. Deja activado **Test mode** y **no** actives cobros reales.
2. **Products → Add product:** «Reserva Familia Fundadora · Founding Family deposit», precio único **US$5**.
3. **Payment Links → New**, con ese producto:
   - sin campos personalizados (no pidas teléfono, dirección ni nada sobre niños);
   - en «After payment», redirige a tu sitio publicado: `https://<tu-sitio>/?reserva=return&session_id={CHECKOUT_SESSION_ID}` (VERIFICAR el nombre de la opción). Si aún no publicas, usa la página de confirmación de Stripe;
   - copia el enlace (empieza con `https://buy.stripe.com/test_`).
4. Abre el enlace agregando `?client_reference_id=LA14-A-reel__en` y haz estas 5 pruebas con un correo de prueba tuyo (por ejemplo, tu correo con `+prueba`):
   | # | Prueba | Cómo | Resultado esperado en el libro |
   |---|---|---|---|
   | 1 | Pago exitoso | tarjeta `4242 4242 4242 4242`, cualquier fecha futura y CVC | 1 hogar, `por_anuncio` LA14-A-reel, `por_idioma` en |
   | 2 | Rechazo | tarjeta `4000 0000 0000 0002` | sin hogar nuevo |
   | 3 | Cancelación | abre el enlace y cierra sin pagar | nada, o `cancelado` cuando la sesión vence |
   | 4 | Duplicado | paga otra vez con **el mismo** correo | `duplicado`: 1 |
   | 5 | Reembolso | Stripe → Payments → el pago de la prueba 4 → Refund | `reembolsado`: 1 |
   Las tarjetas de prueba están en la documentación de Stripe (VERIFICAR que sigan vigentes).
5. Exporta los eventos y concilia (`docs/RESERVATIONS_LIVE.md` §3, con la clave restringida `rk_test_…`):
   `python3 tools/reservations/stripe_ledger.py private/stripe/*.json`
6. Mándame **solo el resumen** que imprime (no tiene correos). Comparo con la tabla y marco G4 en `campaign.json`.

**Claves:**
- nunca van al repositorio ni a `deploy/site.config.json`; `build_netlify.py` rechaza claves de pago;
- si en el futuro se usa un webhook real, el secreto `whsec_…` va en variables de entorno del hosting.

## 4. Antes de cobrar en real (A5)
- [ ] Prueba del §3 conciliada sin discrepancias.
- [ ] Revisión legal: preventa reembolsable de una app no disponible, términos ES/EN y política de reembolso (120 días o antes si se cancela el proyecto).
- [ ] Revisión fiscal en México (contador): cómo se registra un anticipo reembolsable.
- [ ] Textos de la landing: dejar de decir «no cobramos nada en esta etapa» y actualizar la prueba de honestidad.
- [ ] Aprobación escrita del fundador (A5) y registro en DECISIONS.md.
