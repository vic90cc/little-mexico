# Bloqueos y aprobaciones pendientes del fundador

> 2026-12-17 · sprint Prelaunch Readiness. Gasto acumulado: **$0 MXN** de $5,000 (anuncios: $0 de $2,000). Nada publicado, ningún contacto, ningún cobro. Los cobros reales están **deshabilitados** (D-028).

**Lista mínima de acciones del fundador:** `FOUNDER_ACTIONS.md`.
**Checklist completo:** `docs/LAUNCH_CHECKLIST.md`.

## Aprobaciones
| Id | Acción | Costo / riesgo | Estado |
|---|---|---|---|
| A8 | Búsqueda de marca | $0 | ⏳ |
| A2 | Responsable, correo y activar Netlify Forms | Captación de datos de adultos | ⏳ faltan 3 datos |
| A1 | Publicar en Netlify | $0 (dominio propio opcional) | ⏳ |
| A6 | Revisión cultural y de derechos del arte; publicar la lotería | $0 | ⏳ |
| A3 | Meta Ads y gasto LA14 ≤ $600 MXN con IVA | ≤ $600 MXN | ⏳ |
| A5 | Cobros reales de la reserva: Stripe en modo test hecho por el fundador + revisión legal y fiscal + términos aprobados | Cobro a terceros | ⛔ deshabilitado |
| A4 | Tramos siguientes (≤ $1,400 MXN) | Gasto | Condicionado al resultado de LA14 |
| A7 | Contactar comunidades | Comunicación | ⏳ |

## Bloqueos técnicos
- **Stripe real:** la prueba en modo test necesita la cuenta del fundador; este contenedor no tiene red hacia Stripe. Se probó la simulación local con 10 flujos.
- **Confirmación de reservas en producción:** sin backend en la fase 0. La confirmación es el recibo de Stripe más la conciliación con `stripe_ledger.py`. Un webhook en una función serverless queda para después de A5.
- **Sin probar en real:** Netlify (detección del formulario y correo), DNS, teléfonos reales y lector de pantalla.
- **Juego Flutter:** pausado hasta el gate, a propósito.
