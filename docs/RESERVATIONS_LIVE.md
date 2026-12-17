# Despliegue mínimo para aceptar reservas reales (D-036)

> **Estado: DISEÑADO e implementado APAGADO.** No se cobra nada hasta que el fundador apruebe **A5** por escrito, haya **revisión legal y fiscal** y los términos bilingües dejen de ser BORRADOR (`docs/RESERVATION_TERMS.md`).
> Sin backend, sin base de datos, sin claves en el sitio. Costo fijo: $0. Stripe cobra comisión por pago (VERIFICAR la tarifa vigente; tampoco se sabe si devuelve la comisión al reembolsar).

## 1. Arquitectura (la más simple que confirma por el procesador)
```
Anuncio (utm_content=LA14-A-reel)
  → landing en Netlify (estática): formulario de beta (Netlify Forms) + sección «Reserva» (solo si la build lleva --enable-reservation)
  → botón → Payment Link de Stripe:  https://buy.stripe.com/…?client_reference_id=LA14-A-reel__en
  → Stripe cobra US$5 y envía el RECIBO por correo  ← esta es la confirmación para la familia
  → Stripe redirige a https://<sitio>/?reserva=return&session_id={CHECKOUT_SESSION_ID}
       la landing solo dice «esta página no confirma pagos; tu recibo de Stripe es la confirmación»
  → cada semana el fundador exporta los eventos de Stripe (§3) → private/stripe/AAAA-MM-DD.json
  → python3 tools/reservations/stripe_ledger.py private/stripe/*.json --allow-live --known private/known.txt --spend-usd <gasto>
       → hogares independientes verificados, duplicados, reembolsos, por anuncio y por idioma, fechas límite
```
**Por qué sin webhook:** un webhook necesita un servicio que guarde estado (función + almacenamiento), con más superficie de seguridad y más mantenimiento. Con menos de unas decenas de reservas, la conciliación semanal de eventos del procesador da la misma verdad, con menos piezas. Se añade un webhook (Netlify Function + secreto en variables de entorno) solo si el volumen lo justifica.

## 2. Requisitos y cómo se cumplen
| Requisito | Cómo |
|---|---|
| **Confirmación del procesador** | Solo cuentan `checkout.session.completed` con `payment_status=paid` exportados de Stripe. La URL de regreso nunca confirma nada (prueba E2E en `live.test.js`) |
| **Conciliación** | `stripe_ledger.py` es idempotente por `event.id`: las exportaciones solapadas no duplican conteos |
| **Atribución** | `client_reference_id = <utm_content>__<idioma>`, que arma la landing (solo `[A-Za-z0-9_-]`). Resultado: `por_anuncio`, `por_anuncio_independientes` y `por_idioma` |
| **Deduplicación** | Hogar = hash del correo del pagador. Un segundo pago del mismo hogar es `duplicado`: no suma y se reembolsa |
| **Conocidos y pruebas** | `private/known.txt` (fuera de git) lista correos o hashes de familia, amistades y el propio fundador → `conocido`. Eventos de modo test → `prueba`. Eventos del servidor local → `simulacion_local`. Ninguno cuenta para el gate |
| **Reembolsos** | Desde el panel de Stripe (Payments → Refund). `charge.refunded` lo marca `reembolsado` y sale del conteo |
| **Fecha límite** | `refund_deadline_days` de `catalog.json` (120). El libro avisa `por_vencer_14_dias` y `vencidas_sin_reembolso`. Si no hay beta en el plazo, se reembolsa todo |
| **Sin datos infantiles** | Stripe pide solo datos del adulto que paga. El Payment Link **no** debe tener campos personalizados. El libro nunca imprime correos |
| **Sin claves en el sitio** | El sitio solo lleva la URL pública del Payment Link. `build_netlify.py` rechaza claves y Payment Links de test fuera de `--preview` |
| **Ingreso** | Las reservas son depósitos reembolsables: `ingreso_reconocido_usd` = 0 |

## 3. Exportar eventos de Stripe (cada semana, unos 10 min)
Stripe conserva los eventos consultables por API unos **30 días** (VERIFICAR); por eso la exportación es semanal y los archivos se guardan en `private/stripe/`.
1. En Stripe → Developers → API keys, crea una **clave restringida** de solo lectura sobre *Events* (`rk_test_…` en modo test, `rk_live_…` en live). Nunca uses la clave secreta completa.
2. En la Terminal de tu Mac, dentro de la carpeta del repo:
   ```bash
   mkdir -p private/stripe
   read -s STRIPE_KEY        # pega la clave restringida; no se muestra ni queda en el historial
   curl -sG https://api.stripe.com/v1/events -u "$STRIPE_KEY:" -d limit=100 > "private/stripe/$(date +%F).json"
   unset STRIPE_KEY
   python3 tools/reservations/stripe_ledger.py private/stripe/*.json --known private/known.txt
   ```
   (Para eventos live, añade `--allow-live`.) Si hay más de 100 eventos en la semana, exporta más seguido.
3. **No me mandes** la clave ni el archivo de eventos. Mándame solo el resumen que imprime el libro: no contiene correos.

## 4. Pasos para encender (solo después de A5)
1. Revisión legal (preventa reembolsable de una app no disponible; términos ES/EN; política de reembolso) y fiscal en México (contador). Guardar las fechas.
2. Términos finales en `docs/RESERVATION_TERMS.md`, sin BORRADOR.
3. En Stripe (modo live): producto «Reserva Familia Fundadora · Founding Family deposit», US$5. Payment Link:
   - sin campos personalizados y sin pedir teléfono ni dirección;
   - tras el pago: redirigir a `https://<sitio>/?reserva=return&session_id={CHECKOUT_SESSION_ID}` (VERIFICAR el nombre exacto de la opción);
   - recibos por correo activados.
4. Crea `deploy/reservation.config.json` a partir de `deploy/reservation.config.example.json`: el Payment Link y las fechas de A5, revisión legal y revisión fiscal.
5. `python3 tools/deploy/build_netlify.py --enable-reservation`. La build se niega si falta algo.
6. Publica la carpeta nueva en Netlify (mismo sitio).
7. **Prueba de humo (G7):** desde un anuncio de prueba (o una URL con UTM), regístrate, reserva con tu tarjeta real, reembolsa desde el panel y concilia. Tu correo va en `private/known.txt`, así que no cuenta. Cuesta solo la comisión que Stripe no devuelva (VERIFICAR).
8. Marca G2–G7 en `campaign.json` → `launch_gate` con fecha y evidencia. `build_campaign.py --gate` debe decir «COMPUERTA ABIERTA».

## 5. Apagar
Vuelve a generar sin `--enable-reservation` y publica: la reserva desaparece. En Stripe, desactiva el Payment Link. Las reservas vigentes siguen siendo reembolsables.
