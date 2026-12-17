# Guía operativa: de hoy a las primeras 5 reservas (máx. 4 h/semana)

> **Meta única:** 5 reservas pagadas, verificadas por Stripe, de hogares independientes de EUA, antes de desarrollar el juego (D-031).
> **Regla:** la campaña pagada **no empieza** hasta que la compuerta G1–G8 de `campaign.json` esté completa (`python3 tools/campaign/build_campaign.py --gate`).
> Cada paso dice cuánto tarda, cuánto cuesta y qué me mandas. **Nunca me mandes** contraseñas, claves de Stripe (`sk_…`, `rk_…`) ni correos de familias.

## Semana 1: publicar y probar sin dinero (≈ 2 h 40 min, $0)

### Paso 1 · Correo del proyecto (10 min, $0) ← **EMPIEZA AQUÍ**
Crea un correo nuevo, solo para Little México (por ejemplo, un Gmail gratuito con el nombre del proyecto). Será el correo **público** del aviso de privacidad, de Netlify, de Stripe y de Meta. Así no publicas tu correo personal.

### Paso 2 · Búsqueda de marca (20 min, $0) → G1
Busca «Little México» y «Little Mexico» en:
- USPTO: tmsearch.uspto.gov;
- IMPI: marcia.impi.gob.mx;
- App Store, Google Play, Instagram y Facebook.

**Me mandas:** «nada parecido» o qué encontraste.

### Paso 3 · Mándame 3 datos (5 min) → desbloquea la build final
1. **Responsable de los datos:** el nombre que aparecerá públicamente en el aviso de privacidad. Puede ser tu nombre o el de tu negocio. **Se publicará: confírmame que lo apruebas.**
2. **Correo de contacto:** el del paso 1. También será público.
3. **Subdominio:** el nombre que quieres en `https://<nombre>.netlify.app`, por ejemplo `littlemexico-beta`.

Con eso genero `dist/netlify/` y su ZIP, y cambio `{DOMINIO}` en todas las URL de la campaña y del kit de Muse.
**Pendiente legal:** la ley mexicana puede exigir también el **domicilio** del responsable en el aviso (VERIFICAR en la revisión legal del paso 7).

### Paso 4 · Publicar en Netlify (30 min, $0) → G2, G3
Sigue `docs/LAUNCH_GUIDE.md` §3 y §5:
1. Crea la cuenta con el correo del proyecto.
2. Arrastra la carpeta `dist/netlify` a app.netlify.com/drop.
3. Ponle el nombre del paso 3.
4. Activa Forms y los avisos por correo.
5. Haz un registro de prueba con el correo del proyecto: debe llegar al correo y aparecer en Forms.

**Me mandas:** la URL publicada y «el registro de prueba llegó».

### Paso 5 · Stripe REAL en modo test (40 min, $0) → G4
Sigue `docs/STRIPE_TEST_MODE.md` §3: 5 pruebas (pagado, rechazado, cancelado, duplicado y reembolso) y la exportación con `curl`.
**Me mandas:** solo el resumen que imprime `stripe_ledger.py`, que no lleva correos.

### Paso 6 · Revisar anuncios y arte (25 min, $0) → mitad de G8
Revisa:
- `business/campaigns/la-14d/ADS.md`;
- los videos e imágenes de `dist/MUSE_LA14_KIT/03_creativos/`;
- las pantallas de la landing.

**Me mandas:** «aprobado» o los cambios.

### Paso 7 · Pedir la revisión legal y fiscal (15 min para pedirla) → G5
Busca un abogado o abogada y un contador o contadora. Mándales:
- `docs/RESERVATION_TERMS.md` (borrador bilingüe);
- `docs/RESERVATIONS_LIVE.md` §2 (cómo se cobra y se reembolsa).

**Puede costar dinero:** pídeme el registro de la aprobación antes de pagar (el presupuesto total de validación es de $5,000 MXN). Preguntas clave:
- ¿puedo cobrar un depósito reembolsable por una app que todavía no existe?
- ¿qué debe decir el aviso de privacidad?
- ¿cómo registro fiscalmente los depósitos y los reembolsos?

## Semana 2: encender la reserva y la cuenta de anuncios (≈ 2 h; gasto = solo la comisión de 1 prueba)

### Paso 8 · Aprobar A5 (5 min) → G6
Solo cuando tengas la revisión legal y fiscal y los términos finales. **Me escribes:** «Apruebo A5: reservas reales de US$5 con estos términos», con las fechas de ambas revisiones.

### Paso 9 · Payment Link live y build con reserva (30 min) → G6
Sigue `docs/RESERVATIONS_LIVE.md` §4:
1. Crea el Payment Link en modo live.
2. **Me mandas la URL del Payment Link**, que es pública (no es una clave).
3. Yo genero `--enable-reservation` y tú vuelves a arrastrar la carpeta a Netlify.

### Paso 10 · Prueba de humo en producción (20 min) → G7
Recorre todo el camino:
1. URL de un anuncio (columna `url` de `urls.csv`);
2. registro;
3. reserva real de US$5 con tu tarjeta;
4. reembolso desde Stripe;
5. exportación y conciliación.

Tu correo va en `private/known.txt`, así que no cuenta.

### Paso 11 · Meta Ads (45 min; el gasto se aprueba aparte) → resto de G8
1. Crea la cuenta publicitaria y el método de pago.
2. Carga los 3 conjuntos y los 6 anuncios con `ads_manager_setup.csv` **en pausa**.
3. Verifica la categoría de padres de preescolar y el IVA.
4. **Me escribes:** «Apruebo A3: hasta $600 MXN con IVA para LA14».

Después corro `--gate`. Con la compuerta abierta, fijamos el día 1 y le das el kit a Muse.

## Semanas 3–4: los 14 días (≈ 2 h por semana)
- **Días 1–2:** publicaciones orgánicas y una prueba del embudo (5 min).
- **Días 3–9:** 10 min al día. Revisa las reglas de paro (`CONFIG.md`) en Ads Manager. Contesta comentarios y oculta cualquiera con datos de un menor.
- **Cada domingo (15 min):**
  1. descarga el CSV de Netlify Forms y guárdalo en `private/`;
  2. exporta los eventos de Stripe;
  3. corre `stripe_ledger.py` y mándame el resumen;
  4. **reembolsa cualquier duplicado**.
- **Día 14 (30 min):** exporta las métricas de Meta. Muse devuelve `campaign_results.csv` y yo aplico `decide()`: GO a vertical slice / PIVOT / INCONCLUSO / STOP.

## Qué hago yo sin pedirte nada
- Generar builds, kits, URL, reportes y conciliaciones.
- Mantener `campaign.json` y la compuerta al día.
- Avisarte si algo contradice las reglas (edad 3–5, sin datos de menores, sin urgencia, imprimibles fuera del incentivo).

## Qué nunca hago sin tu aprobación escrita
Publicar, gastar, cobrar, contactar a personas o comunidades, o encender la reserva.
