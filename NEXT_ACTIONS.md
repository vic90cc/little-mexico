# Siguientes acciones (exactamente 3)

1. **Fundador (≈ 30 min): revisar y aprobar el experimento LA14.** Revisa `business/campaigns/la-14d/PLAN.md`, `ADS.md` y `ORGANIC_CALENDAR.md`. Decide la edad que se anuncia (3–6 o 3–5) y aprueba los 6 anuncios y el gasto ≤ $600 MXN con IVA (A3). Después, entrega `dist/MUSE_CAMPAIGN_KIT.zip` a Muse con `MUSE_NEXT_PROMPT.md`.
2. **Fundador (≈ 45 min; A8 + A2 + A1):** búsqueda de marca, responsable y correo del aviso de privacidad, y cuenta de Netlify. Con esos datos, Claude genera el sitio publicable y sustituye `{DOMINIO}` en las URL de la campaña. Sin landing publicada, LA14 no puede empezar.
3. **Fundador (día 1 → 14):** cuando A1–A3 estén aprobados, configura Ads Manager con `ads_manager_setup.csv`, aplica las reglas de paro cada día y registra los resultados en `business/analytics/experiment_metrics.csv`. Claude analiza el día 14 con `analyze.py` y la regla de ganador.
