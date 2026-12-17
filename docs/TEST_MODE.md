# Modo prueba: formulario y reserva (local)

**Estado:** listo para que lo pruebes en tu Mac. **No hay nada publicado ni cobros reales.** El repositorio sigue en modo `demo` (`apps/landing/config.js`).

## 1. Levantar el modo prueba (sin cuentas externas)

```bash
python3 tools/test_server/server.py          # → http://127.0.0.1:8787/?lang=es&msg=roots   (añade &offer=single|bundle3|subopt)
```

Qué cambia respecto al modo demo:

- Aparece una banda oscura con «MODO PRUEBA LOCAL».
- El formulario **sí envía** los datos, pero solo al servidor local (`/api/lead`), y este solo acepta correos de dominios de prueba: `@example.com`, `@example.org`, `@example.net`, `*.test`. Un correo real recibe un error, a propósito, para que no se guarden datos reales por accidente.
- El servidor imprime en la consola el enlace de confirmación. Así se simula el doble opt-in: en producción, ese enlace llegaría por correo.
- Aparece la sección **Reserva de Familia Fundadora**, con los términos, una casilla obligatoria y el botón «Probar reserva · US$5 (simulación, sin cobro)». El botón lleva a un **checkout simulado** que no pide tarjeta y permite simular un pago exitoso o una cancelación.

Los datos de prueba se guardan en `private/` (carpeta ignorada por git):

- `test_leads.jsonl`: correo, interés, mundos elegidos (máx. 3), preferencia de pago, mensaje, oferta, UTM, idioma, versión del aviso de privacidad, fecha y estado de confirmación;
- `test_reservations.jsonl`: monto, estado, idioma, mensaje y oferta, **sin correo**.

El resumen (`/api/test-summary`) agrega leads por mensaje y por oferta, preferencias de pago y selecciones por mundo.

Endpoints para probar a mano (por ejemplo, con curl):

| Acción | Petición |
|---|---|
| Resumen sin correos | `GET /api/test-summary` |
| Borrar un registro (derecho de supresión) | `POST /api/lead/delete` con `{"email": "..."}` |
| Reembolso simulado | `POST /api/reservation/refund` con `{"id": "res_..."}` |

Controles del servidor:

- solo escucha en 127.0.0.1;
- lista blanca de campos, de modo que cualquier campo extra (por ejemplo `child_name`) se rechaza;
- consentimiento obligatorio;
- cuerpos de 2 KB como máximo;
- 30 POST por minuto por IP;
- los registros duplicados no se repiten;
- no guarda en los logs los cuerpos de las peticiones ni los correos.

## 2. (Opcional) Reserva con Stripe en MODO TEST

Requiere que **tú** crees una cuenta de Stripe. Crear la cuenta es gratis, pero es una cuenta externa a tu nombre y es decisión tuya (A5).

1. En el panel de Stripe, activa *Test mode* y crea un producto: «Reserva de Familia Fundadora (beta)», US$5, pago único.
2. Crea un *Payment Link*.
   - Después del pago, configúralo para que redirija a `http://127.0.0.1:8787/?reserva=ok#reserva`.
   - Si el panel no deja redirigir a 127.0.0.1, prueba sin redirección.
3. Levanta el servidor con el enlace:
   ```bash
   python3 tools/test_server/server.py --reservation-url https://buy.stripe.com/test_XXXX
   ```
   El servidor **rechaza** cualquier enlace que no empiece con `https://buy.stripe.com/test_`, para que no se pueda usar uno real por error.
4. Paga con la tarjeta de prueba que indica la documentación de Stripe y luego reembolsa desde el panel en modo test.
5. Lo que debes comprobar:
   - que la descripción del recibo diga «Reserva reembolsable»;
   - que el reembolso funcione;
   - las comisiones mostradas, y anotarlas en FINOPS.md.

Así no hace falta ninguna clave secreta en el repositorio: un Payment Link es una URL pública.

## 3. Qué falta para «live» (no implementado a propósito)

- **A1:** hosting y dominio.
- **A2:** un proveedor real para el formulario, con su política de datos revisada; el aviso de privacidad final, con el nombre del responsable y un correo de contacto; y el doble opt-in real por correo.
- **A5:** un Payment Link de Stripe en modo live, el alta fiscal y la cuenta bancaria. También hay que revisar los términos de Stripe para preventas reembolsables.
- **Textos:** con la reserva activa, la landing debe dejar de decir «No cobramos nada en esta etapa» y explicar la reserva opcional. También habrá que actualizar el test de honestidad (`tests/landing/landing.test.js`), que hoy exige ese texto.
- **Actualización (D-017):** el modo `live` ya existe, pero solo para el formulario (Netlify Forms). Lo genera `tools/deploy/build_netlify.py` en `dist/` y lleva la reserva desactivada (`reservationUrl: null`). Ver `docs/LAUNCH_GUIDE.md`.
