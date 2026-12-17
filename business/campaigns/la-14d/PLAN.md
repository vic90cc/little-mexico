# Experimento LA14 — Facebook e Instagram, Los Ángeles, 14 días (D-025)

> **Estado: LISTO PARA APROBAR.** No se ha publicado nada. Gasto: **$0 MXN**.
> **Fuente única (D-035):** `campaign.json`. Todas las cifras (presupuesto, segmentación, ids, idiomas, UTM, calendario, paro, ganador, métricas y compuerta de lanzamiento) están solo ahí; su vista legible es **`CONFIG.md`**. Este plan explica el porqué y no repite cifras. `CONFIG.md`, `ADS.md`, `ORGANIC_CALENDAR.md` y los CSV se generan con `python3 tools/campaign/build_campaign.py`, que también valida las reglas de este documento (`--check` en `scripts/check.sh`).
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
| H-A | A · Raíces (`msg=roots`) | Las familias de LA con vínculo mexicano responden más a «que crezcan orgullosos de sus raíces» que a un beneficio académico | A gana según `winner_rule` (CONFIG.md) |
| H-B | B · Español (`msg=spanish`) | Familias bilingües y no hispanohablantes responden a «primeras palabras en español jugando», sin depender de identidad | CTR de B alto **y** formularios con idioma EN |
| H-C | C · Pago único (`msg=nofee`) | El cansancio de suscripciones hace atractivo «compra una vez, sin mensualidades» | CTR de C alto **y** `pay_pref` = singles/bundle ≥ 50 % de los registros de C |
| H-P | Precio | US$4.99 por mundo no frena el registro | Pocos comentarios negativos sobre el precio; en C, la proporción visita → registro no es peor que en A y B |

## 3. Segmentación permitida (solo adultos)
Valores exactos en `CONFIG.md` → «Segmentación». Criterios:
- solo adultos que viven en LA; el mismo público en los 3 conjuntos, para que la única variable sea el mensaje;
- categoría de padres de preescolar (edad 3 a 5, D-033), VERIFICAR en Ads Manager; si no existe, solo ubicación + edad;
- **nunca:** etnia, origen, «afinidad hispana/multicultural» ni intereses que la sustituyan; listas de clientes, similares ni retargeting (no hay píxel); datos de menores. El ángulo A habla de raíces en el **mensaje**, no en la segmentación.
- **Políticas a revisar el día 3 (VERIFICAR):** Meta no permite afirmar o insinuar atributos personales («¿Eres mexicano?»). Los textos están escritos en segunda persona neutral («Si tus peques crecen lejos de México…»). Si Meta rechaza un anuncio, se corrige el texto; no se intenta eludir la revisión.

## 4. Estrategia de pruebas y presupuesto
Cifras exactas: `CONFIG.md` → «Presupuesto» y «Calendario». Criterios:
- 3 conjuntos (uno por ángulo), 2 anuncios cada uno, el **mismo presupuesto por conjunto (ABO)** para comparar a gasto igual. Campaña de **Tráfico** optimizada a clics en el enlace (no hay píxel).
- El presupuesto se fija **por debajo del tope con IVA incluido** (VERIFICAR si Meta suma IVA a la cuenta de México). Si no hay IVA, el sobrante no se gasta.
- **La pauta no empieza** hasta cumplir `launch_gate` (embudo completo verificado en producción, incluida la reserva aprobada; D-035).
- **Lectura honesta del tamaño:** con este gasto se esperan pocas decenas de clics por ángulo (HIPÓTESIS). Es una lectura **direccional**; con menos de 100 clics por prueba el resultado es INCONCLUSO, no STOP (D-031).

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

## 6. Reglas para detener anuncios
Fuente única: `campaign.json` → `stop_rules` (tabla en `CONFIG.md`). Se revisan cada día pagado (≈10 min). Las reglas por métricas no castigan un ángulo por poco tráfico: un ángulo sin tracción no recibe dinero de otro.

## 7. Regla de ganador (día 14)
Fuente única: `campaign.json` → `winner_rule` (en `CONFIG.md`). Decide el mensaje principal de la landing y del siguiente tramo, y orienta la prioridad del primer mundo premium. **El GO de desarrollo no se decide aquí:** depende de `decide()` (≥ 5 hogares verificados → solo vertical slice).

## 8. Embudo (de anuncio a reserva)
```
Anuncio FB/IG (bilingüe, «en desarrollo»)
  → landing  https://{DOMINIO}/?msg=<roots|spanish|nofee>&offer=single&utm_source=meta&utm_medium=paid_social&utm_campaign=lm_la14_<ángulo>&utm_content=<id del anuncio>
     · titular según el ángulo; el idioma sale del navegador (ES o EN); plan destacado: 1 mundo, US$4.99 (precio experimental)
     · aviso visible: «App en desarrollo · aún no disponible»; las pantallas son conceptos ilustrados
  → formulario de la beta para padres (solo adultos: casilla 18+, consentimiento, correo, mundos de interés, preferencia de pago; marketing opcional y desmarcado)
     · guarda msg, offer, lang, utm_campaign y utm_content, sin datos de menores
  → página de gracias
  → reserva reembolsable «Familia Fundadora» de US$5 (Payment Link de Stripe con client_reference_id = utm_content__lang). Solo activa con A5 + revisión legal y fiscal (docs/RESERVATIONS_LIVE.md); confirmada por eventos del procesador y conciliada con stripe_ledger.py
  → [PENDIENTE] correo de seguimiento solo a quien marcó marketing y con el texto aprobado por el fundador
  → decide(): ≥ 5 hogares independientes verificados → solo vertical slice + aprobación del fundador
```
- **HECHO:**
  - en modo prueba, las 6 URL abren la variante correcta en ES y EN;
  - el aviso «en desarrollo» aparece;
  - el envío lleva `utm_campaign` y `utm_content`;
  - no hay solicitudes externas (`tests/landing/live.test.js`).

## 9. Checklist antes del día 1
Fuente única: `campaign.json` → `launch_gate` (G1–G8, en `CONFIG.md`). Comprobación: `python3 tools/campaign/build_campaign.py --gate` (sale con 1 mientras falte algo). Guía paso a paso: `docs/OPERATIONS_GUIDE.md`.

## 10. Riesgos
1. **Edades:** resuelto. Anuncios, landing y Muse dicen 3 a 5 años (D-033).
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
