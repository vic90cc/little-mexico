# Plan de campaña de validación (mensajes × ofertas, EXP-A…E)

**Estado:** borrador para aprobación. **Nada está configurado ni publicado.** Todo el texto habla en futuro y lleva la etiqueta «concepto/prototipo», como pide el brief (§7).


> **Vigente (D-025): experimento LA14** → [`campaigns/la-14d/PLAN.md`](campaigns/la-14d/PLAN.md). Sustituye el T1 de D-019 descrito abajo, que se conserva como historial.

## 1. Configuración común

- **Plataforma:** Meta (Facebook e Instagram, Reels y Feed). Shorts queda opcional y fuera del T1.
- **Objetivo:** tráfico a la landing (visita útil). Cuando la reserva exista: conversión con un evento del lado del servidor, **sin píxel en la landing** mientras no se apruebe. Hoy la landing no tiene píxel, y un test lo impide.
- **Audiencia:** adultos de 25 a 45 años, DMA Los Ángeles, idiomas inglés y español. **Sin** segmentación por etnia, «afinidad hispana» ni datos de menores. El creativo y el idioma atraen solos a la audiencia correcta.
- **Ubicación del anuncio:** solo Feed y Reels. No hay aplicaciones infantiles.
- **Creativos:** arte original ilustrado. Sin imágenes de niños y sin testimonios.
- **Claim permitido:** «estamos creando…», «únete a la beta», «concepto». **Prohibido:** «mejora el aprendizaje», «100% privado», «descárgala ya».

## 2. UTMs (sin PII)

```
https://<dominio-pendiente>/?msg={roots|spanish|edu|nofee}&offer={none|single|bundle3|subopt}&lang={es|en}&utm_source=meta&utm_medium=paid_social&utm_campaign=lm_val_la_{msg}_{offer}&utm_content={creative_id}
```

La landing lee `msg`, `offer`, `lang` y `utm_campaign` (y el alias antiguo `v=a|b`). Solo en modo prueba local los envía al servidor de 127.0.0.1. Experimentos y ofertas: VALIDATION_PLAN §2b.

## 2b. T1 final tras la revisión de Muse (D-019, pendiente de A3)

T1 usa **A2-roots-en** y **B2-words-en**: los dos en inglés, de 15 s, con `offer=single` y el `utm_campaign` de Muse (`lm_play_LA_A_raices` y `lm_play_LA_B_espanol`). El copy final, las URLs y las reglas de paro están en `business/muse/reports/2026-12-17_revision_claude_code.md`. Los anuncios A1 y B1 de abajo quedan como alternativas o para T2.

## 3. Los 4 anuncios originales (2 por enfoque)

| creative_id | Enfoque | Idioma | Formato |
|---|---|---|---|
| A1-plaza-es | Raíces | ES | Video de 15 s (mapa y plaza) |
| A2-loteria-en | Raíces | EN | Carrusel de 3 imágenes (lotería imprimible) |
| B1-palabras-en | Español | EN | Video de 20 s (3 palabras con audio) |
| B2-colores-es | Español | ES | Imagen fija (casas de colores) |

### A1-plaza-es — Raíces, ES, video de 15 s

- **Guion:**
  - 0–3 s: papel picado y Milo saluda. Texto en pantalla: «¿Tus hijos crecen lejos de México?».
  - 3–9 s: paneo del pueblito; casas de colores y kiosco. Voz adulta: «Estamos creando un pedacito de México para jugar».
  - 9–13 s: tres estampas aparecen en el pasaporte.
  - 13–15 s: logo y «Concepto en desarrollo · Únete a la beta para padres».
- **Texto principal:** «Estamos creando Little México: un parque cultural mexicano para peques de 3 a 6 años. Sin anuncios. Todavía es un concepto y buscamos familias que quieran probarlo primero.»
- **Título:** «Un pedacito de México, dondequiera que crezcan».
- **CTA del botón:** «Más información» → landing con `msg=roots&lang=es`.

### A2-loteria-en — Raíces, EN, carrusel

- **Tarjetas:**
  1. Milo y el texto «Share Mexico with your little one».
  2. Una tabla de la lotería y «Free printable lotería, ES/EN».
  3. El mapa y «A cultural park app — in development».
