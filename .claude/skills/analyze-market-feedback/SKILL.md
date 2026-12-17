---
name: analyze-market-feedback
description: Procesa retroalimentación de mercado (archivos de Muse, resumen del formulario, reservas) de Little México, la valida y la clasifica por tipo de evidencia sin datos personales.
---
# analyze-market-feedback

1. Copia los archivos recibidos a `business/muse/<carpeta>/` usando las plantillas de `business/muse/templates/`.
2. `python3 business/muse/validate.py business/muse/**/*.csv business/muse/**/*.json`.
3. Resume por `evidence_type` (opinion, intent, signup, paid_reservation, sale), con denominadores.
4. Agrupa objeciones y solicitudes de mundos; propone respuestas o FAQ, sin inventar testimonios.
5. Entrega el resumen al agente `product-intelligence`.
