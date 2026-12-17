# Experimento LA14 — Facebook e Instagram, Los Ángeles, 14 días (D-025)

> **Estado: LISTO PARA APROBAR.** No se ha publicado nada. Gasto: **$0 MXN**.
> **Fuente única:** `campaign.json`. `ADS.md`, `ORGANIC_CALENDAR.md` y los CSV se generan con `python3 tools/campaign/build_campaign.py`, que también valida las reglas de este documento (`--check` en `scripts/check.sh`).
> **Etiquetas:** HECHO (comprobado en el repositorio) · HIPÓTESIS (por medir) · VERIFICAR (revisar en Ads Manager el día de la configuración) · PENDIENTE (requiere al fundador).

## 1. Objetivo y pregunta
- **Objetivo:** saber cuál de tres mensajes lleva a más adultos de Los Ángeles a hacer clic y registrarse en la beta para padres de una app que **todavía no existe**. Se presenta siempre «en desarrollo».
- **Pregunta principal:** ¿qué ángulo tiene mejor CTR de enlace y menor costo por registro?
  - A: raíces mexicanas;
  - B: español jugando;
  - C: pago único sin mensualidades.
- **Lo que no prueba:** no demuestra disposición a pagar. Eso solo lo demuestra la reserva reembolsable (A5) o una venta real (gate GO, VALIDATION_PLAN §4).

## 2. Hipótesis (todas HIPÓTESIS)
| Id | Ángulo | Hipótesis | Señal que la apoya |
|---|---|---|---|
| H-A | A · Raíces (`msg=roots`) | Las familias de LA con vínculo mexicano responden más a «que crezcan orgullosos de sus raíces» que a un beneficio académico | CTR de A ≥ 1.5× el de B y C |
| H-B | B · Español (`msg=spanish`) | Familias bilingües y no hispanohablantes responden a «primeras palabras en español jugando», sin depender de identidad | CTR de B alto **y** formularios con idioma EN |
| H-C | C · Pago único (`msg=nofee`) | El cansancio de suscripciones hace atractivo «compra una vez, sin mensualidades» | CTR de C alto **y** `pay_pref` = singles/bundle ≥ 50 % de los registros de C |
| H-P | Precio | US$4.99 por mundo no frena el registro | Pocos comentarios negativos sobre el precio; en C, la proporción visita → registro no es peor que en A y B |

## 3. Segmentación permitida (solo adultos)
- **Ubicación:** Los Ángeles, California, ciudad + 25 mi. Solo «personas que viven en esta ubicación».
- **Edad:** 25–49 años. Nunca menores de 18.
- **Detallada:** dos categorías, ambas VERIFICAR:
  - «Padres con hijos en edad preescolar (3 a 5 años)»;
  - «Padres con hijos en edad escolar temprana (6 a 8 años)», que cubre a los de 6.
- **Fallback:** si las categorías no existen o el público baja de 50,000 personas, se usa solo ubicación + edad.
- **El mismo público en los 3 conjuntos**, con Advantage+ audience desactivado, para que la única variable sea el mensaje.
- **Idioma:** sin restricción. Cada anuncio lleva ES y EN.
- **Ubicaciones de anuncio:** FB/IG Feed, IG/FB Reels e IG Stories. Se excluyen Audience Network, Messenger y Threads.
- **No se usa nunca:**
  - etnia, origen, «afinidad hispana/multicultural», ni intereses que la sustituyan (medios o comida mexicana);
  - listas de clientes, públicos similares ni retargeting (no hay píxel);
  - ningún dato de menores.
  - El ángulo A habla de raíces en el **mensaje**, no en la segmentación.
- **Políticas a revisar el día 3 (VERIFICAR):** Meta no permite afirmar o insinuar atributos personales («¿Eres mexicano?»). Los textos están escritos en segunda persona neutral («Si tus peques crecen lejos de México…»). Si Meta rechaza un anuncio, se corrige el texto; no se intenta eludir la revisión.

## 4. Estrategia de pruebas y presupuesto (tope $600 MXN)
| Conjunto | Ángulo | Anuncios | Presupuesto *lifetime* | Días pagados |
|---|---|---|---:|---|
| LA14-A | Raíces | LA14-A-reel, LA14-A-static | $172 MXN | 3–9 |
| LA14-B | Español | LA14-B-reel, LA14-B-static | $172 MXN | 3–9 |
| LA14-C | Pago único | LA14-C-reel, LA14-C-static | $172 MXN | 3–9 |
| **Total** | | 6 | **$516 MXN** (≈ **$599** con IVA del 16 %, VERIFICAR) | |