- **Texto principal:** "We're building Little México, a playful Mexican cultural park for kids 3–6. No ads. Grab our free printable lotería and join the parent beta."
- **Título:** "A little piece of Mexico, wherever they grow up".
- **CTA:** "Download" → landing con `msg=roots&lang=en`.
- La lotería solo se usa **después** de su revisión cultural (A6).

### B1-palabras-en — Español, EN, video de 20 s

- **Guion:**
  - 0–3 s: «el sol» aparece con audio en español, subtítulo "the sun".
  - 3–8 s: «la casa» y «la flor», también con audio y subtítulo.
  - 8–14 s: Milo celebra y la estampa se ilumina.
  - 14–18 s: "Spanish through play — Mexican culture inside".
  - 18–20 s: "Concept in development · Join the parent beta".
- **Texto principal:** "First Spanish words, played in a magical Mexico. Short, visual games for ages 3–6, no ads. We're in early development and looking for parents to shape it."
- **Título:** "Discover Spanish through play".
- **CTA:** "Sign up" → landing con `msg=spanish&lang=en`.

### B2-colores-es — Español, ES, imagen fija

- **Imagen:** el mockup *Las casas de colores*, con la etiqueta CONCEPTO visible.
- **Texto principal:** «Colores, números y primeras palabras en español, jugando con Milo el ajolote. App en desarrollo para peques de 3 a 6 años. Sin anuncios.»
- **Título:** «Sus primeras palabras, jugando».
- **CTA:** «Registrarte» → landing con `msg=spanish&lang=es`.

## 4. Distribución del presupuesto (techos)

| Tramo | MXN | Reparto |
|---|---:|---|
| T1 | 600 | 2 creativos (A2-roots-en, B2-words-en) × $300, durante 3–4 días; los demás en reserva |
| T2 | ≤ 900 | Variante ganadora por CPL, solo si se cumple la condición de VALIDATION_PLAN.md §3 |
| MX | ≤ 500 | Control opcional en Estado de México |
| **Medios** | **≤ 2,000** | De $5,000 MXN totales (ver FINOPS.md) |

## 5. Checklist de configuración y aprobación (todo pendiente)

- [ ] Landing publicada con dominio (A1) y probada en móvil real
- [ ] Formulario real activo (Netlify Forms) con aviso de privacidad final (A2); casilla de novedades oculta porque no hay doble opt-in (D-016)
- [ ] Lotería revisada culturalmente (A6)
- [x] Videos A1 y B1 producidos **sin voz**: `content/video/A1-plaza-es.mp4` (15 s) y `B1-palabras-en.mp4` (20 s), 1080×1920, rótulo CONCEPTO. Se regeneran con `node tools/video/render.js`
- [x] Videos T1 final `A2-roots-en.mp4` y `B2-words-en.mp4` (15 s, EN, sin voz)
- [ ] Verificar manualmente Meta Ad Library (EUA) de Lingokids, Bimi Boo, Canticos y Papumba antes de gastar
- [ ] Voz grabada por el fundador para A1 y B1 (opcional; los anuncios funcionan subtitulados) y revisión del fundador de ambos videos
- [ ] Reglas vigentes de Meta revisadas (categorías especiales y políticas sobre menores)
- [ ] Cuenta publicitaria y método de pago del fundador (A3)
- [ ] Segmentación verificada: adultos, LA, idioma; sin intereses sensibles
- [ ] UTMs probadas: abrir cada URL y comprobar la variante y el idioma
- [ ] Tope diario configurado y alerta de gasto
- [ ] Fila creada en `experiment_metrics.csv` para cada creative_id
- [ ] **Aprobación escrita del fundador para T1**

## Modelo v2: copy de pago único
- Mensaje permitido: «compra tus aventuras favoritas una sola vez», «sin mensualidades obligatorias», «un mundo gratis». Siempre con «concepto/en desarrollo».
- Prohibido: «compra ya», «solo hoy», «acceso de por vida a todos los mundos», precios tachados, mensajes dirigidos a niños.
- Variantes generadas con la skill `generate-campaign-variant`; si las produce Muse, el brief va en `business/muse/input/` y los resultados se validan con `business/muse/validate.py`.
