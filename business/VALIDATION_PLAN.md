# Plan de validación de 14 días

**Objetivo:** obtener una **señal de pago** de adultos ajenos al círculo familiar antes de construir el juego. Los clics, los registros y los «me gusta» **no** son validación.

Las tareas día a día, con responsable, minutos y gate, están en [BACKLOG.md](../BACKLOG.md).

## 0. Escalera de evidencia (Prelaunch Readiness, D-031)

| Nivel | Qué es | ¿Valida pago? | Fuente |
|---|---|---|---|
| 1. Interés | Impresiones, clics, CTR, comentarios | **No** | Meta |
| 2. Intención | Registros en la beta, mundos elegidos, `pay_pref` (individual / paquete) | **No**: es intención de compra declarada | Formulario |
| 3. Reserva verificada | Reserva de US$5 **confirmada por el procesador**: vigente, no reembolsada, un hogar por correo, sin familiares ni conocidos | **Sí, exploratoria**. Es un **depósito reembolsable, no un ingreso** | `tools/reservations/stripe_ledger.py` (eventos de Stripe) |
| 4. Compra | Compra real de un mundo o paquete en la tienda | Sí | Tiendas (después del GO) |

**Métricas que se reportan siempre:**
- hogares pagadores independientes (nivel 3 o 4);
- CAC por hogar (gasto en anuncios ÷ hogares);
- conversión clic → registro → reserva;
- tasa de reembolso;
- duplicados;
- intención por módulo (mundos elegidos) y por paquete (`pay_pref = bundle`).

`ingreso_reconocido_usd` es 0 mientras solo haya reservas.

## 1. Hipótesis

| ID | Hipótesis | Métrica | Umbral exploratorio |
|---|---|---|---|
| H1 | Adultos de LA con peques de 3 a 6 años hacen clic en un anuncio cultural | CTR | ≥ 0.8% (referencia propia; no es benchmark) |
| H2 | La landing convierte visitas en registros de adultos | visita→lead | ≥ 8% |
| H3 | Una de las dos propuestas (A raíces o B español) atrae más | CPL por variante | diferencia ≥ 30% *y* ≥ 15 leads por variante; si no se cumple, el resultado es inconcluso |
| H4 | Hay voluntad de pago | hogares independientes que pagan o reservan | ≥ 5 (gate GO) |
| H6 | Las familias prefieren pago único (individual o paquete) frente a suscripción | `pay_pref` del formulario | Direccional; sin umbral |
| H7 | Hay mundos que atraen más que otros | `worlds` seleccionados por lead | Direccional; alimenta WORLD_PRIORITIZATION |
| H5 | El CAC es compatible con el modelo | gasto ÷ hogares pagadores | ≤ US$20 en la validación (exploratorio; la meta a escala es < US$10) |

Con muestras pequeñas **no se reporta significancia estadística**.

## 2. Diseño del experimento

- **Tamaño realista:** T1 ≈ US$33. Con un CPC hipotético de US$0.30–1.00 se esperan unos 30–110 clics y pocas decenas de visitas. Los resultados serán **direccionales**. Por eso T1 prueba solo **2 creativos** (A1 y B1) en paralelo, y A2 y B2 quedan en reserva para T2.
- Si un creativo no recibe impresiones en 24 h (aprendizaje de la plataforma), se pasa a una prueba secuencial: A en los días 8–9 y B en los días 10–11.
- Misma landing y mismo catálogo; cada experimento cambia **una** variable con `?msg=` y `?offer=` (ver §2b).
- **México (control):** solo si sobran tramos y puede dar una comparación interpretable (techo de $500 MXN).
- **Exclusiones del conteo primario:** familia, amistades y personas que el fundador conoce. Se marcan en `attribution_notes`.

## 2b. Experimentos v2 (`business/experiments/experiments.json`)

