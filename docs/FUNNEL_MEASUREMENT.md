# Medición del embudo comercial sin rastreadores (D-037)

> **Regla:** sin cookies propias, píxeles, SDK de analítica, huella digital (fingerprinting) ni identificadores de menores. Solo datos **agregados** de tres sistemas que ya existen: Meta Ads (adultos que ven el anuncio), Netlify Forms (registro voluntario de adultos) y Stripe (reserva voluntaria de adultos).
> El objetivo es una sola pregunta: **¿pagan los padres de EUA?** Cuenta solo el paso 6 con hogares independientes (D-031).

## 1. Etapas, fuente y clave de unión
| # | Etapa | Fuente | Cómo se obtiene | Clave para unir |
|---|---|---|---|---|
| 1 | Impresiones y alcance | Meta Ads Manager | Exportar por anuncio y día | `creative_id` = id del anuncio |
| 2 | Clics en el enlace | Meta Ads Manager | Igual | id del anuncio |
| 3 | Visitas a la landing | **No se mide** (sin analítica). Se usan los clics del paso 2 como aproximación | — | — |
| 4 | Registro en la beta | Netlify Forms (`beta-padres`) | Exportar el CSV → `private/netlify/` → `tools/analytics/leads_summary.py` | `utm_content` (id del anuncio), `lang` |
| 5 | Reserva iniciada = **clic en el CTA** (cada clic abre una sesión de checkout) | Stripe (sesiones creadas y vencidas) | Exportar eventos → `stripe_ledger.py` → `embudo_live.reservas_iniciadas_clics_en_cta` | `client_reference_id = <anuncio>__<idioma>` |
| 6 | **Reserva pagada verificada** | Stripe (`checkout.session.completed` pagado) | `stripe_ledger.py --allow-live --known` | igual |
| 7 | Reembolsos y duplicados | Stripe (`charge.refunded`) | igual | igual |

**No se unen personas entre sistemas.** Las tasas se calculan por anuncio e idioma con totales; ningún correo sale de `private/`. Registro y reserva no se vinculan por correo: no hace falta para decidir.

## 2. Métricas (todas por anuncio y por ángulo)
- **CTR de enlace** = clics ÷ impresiones.
- **CPC** = gasto ÷ clics.
- **Clic → registro** = registros independientes ÷ clics.
- **Registro → reserva** = hogares con reserva independiente ÷ registros (direccional: no son las mismas personas necesariamente).
- **Clic → reserva** = hogares con reserva ÷ clics.
- **CAC por hogar** = gasto ÷ hogares independientes verificados.
- **Tasa de reembolso** = reembolsos ÷ reservas pagadas.
- **CPA** = gasto ÷ pagos confirmados (`cpa_por_pago_usd`). **CAC** = gasto ÷ familias únicas (`cac_por_hogar_usd`).
- **Bruto / neto** (`embudo_live`): bruto = pagos live; neto = bruto − reembolsos − comisiones (ESTIMACIÓN 2.9 % + US$0.30; la cifra real está en Stripe → Balance). Son depósitos, no ingreso (D-038).
- **Intención:** mundos elegidos (`por_worlds`) y `pay_pref` (singles = mundo individual, bundle = paquete), que miden interés por los módulos y paquetes de pago único.
- **Decisión:** `decide()` en `business/analytics/analyze.py` (GO a vertical slice, PIVOT, INCONCLUSO o STOP).

## 3. Exclusiones (para no inflar la señal)
- **Conocidos:** `private/known.txt` (familia, amistades, el fundador), con un correo o hash por línea, se usa en ambos scripts.
- **Pruebas:** correos `@example.com`, `utm_content` o `client_reference_id` que empieza con `prueba` o `QA-`, eventos de Stripe en modo test (`livemode=false`), simulaciones locales y el formulario `beta-padres-qa`.
- **Duplicados:** mismo correo, ya sea en el registro o en la reserva.

## 4. Rutina semanal (15 min, domingo)
1. **Netlify → Forms → beta-padres → Download as CSV** → `private/netlify/beta-padres.csv` → `python3 tools/analytics/leads_summary.py private/netlify/beta-padres.csv --known private/known.txt`
2. **Stripe:** exporta los eventos (`docs/RESERVATIONS_LIVE.md` §3) → `stripe_ledger.py`.
3. **Meta:** exporta por anuncio y día.
4. Pasa los totales a `business/analytics/experiment_metrics.csv` (esquema en `campaign.json` → `metrics_schema`) y corre `python3 business/analytics/analyze.py`.
5. Mándame **solo los resúmenes**, que no llevan correos.

## 5. Lo que NO se hace (y por qué)
- **Píxel de Meta o API de conversiones:** necesitaría consentimiento de cookies y comparte datos con Meta. Fuera de las reglas de privacidad del proyecto.
- **Google Analytics, Hotjar o similares:** son rastreadores.
- **Netlify Analytics:** analítica del lado del servidor y sin cookies, pero de pago (VERIFICAR el precio). Requiere aprobar el gasto. **No es necesario** para decidir: los clics de Meta bastan como aproximación de las visitas.
- **Enlazar registros con pagos por correo:** no aporta a la decisión y aumenta el riesgo.
