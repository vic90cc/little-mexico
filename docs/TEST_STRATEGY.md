# Estrategia de pruebas

`bash scripts/check.sh` ejecuta todo. CI (`.github/workflows/ci.yml`) hace lo mismo cuando el repo exista en GitHub (sin push aún).

| Capa | Herramienta | Qué cubre |
|---|---|---|
| Dominio de compras | `dart test` en `packages/little_commerce` (35) | Catálogo y validación, mundo individual, paquete, solapamiento y sugerencias, puerta parental, pendiente, cancelado/error, reembolso, revocación, duplicados, no verificadas, restauración, offline, retirados, anomalías, precios localizados simulados, incorporación de mundos sin código |
| Negocio y datos | `pytest tests/python` | Catálogo ↔ catalog.js ↔ manifiestos, precios v2, paquetes más baratos que individuales, sin suscripciones ni consumibles, nada a la venta; FinOps por compra; rentabilidad por mundo; priorización; validador de Muse; análisis del embudo; servidor de prueba |
| Landing E2E | `node --test tests/landing/*.test.js` (Playwright) | ES/EN, mensajes y ofertas, mundos sin botones de compra, sin trackers ni red, formulario (máx. 3 mundos), modo prueba y reserva simulada, móvil |
| Tienda parental (prototipo) | `node --test tests/landing/parentstore.test.js` (5) | Puerta parental, todo «Próximamente» con el catálogo real, solapamiento con confirmación y recomendación de individuales, paquetes sin contenido nuevo ocultos, restaurar, sin almacenamiento ni presión comercial, móvil |
| Videos de concepto | `pytest tests/python/test_videos.py` (5) | Solo archivos locales, rótulos honestos, 1080×1920 y duración de A1, B1, A2-roots-en y B2-words-en |
| Arte del Art Pack en la landing | `node --test tests/landing/artpack.test.js` (4) | ES/EN × móvil/escritorio: cada `data-asset` final apunta a su archivo y carga, favicon final, etiqueta «Concepto ilustrado» visible sobre las 4 pantallas, aclaración «no son capturas», ícono final en tarjetas de mundos, sin desbordamiento; capturas en `docs/evidence/art-pack-v2/` |
| Variantes web ligeras (ART-6) | `pytest tests/python/test_assets.py` | Cada arte final de la landing es una variante WebP (favicon PNG) del tamaño correcto y al día con su original; sin variantes huérfanas; sin originales en la landing; presupuesto de peso (inicial ≤ 300 KB, total ≤ 1.5 MB); fondo transparente sin alfa residual (con ffmpeg); lector de cabeceras WebP |
| Sitio publicable (modo live) | `node --test tests/landing/live.test.js` (9) | Build real con datos SINTÉTICOS servido por un imitador local de Netlify: formulario estático, envío urlencoded, aviso con responsable, trampa anti-spam, error del servidor, bloqueo con configuración incompleta, URLs exactas de la primera tanda (US$4.99 destacado, «en desarrollo», campaña guardada), capturas |
| Build de publicación | `pytest tests/python/test_build_netlify.py` | Rechaza la configuración vacía o inválida del repo; la vista previa se marca «NO PUBLICAR»; los campos enviados ⊆ formulario estático |
| Kit de Muse | `pytest tests/python/test_muse_kit.py` | Archivos requeridos y ZIP, URLs válidas sin datos personales, hechos = catálogo, imágenes 1080×1080, filas «T1 final» = revisión |
| Análisis estático | `dart analyze` | Paquete de compras |

Reglas: los datos sintéticos solo en `tests/fixtures/` (`SYN-`); se registran comando, fecha y resultado en PROJECT_STATUS.md; un cambio de reglas de acceso requiere una prueba de mutación manual (romper la regla → alguna prueba falla).

**No cubierto todavía:** app Flutter (pausada, sin compilar), sandbox de Apple/Google, Family Sharing real, accesibilidad con lector de pantalla, dispositivos físicos.
