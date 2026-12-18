# Configuración exacta — Little México · Validación LA · 14 días · 3 ángulos

> GENERADO desde `campaign.json` (fuente única, D-035) por `tools/campaign/build_campaign.py`. No editar a mano.
> **Estado:** LISTO PARA APROBAR. Nada está publicado ni configurado en Meta. Gasto: $0 MXN. Cualquier publicación, pauta o gasto requiere aprobación del fundador (A1–A3).

## Compuerta de lanzamiento (no iniciar hasta completarla)

No se activa la pauta (día 3) ni se fija el día 1 hasta que TODOS los puntos estén en done:true con fecha y evidencia. Lo valida build_campaign.py --gate.

```
[ ] G1 (F) Marca: búsqueda USPTO/IMPI/tiendas/redes sin conflicto evidente (A8)
[ ] G2 (F+C) Landing publicada en Netlify con el dominio final; {DOMINIO} sustituido en campaign.json (A1)
      avance: 2026-12-18: desplegada en https://playlittlemexico.netlify.app como sitio PRIVADO (QA). Falta: desplegar el ZIP de producción y hacer el sitio público.
[ ] G3 (F) Formulario real: envío de prueba recibido en Netlify Forms y aviso por correo; aviso de privacidad con responsable aprobado (A2)
[ ] G4 (F) Stripe en modo test real: pagado, rechazado, cancelado, duplicado y reembolso conciliados con stripe_ledger.py (docs/STRIPE_TEST_MODE.md §3)
      avance: 2026-12-18 sandbox: pagado (4242), rechazado (0002) y abandono ejecutados por C en el checkout real; nombre del producto corregido y Link desactivado verificados por C en el checkout; After payment→gracias.html, reembolso Refunded y reserva de punta a punta reportados por F (Dashboard). Falta: conciliar la última transacción y probar un pago duplicado (mismo correo dos veces).
[ ] G5 (F) Revisión legal y fiscal de la reserva y términos bilingües finales (sin BORRADOR)
[ ] G6 (F+C) A5 aprobada por escrito; Payment Link live en la landing publicada
[ ] G7 (F) Prueba de humo en producción: anuncio→URL con UTM→registro→reserva real de US$5 del fundador (marcada como conocida)→reembolso→conciliación
[ ] G8 (F) Arte y anuncios revisados (A6) y cuenta de Meta Ads con gasto aprobado ≤ cap_total_mxn (A3)
```

## Presupuesto

- **Tope total:** $600 MXN con IVA · suma de conjuntos $516 MXN + IVA 16 % ≈ $599 MXN. VERIFICAR en la cuenta: Meta puede sumar IVA (16%) a cuentas de México. Por eso los presupuestos suman $516 MXN: con IVA ≈ $599 MXN, dentro del tope de $600.
- **Tipo:** lifetime por conjunto de anuncios (ABO), sin optimización de presupuesto de campaña, para que los 3 ángulos reciban el mismo gasto
- **Tipo de cambio:** 18 MXN/USD (HIPÓTESIS para estimar; registrar el gasto real en USD con el tipo de cambio del día del cargo.)

| Conjunto | Ángulo | Presupuesto *lifetime* | Días pagados | Anuncios |
|---|---|---:|---|---|
| LA14-A | A · Identidad y raíces mexicanas | $172 MXN | 3–9 | LA14-A-reel, LA14-A-static |
| LA14-B | B · Aprendizaje del español mediante juegos | $172 MXN | 3–9 | LA14-B-reel, LA14-B-static |
| LA14-C | C · Pago único por módulos, sin mensualidades | $172 MXN | 3–9 | LA14-C-reel, LA14-C-static |

## Segmentación (solo adultos)

- **Ubicación:** Los Angeles, California (ciudad + 25 mi) · personas que viven en esta ubicación
- **Edad:** 25–49
- **Idiomas:** sin restricción (el anuncio es bilingüe)
- **Detallada:** Padres con hijos en edad preescolar (3 a 5 años) (VERIFICAR que siga existiendo en Ads Manager)
- **Alternativa:** Si las categorías de padres no existen o la audiencia es < 50,000 personas: solo ubicación + edad, con el mismo público en los 3 conjuntos.
- **Advantage+:** Desactivado (o con edad y ubicación como controles estrictos) para que los 3 ángulos compartan el mismo público
- **Ubicaciones:** Facebook Feed, Instagram Feed, Instagram Reels, Facebook Reels, Instagram Stories · excluidas: Audience Network, Messenger, Threads
- **Nunca:** etnia, origen o «afinidad hispana/multicultural» (no permitido y contrario a la regla del proyecto); intereses que sirvan de sustituto de etnia (p. ej. medios o comida mexicana); listas de clientes, públicos similares o retargeting (no hay píxel ni datos); cualquier dato de menores; menores de 18 como público