| ID | Variable | URL | Qué se mide |
|---|---|---|---|
| EXP-A | Oferta: un mundo US$4.99 | `?offer=single` | leads, selección de mundos, pay_pref |
| EXP-B | Oferta: paquete familiar de 3 mundos US$12.99 | `?offer=bundle3` | igual + preferencia por paquete |
| EXP-C | Mensaje: identidad mexicana vs español | `?msg=roots` vs `?msg=spanish` | CPL por mensaje |
| EXP-D | Mensaje: valor educativo vs sin mensualidades | `?msg=edu` vs `?msg=nofee` | CPL por mensaje |
| EXP-E | Compra única vs suscripción opcional (US$5.99/mes, **solo pregunta**) | `?offer=subopt` | pay_pref; nunca se cobra |

T1 no alcanza para los cinco: se sugiere C en T1 (dos creativos) y A/B en T2. Los resultados por mensaje y oferta salen de `analyze.py` y del resumen del servidor de prueba.

## 3. Reglas de gasto (techos, no obligación de gastar)

| Tramo | Monto | Condición para liberarlo |
|---|---|---|
| T1 EUA = **LA14** (D-025) | $516 MXN + IVA ≈ $599 MXN, 3 ángulos × $172 | Aprobación explícita + checklist de `campaigns/la-14d/PLAN.md` §9 |
| T2 EUA | hasta $900 MXN | Después de T1, en la variante con mejor CPL **y** con al menos 1 señal de pago o reserva, 10 leads, o CTR ≥ 1 % con costo por correo ≤ $60 MXN (criterio de Muse, D-019) |
| MX | hasta $500 MXN | Solo con aprobación y si T1 dejó dudas interpretables |

**Para LA14 aplican las reglas adaptadas de `campaigns/la-14d/PLAN.md` §6.** Reglas generales para los tramos siguientes. **Pausa automática (manual por ahora):** detener un creativo si (a) el gasto llega al 90% del tramo, (b) se gastan $100 MXN sin clics en el enlace, (c) el CTR es < 0.5% después de 2,000 impresiones, (d) el CPC > US$1.50 después de $150 MXN gastados, o (e) recibe un reporte de contenido engañoso. Las «visitas» se miden con los clics en el enlace de Meta: el sitio no tiene píxel ni analítica (D-019).

## 4. Gates (brief §6, refinados en D-031)

Implementados en `business/analytics/analyze.py` → `decide()`, con pruebas en `tests/python/test_analyze.py`.

- **GO a vertical slice:**
  - ≥ **5 hogares independientes** con reserva verificada por el procesador o con compra, sin reembolsar y sin duplicados;
  - además, el **fundador aprueba**.
  - **Solo permite considerar un vertical slice** (el mundo gratis y un mundo premium, con compras simuladas → sandbox). **No** autoriza los 13 mundos ni el gasto de las fases siguientes.
- **INCONCLUSO:** ninguna prueba alcanzó un tráfico razonable (≥ 100 clics en el enlace por prueba; HIPÓTESIS). **Nunca se clasifica como STOP por falta de tráfico.** Hay que decidir si se libera otro tramo (A4) o se cambia de canal.
- **PIVOT:** hubo tráfico razonable, pero menos de 5 hogares. Se cambia **una** hipótesis y se repite: mensaje, oferta, precio, paquete o segmento.
- **STOP o PAUSA:** **dos o más pruebas razonables** sin ningún hogar verificado y sin registros convincentes (< 20 por prueba), o aparece un bloqueo legal.
- **Lo que no cuenta para el gate:** clics, registros, reservas sin confirmar por el procesador, reservas reembolsadas, pagos duplicados, pagos de familiares o conocidos y pagos de prueba (modo test).
- **Sin cobro activo,** el resultado se etiqueta «interés, no validación pagada».

## 5. Diseño de la reserva reembolsable (NO ACTIVADA)

**Estado:** implementada en **modo prueba local**, con confirmación por eventos firmados del procesador, duplicados y reembolsos (D-028; ver docs/STRIPE_TEST_MODE.md). Términos bilingües en borrador: docs/RESERVATION_TERMS.md. En `business/catalog/catalog.json` figura `reservation.enabled: false` para el modo real, que requiere las aprobaciones de la §6.

