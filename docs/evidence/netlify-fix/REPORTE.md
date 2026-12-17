# Reporte: corrección de Netlify Forms y preparación de lanzamiento (2026-12-17)

## Cambios
1. **Responsable visible = «playlittlemexico».** Correo: playlittlemexico@gmail.com. Sitio: https://playlittlemexico.netlify.app.
   - Vive solo en `private/site.config.json` (fuera de git) y en la build.
   - En el repositorio no queda ningún nombre personal (verificado con `git grep`).
2. **Causa raíz del error del formulario (D-037):**
   - `apps/landing/app.js` enviaba el POST con `credentials: "omit"`. En un sitio **privado** de Netlify, el envío sale sin la cookie de acceso → **401** → «No pudimos registrarte», y no llega nada al panel.
   - Se reprodujo con un servidor que imita el sitio protegido: antes, POST sin cookie y error; después, POST con cookie y confirmación.
   - **Corrección:** `credentials: "same-origin"`. La landing sigue sin cookies propias.
   - **Diagnóstico:** el mensaje de error ahora muestra el código HTTP (por ejemplo, «(401)»).
   - **Regresión:** 2 pruebas E2E nuevas en `tests/landing/live.test.js`.
3. **Verificación de la build final** (`tools/review/verify_netlify_build.js`): **54/54**, en `verificacion.md`. Cubre:
   - ES/EN en móvil (390), tableta (820) y escritorio (1366): sin desbordamiento horizontal, 0 solicitudes externas, 0 errores de JavaScript, aviso «en desarrollo», aviso de privacidad con responsable y correo, reserva oculta;
   - validaciones: correo vacío o inválido, falta de 18+ o de privacidad, más de 3 mundos (no envía);
   - casilla de novedades oculta en el sitio publicado;
   - confirmación ES/EN;
   - envío con `form-name`, consentimiento, UTM e idioma, sin campos de menores.
4. **Reserva de US$5 preparada y bloqueada** (`reserva_bloqueada.txt`):
   - la build se niega sin configuración;
   - se niega con un Payment Link de test en el sitio público;
   - se niega con un Payment Link live mientras los términos sigan en BORRADOR;
   - solo la vista previa acepta un Payment Link de test.
5. **Medición del embudo sin rastreadores** (`docs/FUNNEL_MEASUREMENT.md`) y `tools/analytics/leads_summary.py`: resumen agregado del CSV de Netlify, con deduplicación, sin conocidos ni pruebas y sin correos. 2 pruebas.
6. **Pendientes de lanzamiento:** `docs/LAUNCH_BLOCKERS.md` (7 legales y 7 comerciales). La guía `docs/LAUNCH_GUIDE.md` §5b explica cómo resolver errores del formulario.

## Pruebas ejecutadas (contenedor Linux, Chromium de Playwright)
| Suite | Resultado |
|---|---|
| `bash scripts/check.sh` | exit 0 (`check_2026-12-17.log`) |
| pytest | **182 passed** |
| E2E landing: demo, test, live, CRO, accesibilidad, Art Pack, tienda parental y LA14 | **59/59** |
| Reserva en modo test (simulación) | 10/10 flujos |
| Lógica de compras (Dart) | `dart analyze` sin hallazgos; **35 passed** |
| Verificación de la build final (sitio privado simulado) | **54/54** |

**Accesibilidad:** `audit.test.js` revisa paridad ES/EN, `alt`, etiquetas, objetivos táctiles de ≥ 44 px, contraste ≥ 4.5, un solo h1, enlace para saltar contenido, CSP y ausencia de rastreadores.

## No probado aquí (requiere tu cuenta)
- Envío real a Netlify con el sitio privado. La documentación de Netlify no se pudo consultar desde este entorno, así que no está confirmado que Netlify Forms acepte envíos con la protección activa. Si el error persiste con el ZIP nuevo, prueba con el sitio público (§5b).
- El aviso por correo de Netlify, teléfonos reales y lector de pantalla.

## Gasto: $0. Nada publicado por Claude; cobros apagados; compuerta G1–G8 cerrada.
