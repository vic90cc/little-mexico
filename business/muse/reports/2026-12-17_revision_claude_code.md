# Revisión de la respuesta de Muse — Plan dual Play + Print

Fecha: 2026-12-17 · Revisó: Claude Code. Revisé contra `catalog.json`, `experiments.json`, las reglas de `.claude/rules/`, VALIDATION_PLAN.md y lo que la landing realmente mide.
Entrada: `2026-12-17_muse_plan_dual_play_print.md`.

**Veredicto: aprobable con 7 correcciones.** Ninguna requiere cambios técnicos a la landing. Nada se activó, publicó ni gastó.

## Lo que se acepta tal cual
- Separar las líneas **Play** (principal) y **Print** (complementaria), cada una con su presupuesto, su embudo y sus criterios propios. Una venta de un PDF **no valida** Play. → D-018.
- T1 de $600 MXN repartido $300 + $300 entre «Raíces» y «Español»: coincide con A3 y con EXP-C.
- Segmento de LA: adultos de 25 a 44 años, intereses de crianza, educación preescolar e idiomas, **sin segmentar por origen étnico**. Cumple la regla.
- $4.99 por módulo de pago único: coincide con el catálogo (`single`).
- Las ventas a familiares no cuentan como evidencia.

## Correcciones (C = Claude ya lo hizo · F = lo decide el fundador)

| # | Hallazgo | Riesgo | Corrección |
|---|---|---|---|
| 1 | El anuncio A está en inglés y el B mezcla ES/EN; además los videos existentes eran A1 en español y B1 de 20 s | Si cambian a la vez el mensaje **y** el idioma, no se puede saber cuál de los dos funcionó | **C:** generé `content/video/A2-roots-en.mp4` y `B2-words-en.mp4`, ambos en inglés, de 15 s y sin voz. Las palabras en español aparecen dentro del video como contenido, no como idioma del anuncio |
| 2 | «No subscription, **ever**» | Es una promesa absoluta; D-011 deja abierta una suscripción **opcional** en el futuro | Usar «**No subscription required**» (ya está así en los videos y en el copy final) |
| 3 | El copy de B no dice que la app aún no existe | Puede hacer creer que se puede descargar; viola la regla de honestidad | Añadir «Coming soon — join the parent beta». Los videos cierran con «Concept in development · the app doesn't exist yet» |
| 4 | La marca «Little México **Play**» no coincide con la landing («Little México») | Confusión al llegar a la página; además, la marca aún no se ha buscado (A8) | **F:** en T1 usar «Little México» en los anuncios. Adoptar «Play» después de la búsqueda de marca |
| 5 | Mide «visitas a la landing» | El sitio **no tiene analítica ni píxel**, por diseño. Las «landing page views» de Meta requieren píxel | Usar los **clics en el enlace** de Meta como visitas (sobreestiman). La regla «0 correos con 100+ visitas» se lee como «100+ clics». Netlify Analytics es de pago: no se activa sin A-gasto |
| 6 | Los UTM de Muse (`lm_play_LA_A_raices`) no incluyen `msg`, `offer` ni `lang` | Sin esos parámetros la landing mostraría el mensaje por defecto y en español | URLs finales abajo: se conserva el `utm_campaign` de Muse y se añaden `msg`, `offer=single` y `lang=en` |
| 7 | GO de Muse: «CTR ≥1% y costo por correo ≤$60 MXN» | Lo plantea como GO; en el plan es solo el **paso a T2**. El GO del negocio sigue siendo ≥5 hogares que pagan o reservan (VALIDATION_PLAN §4) | Se adopta como condición alternativa para pasar a T2. Los correos **no** son validación comercial |

## T1 final propuesto (requiere tu aprobación A3)

| | A — Raíces | B — Español |
|---|---|---|
| Video | `content/video/A2-roots-en.mp4` (15 s) | `content/video/B2-words-en.mp4` (15 s) |
| Texto principal | We live in Los Angeles. But our kids will know where they come from. Little México: Mexican culture games for ages 3–5. One-time modules, no subscription required. Coming soon — join the parent beta. | ¿Qué es esto? ¡La piñata! First Spanish words through the games we grew up with. Little México, ages 3–5. No subscription required. Coming soon — join the parent beta. |
| Título | Mexican roots, played at home | First Spanish words, through play |
| Botón | Sign Up | Sign Up |
| Presupuesto | $300 MXN | $300 MXN |
| URL | `https://{DOMINIO}/?msg=roots&offer=single&lang=en&utm_source=meta&utm_medium=paid_social&utm_campaign=lm_play_LA_A_raices&utm_content=A2-roots-en` | `https://{DOMINIO}/?msg=spanish&offer=single&lang=en&utm_source=meta&utm_medium=paid_social&utm_campaign=lm_play_LA_B_espanol&utm_content=B2-words-en` |

«¡El ponche!» se cambió por «¡La piñata!» porque no existe arte de ponche y la piñata ya está en el video.

**Reglas de paro** (combinan las de Muse con VALIDATION_PLAN §3; se aplican por campaña):
- $100 MXN gastados sin clics en el enlace;
- CTR < 0.5% después de 2,000 impresiones;
- CPC > US$1.50 después de $150 MXN gastados;
- un reporte de contenido engañoso;
- 90% del tramo.

El umbral de CPC de Muse (US$2.50) es más laxo que el del plan; se mantiene US$1.50, pero se evalúa a mitad del tramo.

## Print (Etsy): fuera de este repositorio, con 4 alertas
1. **Lotería gratis vs. de pago:** la landing regala la «Lotería de Milo» de 16 palabras. Si en Etsy se vende «Mi Primera Lotería», hay que diferenciarlas: la gratuita sería una muestra y la de pago el pack de 22 páginas. Si no, el regalo canibaliza la venta. **F:** decide.
2. **Marca y personaje:** publicar a Milo en Etsy es una publicación pública de la propiedad intelectual. Conviene hacerlo **después** de la búsqueda de marca (A8) y de la revisión cultural de la lotería (A6).
3. **Uso de IA:** el arte de Milo y del vocabulario se generó con código escrito por Claude. Si Etsy pregunta, declararlo.
4. **Cifras de comisiones, retenciones y competidores:** las aportó Muse y no las verifiqué. Confírmalas en Etsy y con tu contador al abrir la tienda. Lo mismo vale para los datos de Ad Library (Lingokids/Disney, etc.).

El pack de Etsy, su archivo `PUBLICAR-EN-ETSY-copia-y-pega.md` y la tienda no están en este repositorio. Claude Code no los revisó.