## Objetivo

Tráfico · Clics en el enlace. La landing no tiene píxel (regla de privacidad): no se puede optimizar por registros ni vistas de página.

## Identificadores, idiomas y UTM

- **Campaña:** `lm_la14` · parámetros fijos: `utm_source=meta`, `utm_medium=paid_social`
- **Idiomas:** Un anuncio por creativo con la opción «Agregar idiomas / multiple languages» de Ads Manager (VERIFICAR disponibilidad): idioma predeterminado EN (texto y creativo en inglés) + traducción ES (texto y creativo en español). Meta muestra a cada persona la versión de su idioma de Facebook/Instagram. Alternativa: Si la opción de idiomas no está disponible para la cuenta o la ubicación: usar el texto bilingüe (ES arriba, EN abajo) con el creativo bilingüe.

| Anuncio | Conjunto | utm_campaign | Creativo EN | Creativo ES | Bilingüe | URL |
|---|---|---|---|---|---|---|
| `LA14-A-reel` | LA14-A | `lm_la14_A_raices` | `content/video/LA14-A-reel-en.mp4` | `content/video/LA14-A-reel-es.mp4` | `content/video/LA14-A-reel.mp4` | `https://playlittlemexico.netlify.app/?msg=roots&offer=single&utm_source=meta&utm_medium=paid_social&utm_campaign=lm_la14_A_raices&utm_content=LA14-A-reel` |
| `LA14-A-static` | LA14-A | `lm_la14_A_raices` | `content/ads/LA14-A-static-en-1080x1350.png` | `content/ads/LA14-A-static-es-1080x1350.png` | `content/ads/LA14-A-static-1080x1350.png` | `https://playlittlemexico.netlify.app/?msg=roots&offer=single&utm_source=meta&utm_medium=paid_social&utm_campaign=lm_la14_A_raices&utm_content=LA14-A-static` |
| `LA14-B-reel` | LA14-B | `lm_la14_B_espanol` | `content/video/LA14-B-reel-en.mp4` | `content/video/LA14-B-reel-es.mp4` | `content/video/LA14-B-reel.mp4` | `https://playlittlemexico.netlify.app/?msg=spanish&offer=single&utm_source=meta&utm_medium=paid_social&utm_campaign=lm_la14_B_espanol&utm_content=LA14-B-reel` |
| `LA14-B-static` | LA14-B | `lm_la14_B_espanol` | `content/ads/LA14-B-static-en-1080x1350.png` | `content/ads/LA14-B-static-es-1080x1350.png` | `content/ads/LA14-B-static-1080x1350.png` | `https://playlittlemexico.netlify.app/?msg=spanish&offer=single&utm_source=meta&utm_medium=paid_social&utm_campaign=lm_la14_B_espanol&utm_content=LA14-B-static` |
| `LA14-C-reel` | LA14-C | `lm_la14_C_pago_unico` | `content/video/LA14-C-reel-en.mp4` | `content/video/LA14-C-reel-es.mp4` | `content/video/LA14-C-reel.mp4` | `https://playlittlemexico.netlify.app/?msg=nofee&offer=single&utm_source=meta&utm_medium=paid_social&utm_campaign=lm_la14_C_pago_unico&utm_content=LA14-C-reel` |
| `LA14-C-static` | LA14-C | `lm_la14_C_pago_unico` | `content/ads/LA14-C-static-en-1080x1350.png` | `content/ads/LA14-C-static-es-1080x1350.png` | `content/ads/LA14-C-static-1080x1350.png` | `https://playlittlemexico.netlify.app/?msg=nofee&offer=single&utm_source=meta&utm_medium=paid_social&utm_campaign=lm_la14_C_pago_unico&utm_content=LA14-C-static` |

## Calendario

