# Muse · Experimento LA14 (kit ligero y definitivo)

> GENERADO por `tools/muse/build_la14_kit.py` desde `campaign.json`, la fuente única (D-035). No lo edites a mano.

Hola, Muse. Este kit es **la única referencia** para LA14. Si algo de un kit anterior lo contradice, manda este.

## Qué es Little México
- App infantil **en desarrollo** (no disponible) sobre cultura mexicana y primeras palabras en español, para **niñas y niños de 3 a 5 años** (D-033). La compra la decide una persona adulta.
- Modelo previsto: un mundo gratis y mundos de **pago único** (precio experimental US$4.99); sin anuncios ni suscripción obligatoria. Nada está a la venta.
- Reserva opcional y reembolsable de US$5 («Familia Fundadora»): **todavía apagada** hasta la aprobación A5. Da acceso prioritario a la beta de la app y un voto sobre el primer mundo de pago único.
- **Los imprimibles (lotería) NO son el incentivo** de los anuncios ni de la reserva (D-034). Medimos interés por la app y sus mundos.

## Qué debes hacer
1. Usa **exactamente** `01_config/CONFIG.md` (presupuesto, segmentación, ids, idiomas, UTM, calendario, reglas de paro y regla de ganador). No propongas más conjuntos ni más presupuesto.
2. Configura los anuncios con `01_config/ads_manager_setup.csv` y los creativos de `03_creativos/`, siguiendo la estrategia de idiomas (EN predeterminado + traducción ES; alternativa: bilingüe).
3. **No publiques ni actives nada** mientras la compuerta de lanzamiento esté cerrada (abajo). La activa el fundador.
4. Durante los días pagados, revisa las reglas de paro cada día y anota las pausas en `notes`.
5. Al cerrar, devuelve `05_metricas/campaign_results.csv` (una fila por anuncio y día), `objections.csv` y `report.md`. **Sin nombres, correos ni datos de menores.** Las reservas las concilia Claude Code con los datos de Stripe: tú no las cuentas.

## Compuerta de lanzamiento (CERRADA: no iniciar)

```
[ ] G1 (F) Marca: búsqueda USPTO/IMPI/tiendas/redes sin conflicto evidente (A8)
[ ] G2 (F+C) Landing publicada en Netlify con el dominio final; {DOMINIO} sustituido en campaign.json (A1)
      avance: 2026-12-18: desplegada en https://playlittlemexico.netlify.app como sitio PRIVADO (QA). Falta: desplegar el ZIP de producción y hacer el sitio público.
[ ] G3 (F) Formulario real: envío de prueba recibido en Netlify Forms y aviso por correo; aviso de privacidad con responsable aprobado (A2)
[ ] G4 (F) Stripe en modo test real: pagado, rechazado, cancelado, duplicado y reembolso conciliados con stripe_ledger.py (docs/STRIPE_TEST_MODE.md §3)
      avance: 2026-12-18 sandbox: pagado (4242), rechazado (0002) y abandono ejecutados por C en el checkout real; nombre del producto corregido y Link desactivado verificados por C en el checkout; After payment→gracias.html, reembolso Refunded y reserva de punta a punta reportados por F (Dashboard). Falta: conciliar la última transacción y probar un pago duplicado (mismo correo dos veces).
[ ] G5 (F) Revisión legal y fiscal de la reserva y términos bilingües finales (sin BORRADOR)
[ ] G6 (F+C) A5 aprobada por escrito; Payment Link live en la landing publicada
[ ] G7 (F) Prueba de humo en producción: anuncio→URL con UTM→registro→reserva real de US$5 del fundador (marcada como conocida)→reembolso→conciliación
[ ] G8 (F) Arte y anuncios revisados (A6) y cuenta de Meta Ads con gasto aprobado ≤ cap_total_mxn (A3)
```

## Reglas que no cambian
- Tope total de anuncios: $600 MXN con IVA. Solo adultos de LA. Nunca segmentar por etnia, origen ni intereses sustitutos.
- Cada anuncio dice «en desarrollo / in development». Sin testimonios, cifras inventadas, urgencia ni «descarga ya».
- Las pantallas son **conceptos ilustrados**, no capturas de un juego.
- Comentarios con datos de un menor: ocultarlos de inmediato.
- Impresiones, clics y registros **no** son validación de pago. El objetivo es encontrar 5 hogares independientes que reserven (D-031).

## Contenido del kit
- `01_config/`: CONFIG.md, campaign.json, ads_manager_setup.csv y urls.csv
- `02_anuncios/ADS.md`: textos ES/EN y guiones de los Reels
- `03_creativos/`: 9 Reels y 9 estáticos 4:5 (bilingüe, ES y EN), logotipo y Milo
- `04_organico/`: calendario de 14 días; sus recursos están en `03_creativos/` o `04_organico/recursos/` (mismo nombre de archivo que en la columna `asset`)
- `05_metricas/`: plantillas que devuelves