| Elemento | Propuesta |
|---|---|
| Qué se compra | «Lugar de Familia Fundadora» de US$5: acceso prioritario a la beta para adultos (TestFlight o prueba cerrada de Google Play, cuando exista), el paquete completo de imprimibles y voz en encuestas de contenido |
| Qué NO es | No es una compra dentro de la app, no es crédito para mundos ni paquetes y no garantiza fecha. No se cobra por una app inexistente presentándola como disponible |
| Reembolso | 100% a solicitud, sin preguntas, hasta el lanzamiento; **automático** si no hay beta entregada antes de la fecha límite declarada (propuesta: 120 días) |
| Recibo | El que emite el procesador, con descripción clara: «Reserva reembolsable — Little México (beta)» |
| Datos | Solo los del adulto que paga (correo y país), tratados por el procesador. Ningún dato de menores |
| Procesador | PENDIENTE de elección y aprobación. Opción: Stripe Payment Link. Antes hay que confirmar sus términos para preventas reembolsables, comisiones y el alta como persona física en México. Primero en **modo de prueba** |
| Riesgos | Que se perciba como cobrar por un producto inexistente (mitigación: lenguaje de «reserva», reembolso garantizado, página de estado honesta). Reglas de tiendas (mitigación: no prometer equivalencia con una compra en la app). Fiscalidad en México (PENDIENTE con contador) |

### Borrador de términos de la reserva (requiere revisión legal)

> **Reserva de Familia Fundadora — Little México (nombre de trabajo).** Pagas US$5 para reservar un lugar en la beta para adultos de una app infantil que **todavía no existe**. Incluye: invitación prioritaria a la beta cuando esté lista, imprimibles y participación en encuestas. No incluye ni sustituye compras de mundos dentro de la app. Puedes pedir el reembolso total en cualquier momento antes del lanzamiento escribiendo a [correo de soporte PENDIENTE]. Si no entregamos la beta antes de [fecha PENDIENTE], te reembolsaremos automáticamente. Solo personas adultas. No recopilamos datos de menores.

## 6. Autorizaciones necesarias del fundador (agrupadas)

| # | Acción | Riesgo / costo | Estado |
|---|---|---|---|
| A1 | Publicar la landing en **Netlify** (gratis) y, opcional, dominio en Cloudflare Registrar | Publicación; dominio .com ≈ US$10–11/año (ESTIMACIÓN; Cloudflare cobra al costo) | 🟡 Listo para publicar: `tools/deploy/build_netlify.py` + docs/LAUNCH_GUIDE.md; falta tu decisión |
| A2 | Activar el registro real con **Netlify Forms** y aprobar el aviso de privacidad (responsable y correo de contacto) | Captación de datos de adultos | 🟡 Modo «live» implementado y probado (7 E2E con un servidor que imita a Netlify); falta tu decisión y tus datos de responsable |
| A3 | Crear o usar una cuenta de Meta Ads y su método de pago; aprobar los creativos y el T1 | Gasto ≤ $600 MXN | Pendiente · creativos LA14 listos: 6 anuncios, 3 Reels, 14 días orgánicos (`business/campaigns/la-14d/`), kit para Muse en `dist/MUSE_CAMPAIGN_KIT.zip` |
| A4 | Liberar T2 y MX | Gasto ≤ $1,400 MXN | Pendiente, condicionado |
| A5 | Elegir procesador y activar la reserva de US$5 en modo **real** después de probarla en modo test | Cobro real a terceros | 🟡 Simulación local lista; siguiente paso: Payment Link de Stripe en modo test (tu cuenta) |
| A6 | Publicar la lotería (después de la revisión cultural) | Publicación | Pendiente |
| A7 | Contactar comunidades o creadores (respetando sus normas) | Comunicación comercial | Pendiente |
| A8 | Búsqueda de marca (USPTO/IMPI) o consulta legal | Posible costo | Pendiente |