- **Día 1:** PENDIENTE: se fija solo cuando launch_gate esté completo (no antes).
- **Días 1–2:** Orgánico de presentación; prueba diaria del embudo en producción con un correo propio (marcado como conocido).
- **Días 3–9:** Pauta pagada en los 3 conjuntos; revisión diaria de stop_rules (≈10 min).
- **Días 10–13:** Solo orgánico; responder comentarios; medir registros y reservas tardías.
- **Días 14–14:** Cierre: exportar Meta, exportar eventos de Stripe, conciliar con stripe_ledger.py, llenar experiment_metrics.csv, aplicar winner_rule y decide().

## Reglas de paro (revisión diaria en los días pagados)

| Id | Alcance | Cuándo | Acción |
|---|---|---|---|
| S1 | anuncio | gasto ≥ $50 MXN y 0 clics en el enlace | pausar el anuncio |
| S2 | anuncio | CTR de enlace < 0.4 % con ≥ 800 impresiones | pausar el anuncio; el otro anuncio del ángulo sigue |
| S3 | conjunto | CPC de enlace > US$1.50 con ≥ $100 MXN gastados en el conjunto | pausar el conjunto |
| S4 | conjunto | gasto ≥ 90 % del presupuesto del conjunto | dejar terminar, sin recargar |
| S5 | anuncio | reporte fundado de contenido engañoso o comentario cultural negativo fundado | pausar y revisar con el fundador; no reanudar sin aprobación |
| S6 | anuncio | rechazo por políticas de Meta | corregir y reenviar; nunca eludir la revisión |
| S7 | campaña | formulario o enlace de reserva caídos (prueba diaria) | pausar todo hasta corregir |
| S8 | comentario | comentario con datos de un menor (nombre, foto, escuela) | ocultarlo de inmediato; no guardarlo |

Si un ángulo pierde sus 2 anuncios por S1–S3 queda «sin tracción»; su dinero no se redistribuye (comparación a gasto igual).

## Regla de ganador (día 14)

- Ganador: CTR de enlace ≥ 1.5× el del segundo y ≥ 15 clics en el enlace.
- Desempate: más hogares con reserva verificada independiente; si empatan, más registros con pay_pref singles o bundle.
- Si no: sin ganador claro; repetir solo con A4.
- El GO de desarrollo depende de decide() (≥5 hogares verificados → solo vertical slice), no de esta regla.

## Reserva: atribución y clasificación

- **Mecanismo:** Payment Link de Stripe con client_reference_id = <utm_content>__<lang> (lo arma la landing; solo [A-Za-z0-9_-], ≤ 200 caracteres)
- **Confirmación:** solo eventos del procesador (checkout.session.completed con payment_status=paid), conciliados con tools/reservations/stripe_ledger.py
- **Clasificación:** independiente verificado; conocido (lista privada de hashes); prueba (livemode=false); duplicado (mismo hogar); reembolsado; fallido o cancelado
- **Fecha límite de reembolso:** business/catalog/catalog.json → reservation.refund_deadline_days

## Esquema de métricas (`business/analytics/experiment_metrics.csv`)

Grano: una fila por anuncio (creative_id = id del anuncio) y por día. Nunca: correos, nombres, datos de menores.

| Columna | Contenido |
|---|---|
| `date_start` | YYYY-MM-DD |
| `date_end` | YYYY-MM-DD |
| `campaign_id` | lm_la14 |
| `creative_id` | id del anuncio (LA14-A-reel…) u orgánico (ig-bio, dia-NN-fb) |
| `segment` | la_paid | la_organic |
| `message_variant` | roots | spanish | nofee |
| `offer_id` | single |
| `locale` | en-US | es-MX | bilingual |
| `geo` | US-LA |
| `spend_usd` | gasto real convertido al tipo de cambio del día |
| `impressions` | Meta |
| `clicks` | clics en el enlace (Meta) |
| `visits` | vacío (sin analítica) |
| `leads` | registros con ese utm_content (Netlify Forms) |
| `world_selections` | mundos elegidos, separados por ; |
| `checkout_started` | vacío salvo que el procesador lo reporte |
| `paid_households` | hogares independientes verificados (stripe_ledger.py), nunca conocidos ni pruebas |
| `orders` | 0 (no hay compras) |
| `revenue_usd` | 0 (las reservas no son ingreso) |
| `refunds_usd` | reembolsos de reservas (stripe_ledger.py) |
| `attribution_notes` | conocidos, duplicados, pruebas, incidencias |
