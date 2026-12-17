# Estrategia de pruebas

`bash scripts/check.sh` ejecuta todo. CI (`.github/workflows/ci.yml`) hace lo mismo cuando el repo exista en GitHub (sin push aún).

| Capa | Herramienta | Qué cubre |
|---|---|---|
| Dominio de compras | `dart test` en `packages/little_commerce` (35) | Catálogo y validación, mundo individual, paquete, solapamiento y sugerencias, puerta parental, pendiente, cancelado/error, reembolso, revocación, duplicados, no verificadas, restauración, offline, retirados, anomalías, precios localizados simulados, incorporación de mundos sin código |
| Negocio y datos | `pytest tests/python` | Catálogo ↔ catalog.js ↔ manifiestos, precios v2, paquetes más baratos que individuales, sin suscripciones ni consumibles, nada a la venta; FinOps por compra; rentabilidad por mundo; priorización; validador de Muse; análisis del embudo; servidor de prueba |
| Landing E2E | `node --test tests/landing/*.test.js` (Playwright) | ES/EN, mensajes y ofertas, mundos sin botones de compra, sin trackers ni red, formulario (máx. 3 mundos), modo prueba y reserva simulada, móvil |
| Tienda parental (prototipo) | `node --test tests/landing/parentstore.test.js` (5) | Puerta parental, todo «Próximamente» con el catálogo real, solapamiento con confirmación y recomendación de individuales, paquetes sin contenido nuevo ocultos, restaurar, sin almacenamiento ni presión comercial, móvil |
| Videos de concepto | `pytest tests/python/test_videos.py` (3) | Solo archivos locales, rótulos honestos, 1080×1920 y duración |
| Análisis estático | `dart analyze` | Paquete de compras |

Reglas: los datos sintéticos solo en `tests/fixtures/` (`SYN-`); se registran comando, fecha y resultado en PROJECT_STATUS.md; un cambio de reglas de acceso requiere una prueba de mutación manual (romper la regla → alguna prueba falla).

**No cubierto todavía:** app Flutter (pausada, sin compilar), sandbox de Apple/Google, Family Sharing real, accesibilidad con lector de pantalla, dispositivos físicos.
