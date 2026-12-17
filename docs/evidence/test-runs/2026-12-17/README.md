# Evidencias de pruebas — 2026-12-17 (sprint de preparación comercial)

Entorno: contenedor Linux, Python 3.13, Node 22, Chromium de Playwright, Dart 3.14.3. Salidas completas en esta carpeta (rutas locales anonimizadas).

| Archivo | Comando | Resultado |
|---|---|---|
| `00-catalog.txt` | `python3 tools/landing/build_catalog_js.py` | catalog.js sin cambios respecto al catálogo |
| `01-pytest.txt` | `python3 -m pytest -v tests/python` | **99 passed** |
| `02-e2e-playwright.txt` | `node --test tests/landing/*.test.js` | **31 pass, 0 fail** (15 landing demo + 4 modo prueba + 7 modo live/Netlify + 5 tienda parental) |
| `03-dart.txt` | `dart analyze && dart test` en `packages/little_commerce` | **No issues; 35 passed** |
| `04-business-tools.txt` | análisis, FinOps, rentabilidad, priorización | Ejecutan sin error; «Sin filas» reales (correcto: no hay campañas) |
| `05-builds.txt` | validador de Muse, kit de Muse, build de Netlify | Plantillas OK; kit armado; el build real **se niega** sin tus datos (esperado); la vista previa se arma |

## Qué prueba el modo live (tests/landing/live.test.js)
Sobre la carpeta real que genera `build_netlify.py` (con datos SINTÉTICOS, en `dist/netlify-test`), servida por un servidor local que imita a Netlify:
1. Formulario estático con todos los campos que envía la página; cabeceras de seguridad; etiquetas para compartir; el repo sigue en demo.
2. Un registro llega como `application/x-www-form-urlencoded` con `form-name=beta-padres`, mundos, mensaje, oferta, UTM y versión del aviso; sin peticiones externas ni errores; sin casilla de novedades ni reserva.
3. El aviso de privacidad muestra responsable, contacto y proveedor (ES y EN).
4. La trampa anti-spam llena no envía nada.
5. Un error del servidor muestra mensaje y no confirma.
6. Configuración incompleta → franja de aviso y formulario bloqueado.
7. Capturas móvil y escritorio sin desbordamiento.

**No probado aquí:** Netlify real (requiere tu cuenta), DNS y HTTPS del dominio, teléfonos reales, lectores de pantalla.

## Capturas
- `docs/evidence/live/`: sitio publicado (modo live) en móvil y escritorio.
- `docs/evidence/landing/`: landing en demo y modo prueba.
- `docs/evidence/parent-store/`: prototipo de tienda parental.
- `docs/entrega/capturas/`: capturas por sección (ES/EN).