- **Configuración:**
  - 1 campaña de **Tráfico** optimizada para clics en el enlace, sin píxel;
  - presupuesto **por conjunto (ABO)**, no CBO, para que los 3 ángulos gasten lo mismo.
- **Por qué $172 y no $200:** si Meta suma IVA a la cuenta de México, $600 sin IVA serían $696. Con $516 + IVA se queda en ≈ $599. Si la cuenta no cobra IVA (VERIFICAR), el sobrante **no se gasta**: queda como reserva del presupuesto de anuncios.
- **Calendario de 14 días:**
  - **Días 1–2:** orgánico. Publicaciones de presentación y revisión de que la landing, el formulario y las URL funcionan (checklist §8).
  - **Días 3–9:** pauta (7 días, unos $25 MXN diarios por conjunto). Las reglas de paro se revisan cada día (§6).
  - **Días 10–13:** solo orgánico. Se responde a comentarios y se miden registros tardíos.
  - **Día 14:** cierre. Exportar métricas, llenar `experiment_metrics.csv`, aplicar la regla de ganador y entregar a Muse.
- **Lectura honesta del tamaño (HIPÓTESIS):** $172 MXN ≈ US$9.6 por ángulo. Con un CPM de US$6–15 son ~640–1,600 impresiones y ~5–24 clics por ángulo. Es una lectura **direccional**, no estadísticamente concluyente. La decisión del día 14 lo dice así.

## 5. Métricas
| Métrica | Fuente | Uso |
|---|---|---|
| **CTR de enlace** (clics en el enlace ÷ impresiones) | Meta | **Principal:** comparar ángulos |
| **CPC de enlace** | Meta | Principal; regla de paro |
| Registros en la beta (leads) por `utm_campaign` / `utm_content` | Formulario (Netlify Forms) | Secundaria: costo por registro (CPL) |
| Visita → registro | Clics de Meta vs. registros (aproximado; el sitio no tiene analítica) | Calidad de la landing por ángulo |
| `pay_pref` (singles / bundle / subscription / unsure) | Formulario | H-C y H-P |
| Mundos elegidos | Formulario | Prioridad del primer mundo premium |
| Comentarios (positivos, dudas, objeciones de precio o culturales) | Muse, conteo manual sin nombres | Lectura cualitativa |
| Orgánico: alcance, guardados, clics en el enlace de la bio (`ig-bio`) y por publicación de FB (`dia-NN-fb`) | Meta Business Suite | Contexto. No se mezcla con lo pagado |

**Rangos de referencia (HIPÓTESIS, no benchmarks verificados):** CTR de enlace 0.5–1.5 % y CPC US$0.40–1.50. Solo sirven para decidir si algo va muy mal; no son una meta.

## 6. Reglas para detener anuncios (revisión diaria, días 3–9)
Las reglas se aplican **por anuncio**, salvo que se diga otra cosa. Son una adaptación de VALIDATION_PLAN §3 al tamaño de este experimento.
1. **$50 MXN gastados sin ningún clic en el enlace** → pausar ese anuncio.
2. **CTR de enlace < 0.4 % después de 800 impresiones** → pausar ese anuncio. El otro anuncio del ángulo sigue.
3. **CPC de enlace > US$1.50 después de $100 MXN** en el conjunto → pausar el conjunto.
4. **Gasto ≥ 90 % del presupuesto** de un conjunto → dejar que termine, sin recargar.
5. **Un reporte de contenido engañoso o comentarios culturales negativos fundados** → pausar el anuncio, revisar el texto con el fundador y no reanudarlo sin aprobación.
6. **Anuncio rechazado por políticas** → corregir el texto o el creativo y volver a enviarlo. Nunca eludir la revisión.
7. **Formulario caído o con errores** (prueba manual diaria con un correo propio) → **pausar todo** hasta corregirlo.
8. **Un comentario con datos de un menor** (nombre, foto, escuela) → ocultarlo de inmediato. No se guarda en ningún lado.
- Si un ángulo pierde sus 2 anuncios por las reglas 1–3, el ángulo queda «sin tracción». El dinero no se redistribuye a otros ángulos: el experimento compara a gasto igual.

## 7. Regla de ganador (día 14)
- **Ganador:** el ángulo con CTR de enlace ≥ **1.5×** el del segundo **y** ≥ **15 clics** en el enlace.
- **Desempate o sin ganador:** gana el ángulo con más registros que eligieron `pay_pref` singles o bundle.
- **Si nada se cumple:** «sin ganador claro». No se declara ganador y se propone repetir con el siguiente tramo, sujeto a A4.
- **Qué se decide con el resultado:**
  - el mensaje principal de la landing y del siguiente tramo;
  - la prioridad del primer mundo premium (con los mundos elegidos).
