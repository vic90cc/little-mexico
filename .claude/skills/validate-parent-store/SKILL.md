---
name: validate-parent-store
description: Revisa la tienda parental de Little México («Nuevas aventuras») contra las reglas de monetización y seguridad infantil — puerta parental, etiquetas de estado, solapamiento de paquetes, restauración y ausencia de presión al niño.
---
# validate-parent-store

Checklist (ver `docs/PARENT_STORE.md` y `.claude/rules/monetization.md`):
- [ ] Solo accesible tras la puerta parental; nada comercial en el área infantil.
- [ ] Etiquetas: Disponible / Adquirido / Incluido en este paquete / Próximamente.
- [ ] Paquetes con mundos ya adquiridos muestran qué es nuevo y piden confirmación; se ocultan los que no aportan nada.
- [ ] Precio localizado de la tienda, no el de referencia.
- [ ] Botón «Restaurar compras» visible.
- [ ] Sin urgencia, contadores, descuentos falsos ni promesas de mundos futuros.
- [ ] `dart test` en `packages/little_commerce` en verde.
