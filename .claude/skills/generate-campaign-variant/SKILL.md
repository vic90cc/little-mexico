---
name: generate-campaign-variant
description: Genera una variante de campaña ES/EN (mensaje × oferta de experiments.json) con anuncios para Little México (guion de 15–25 s, texto, título, CTA y URL con UTMs) en business/CAMPAIGN_PLAN.md, con reglas de honestidad y seguridad infantil.
---
# generate-campaign-variant

**Entrada:** el mensaje (`roots`, `spanish`, `edu`, `nofee`), la oferta (`none`, `single`, `bundle3`, `subopt`), el idioma, el formato y el creative_id.
**Salida:** un bloque en `business/CAMPAIGN_PLAN.md` con guion por segundos, texto principal, título, CTA y URL con UTMs.

## Checklist por anuncio
- [ ] Verbos en futuro y «concepto/en desarrollo» visibles
- [ ] Sin afirmaciones educativas, sin «100% privado», sin testimonios ni cifras
- [ ] Sin niños identificables; arte original
- [ ] Precio y CTA desde `business/catalog/catalog.json`; «pago único», nunca «suscripción» salvo EXP-E marcada como experimental
- [ ] UTMs: `utm_source`, `utm_medium`, `utm_campaign=lm_val_<ciudad>_<msg>_<offer>`; la URL lleva `?msg=<msg>&offer=<offer>&lang=<es|en>` y `utm_content=<creative_id>`; sin PII
- [ ] Español mexicano e inglés de EUA naturales (no traducción literal)
- [ ] Marcado «borrador — requiere aprobación»

No publiques ni configures plataformas.

Si la variante la produce Muse, deja el brief en `business/muse/input/` y valida el resultado con `python3 business/muse/validate.py`.