- **El GO de desarrollo no se decide aquí.** Necesita ≥ 5 hogares que paguen o reserven, más la aprobación del fundador.

## 8. Embudo (de anuncio a reserva)
```
Anuncio FB/IG (bilingüe, «en desarrollo»)
  → landing  https://{DOMINIO}/?msg=<roots|spanish|nofee>&offer=single&utm_source=meta&utm_medium=paid_social&utm_campaign=lm_la14_<ángulo>&utm_content=<id del anuncio>
     · titular según el ángulo; el idioma sale del navegador (ES o EN); plan destacado: 1 mundo, US$4.99 (precio experimental)
     · aviso visible: «App en desarrollo · aún no disponible»; las pantallas son conceptos ilustrados
  → formulario de la beta para padres (solo adultos: casilla 18+, consentimiento, correo, mundos de interés, preferencia de pago; marketing opcional y desmarcado)
     · guarda msg, offer, lang, utm_campaign y utm_content, sin datos de menores
  → página de gracias
  → [PENDIENTE A5, NO ACTIVA] reserva reembolsable «Familia Fundadora» de US$5: primero Payment Link de Stripe en modo test, después real con aprobación; reembolso completo si la app no sale o si la piden
  → [PENDIENTE] correo de seguimiento solo a quien marcó marketing y con el texto aprobado por el fundador
  → gate GO: ≥ 5 hogares pagan o reservan + aprobación del fundador
```
- **HECHO:**
  - en modo prueba, las 6 URL abren la variante correcta en ES y EN;
  - el aviso «en desarrollo» aparece;
  - el envío lleva `utm_campaign` y `utm_content`;
  - no hay solicitudes externas (`tests/landing/live.test.js`).

## 9. Checklist antes del día 1 (todo PENDIENTE del fundador)
- [ ] **A1** Publicar la landing (Netlify) y sustituir `{DOMINIO}` en `urls.csv`.
- [ ] **A2** Activar el formulario real y aprobar el aviso de privacidad (responsable y correo).
- [ ] **A3** Cuenta de Meta Ads y método de pago. Aprobar los 6 anuncios, los 3 Reels y este plan con su gasto ≤ $600 MXN.
- [ ] **A6** Solo si se usa la lotería el día 7: revisión cultural y publicación.
- [ ] **A8** Búsqueda de marca «Little México» antes de pagar anuncios con ese nombre.
- [ ] Decidir si los anuncios dicen «3 a 6 años» o «3 a 5». La landing dice 3–5; los anuncios dicen 3–6, según tu instrucción. Ver riesgo 1.
- [ ] Revisar en Ads Manager si existe la opción de etiquetar contenido creado con IA. El arte se hizo con ChatGPT.

## 10. Riesgos
1. **Edades distintas:** los anuncios dicen 3–6 y la landing 3–5. Es una incongruencia menor, pero se puede ver como engañosa. Recomendación: que la landing diga «3 a 6 años». Requiere tu aprobación porque cambia el texto del producto.
2. **Políticas de Meta:**
   - productos para niños;
   - prohibición de aludir a atributos personales;
   - posible categoría especial de anuncios (VERIFICAR).
   Los textos se revisaron para cumplir, pero la aprobación es de Meta.
3. **IVA y tipo de cambio:** el tope de $600 MXN asume un IVA del 16 % y 18 MXN/USD (HIPÓTESIS). Se registra el cargo real.
4. **Muestra pequeña:** resultados direccionales (§4).
5. **Temporada:** en diciembre el CPM suele ser más alto (HIPÓTESIS). Considera empezar después de las fiestas.
6. **Precio sin producto:** se muestra US$4.99 como «precio experimental; nada a la venta aún». No hay botón de compra.
7. **Comentarios con datos de niños:** se ocultan (regla 8).

## 11. Cómo registrar los resultados
- **Pagado:** una fila por anuncio y por día en `business/analytics/experiment_metrics.csv` (solo datos reales; `spend_usd` al tipo de cambio del día). Después:
  `python3 business/analytics/analyze.py`.
- **Registros:** solo totales por `utm_campaign` y `utm_content`. No se suben correos al repositorio.
- **Muse:** devuelve el análisis con las plantillas de `templates/` del kit (`MUSE_NEXT_PROMPT.md`) y se valida con `python3 business/muse/validate.py`.
