# Little México — paquete precomercial (Fase 0)

Un parque cultural mexicano digital para peques de 3 a 5 años: un mundo gratis y aventuras que se compran **una sola vez** (modelo v2, sin suscripción obligatoria). **Estado: concepto en validación.** No hay app descargable, ventas ni usuarios.

Este repositorio contiene lo necesario para decidir si vale la pena construir el juego:

- **Landing bilingüe local:** `apps/landing/index.html`. Funciona sin servidor y sin red; el formulario está en modo demo.
- **Al retomar el proyecto:** lee primero `SESSION_CHECKPOINT.md`.
- **Lanzamiento:** `FOUNDER_ACTIONS.md` (qué hace el fundador) y `docs/LAUNCH_GUIDE.md` (publicar en Netlify con `python3 tools/deploy/build_netlify.py`). Kit de campaña: `python3 tools/muse/build_kit.py` → `dist/MUSE_CAMPAIGN_KIT.zip`.
  - `?lang=es|en` cambia el idioma.
  - `?msg=roots|spanish|edu|nofee` cambia el mensaje y `?offer=single|bundle3|subopt` la oferta destacada (experimentos A–E; `?v=a|b` sigue funcionando).
- **Concepto visual:** Milo, el mapa y tres juegos (`docs/VISUAL_CONCEPT.md`, `content/art/`).
- **Lotería imprimible:** `business/lead_magnet/loteria-de-milo.pdf`. Es un borrador pendiente de revisión cultural.
- **Catálogo comercial:** 13 mundos, 12 productos individuales y 5 paquetes en `business/catalog/catalog.json` (precios hipotéticos; nada a la venta).
- **Lógica de compras simulada:** `packages/little_commerce` (Dart puro): entitlements por mundo, paquetes, restauración, reembolsos y offline. Ver docs/MONETIZATION.md y docs/ARCHITECTURE.md.
- **Plan de negocio:** investigación, segmentos, validación de 14 días, campaña, FinOps por compra, rentabilidad por mundo, priorización de mundos (`business/`) y plantillas de intercambio con Muse (`business/muse/`).
- **Medición:** un CSV real vacío y un análisis reproducible.

## Ver la demo
Abre `apps/landing/index.html` en el navegador, o:
```bash
python3 -m http.server -d apps/landing 8080   # http://localhost:8080/?lang=en&msg=roots&offer=bundle3
```

## Probar el formulario y la reserva (modo prueba local, sin cobros)
```bash
python3 tools/test_server/server.py   # http://127.0.0.1:8787/?lang=es&msg=roots — usa correos @example.com
```
Detalles en [docs/TEST_MODE.md](docs/TEST_MODE.md).

## Verificar
```bash
bash scripts/check.sh   # requiere Python 3 + pytest, Node 22 + playwright con Chromium y, opcional, Dart ≥ 3.5
```

Para continuar el trabajo, empieza por [CLAUDE.md](CLAUDE.md), [PROJECT_STATUS.md](PROJECT_STATUS.md) y [NEXT_ACTIONS.md](NEXT_ACTIONS.md).

Licencias: el arte y el código son originales del proyecto. Las fuentes Baloo 2 y Nunito usan la licencia SIL OFL 1.1 (`apps/landing/assets/fonts/`).
