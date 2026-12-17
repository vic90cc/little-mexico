# Investigación de mercado — Fase 0

**Fecha de consulta:** 17-dic-2026 (búsqueda web desde la sesión de Claude Code).  
**Método:** búsqueda web y lectura de páginas públicas. No se compraron reportes y no se entrevistó a nadie.  
**Leyenda:** **HECHO** = cifra tomada de la fuente citada. **ESTIMACIÓN** = cálculo propio a partir de hechos, con los supuestos declarados. **HIPÓTESIS** = idea por probar. **PENDIENTE** = no verificado.

> Límites: las cifras de tiendas cambian por país y fecha, y algunas páginas muestran precios distintos según el listado. Antes de usar cualquier precio en un anuncio, vuelve a verificarlo.

## 1. Demanda: población y hogares (EUA)

| # | Dato | Tipo | Fuente | Limitaciones |
|---|---|---|---|---|
| D1 | Unos 40 millones de personas de origen mexicano en EUA (2024), alrededor del 57% de los hispanos | HECHO | Pew Research, *Key facts about U.S. Latinos*, 22-oct-2025: https://www.pewresearch.org/short-reads/2025/10/22/key-facts-about-us-latinos/ | Se basa en ACS; el origen es autodeclarado |
| D2 | 40.5 M de personas de ascendencia mexicana; 11.1 M nacidas en México (2024) | HECHO | Migration Policy Institute: https://www.migrationpolicy.org/article/mexican-immigrants-united-states | Definiciones distintas a las de Pew |
| D3 | California concentra el 35% de los inmigrantes mexicanos y Texas el 22% (2020–24) | HECHO | MPI (misma fuente) | Solo cuenta a los nacidos en México, no a sus descendientes |
| D4 | En el metro de Los Ángeles, el 74% de los hispanos son de origen mexicano; LA–Long Beach es el metro con más hispanos (5.8 M) | HECHO (dato antiguo) | Pew, 2013: https://www.pewresearch.org/race-and-ethnicity/2013/08/29/iv-ranking-latino-populations-in-the-nations-metropolitan-areas/ | Datos de 2011; PENDIENTE actualizar con ACS reciente |
| D5 | Harris County (Houston): 2,065,668 hispanos | HECHO | FRED / ACS 5 años 2023: https://fred.stlouisfed.org/data/B03002012E048201 | Cuenta a todos los hispanos, no solo a los de origen mexicano |
| D6 | Harris County: 1,410,477 personas de origen mexicano | NO VERIFICADO | Neilsberg (fuente de terceros): https://www.neilsberg.com/insights/lists/mexican-population-in-texas-by-county | PENDIENTE confirmar en ACS (tabla B03001) |
| D7 | 11.57 M de niños menores de 18 años de origen mexicano | HECHO | NCES Digest 2023, tabla 102.20: https://nces.ed.gov/programs/digest/d23/tables/dt23_102.20.asp | Sin desglose por edad exacta; la cifra para 3–5 años está PENDIENTE |
| D8 | 85% de los padres latinos hablan español a sus hijos (97% de los inmigrantes, 71% de la 2.ª generación, 49% de la 3.ª o posterior) | HECHO (encuesta de 2015) | Pew, 2018: https://www.pewresearch.org/short-reads/2018/04/02/most-hispanic-parents-speak-spanish-to-their-children-but-this-is-less-the-case-in-later-immigrant-generations/ | Cubre a todos los latinos, no solo a los mexicanos; datos antiguos |

**Lectura para el negocio (HIPÓTESIS):** el uso del español baja de una generación a otra (D8), así que podría existir un espacio entre la 2.ª y la 3.ª generación: padres que valoran sus raíces, pero cuyos hijos ya no hablan español en casa. Ese es justamente el segmento A.

### TAM / SAM / SOM (ESTIMACIÓN; todos los supuestos son editables)

| Nivel | Cálculo | Resultado | Supuestos |
|---|---|---:|---|
| TAM (niños) | 11.57 M (D7) × 3/18 | ≈ 1.93 M niños de 3–5 años de origen mexicano | Distribución uniforme por edad (supuesto; los hispanos tienen una pirámide más joven, así que podría quedarse corto) |
| TAM (hogares) | 1.93 M ÷ 1.3 niños de 3–5 años por hogar | ≈ 1.5 M hogares | El 1.3 es una HIPÓTESIS; PENDIENTE dato ACS |
| SAM | × 50% (hogares de 2.ª generación en adelante con interés cultural o lingüístico y teléfono propio) | ≈ 0.74 M hogares | HIPÓTESIS sin fuente; es lo que la validación debe medir |
| SAM piloto LA | × 35% (peso de California, D3, como aproximación) × 50% (peso de LA dentro de California, HIPÓTESIS) | ≈ 130 mil hogares | El peso de California se basa en inmigrantes, no en descendientes |
| SOM año 1 | 0.5%–1% del SAM nacional | ≈ 3,700–7,400 hogares | Meta aspiracional; no es un pronóstico |

Esto no es un pronóstico de ventas. La única evidencia que cuenta para el gate es que hogares reales paguen (VALIDATION_PLAN.md).

## 2. Competencia directa e indirecta (precios en la App Store de EUA)

| App | Enfoque | Precio observado | Fuente | Diferencia frente a Little México (HIPÓTESIS) |
|---|---|---|---|---|
| Bimi Boo (Kids Learning Games) | Juegos preescolares genéricos | US$5.99/mes, US$39.99/año (otro listado: 6.99/49.99) | https://apps.apple.com/us/app/id1537964112 | Facilidad de juego, sin identidad cultural mexicana |
| Bimi Boo Academy | Currículo preescolar | US$8.99/mes, US$59.99/año | https://apps.apple.com/us/app/id1544733488 | Igual que el anterior |
| Canticos | Bilingüe ES/EN, canciones y cuentos | US$6.99/mes, US$57.99/año; prueba de 7 días (también hay planes de 39.99 y 45.99) | https://apps.apple.com/us/app/id1519515456 | Es el más cercano. Su enfoque es latino panamericano y musical; el nuestro es México, con exploración y tradiciones |
| Lingokids | Inglés y habilidades de 0 a 5 años | US$14.99/mes, US$71.99/año, US$59.99 de por vida; hasta 4 perfiles | https://apps.apple.com/us/app/lingokids-play-and-learn/id1002043426 | Es el ancla de precio alto; no tiene enfoque cultural mexicano |
| Chinampa Town | Juego ambientado en México | PENDIENTE | https://apps.apple.com/us/app/id1373025167 | PENDIENTE revisar edad, precio y estado |
| ¿Dónde está Gomita? (Inoma), Mundo Lanugo | Infantil en español | PENDIENTE | Common Sense (Lanugo): https://www.commonsensemedia.org/app-reviews/mundo-lanugo-juega-y-aprende | PENDIENTE |
| Gus on the Go | Vocabulario en idiomas | PENDIENTE | — | PENDIENTE |
| Indirectos | YouTube gratis, libros bilingües, clases, familia | Gratis o variable | — | Son la objeción principal: «ya usamos YouTube» |

**Conclusión de precio (HIPÓTESIS, actualizada v2):** los competidores directos cobran suscripciones de US$5.99–14.99/mes. Little México se diferencia con **compras únicas**: un mundo a US$4.99 y la Gran Colección de 12 a US$39.99 (≈ el precio anual de Bimi Boo, pero sin renovación). Lingokids ofrece «de por vida» a US$59.99, lo que muestra que existe el formato de pago único en la categoría. Que los padres prefieran pagar una vez es una HIPÓTESIS que mide EXP-E (`pay_pref`). Mecanismos de tienda para paquetes: docs/MONETIZATION.md §3.

**Reseñas de padres (2026-12-17):** la muestra sistemática de 30 reseñas sigue **PENDIENTE**: la red de esta sesión bloquea apps.apple.com, appshunter.io y commonsensemedia.org. Lo que sí se encontró con búsqueda web (evidencia **anecdótica**, sin cuantificar):

| Competidor | Queja | Tipo | Fuente |
|---|---|---|---|
| Lingokids | Cobros después de cancelar la prueba o al desinstalar; reembolsos negados | Anecdótico (sitio de quejas y reseña de App Store citada en resultados de búsqueda) | https://www.sikayetvar.com/en/lingokids-us/lingokids-charged-me-after-i-canceled-my-trial · https://help.lingokids.com/hc/en-us/articles/115005107149 |
| Lingokids | «Problemas de suscripción» como tema recurrente en reseñas de padres | Según resultados de búsqueda; no verificado en la página | https://www.commonsensemedia.org/app-reviews/lingokids-play-and-learn/user-reviews/adult |
| Bimi Boo | Muro de pago estricto («dos juegos y luego cobran»), precio anual considerado alto, compras que no se restauraron, y **«quería pagar la app una sola vez, no una suscripción recurrente»** | Anecdótico (reseñas en App Store y agregador JustUseApp, vía resultados de búsqueda) | https://apps.apple.com/us/app/id1537964112 · https://justuseapp.com/en/app/1537964112/kids-learning-games-stories/reviews |
| Canticos | Sin queja localizada; el contenido gratis es limitado sin suscripción | HECHO según Common Sense Media | https://www.commonsensemedia.org/app-reviews/canticos-bilingual-preschool |

**Lectura (HIPÓTESIS):** hay señales de fricción con pruebas gratuitas, cancelaciones y muros de pago, lo que respalda el mensaje «sin mensualidades obligatorias» y la importancia de **restaurar compras** sin fallas. No prueba que los padres paguen más por compras únicas: eso lo mide EXP-E.

**Siguiente paso:** la muestra de 30 reseñas necesita que el fundador permita esos dominios en la red del entorno o que copie las reseñas a mano (sin nombres).

## 3. Nombre y marca (revisión preliminar; NO es dictamen legal)

- Una búsqueda web no encontró ninguna app infantil llamada «Little México» ni una marca obvia con ese nombre. Hay nombres parecidos en otros contextos (restaurantes y tiendas «Little Mexico»), así que el riesgo de confusión es posible.
- **PENDIENTE (fundador o abogado):** búsqueda en USPTO (clases 9, 41 y 28), en IMPI/MARCia, de dominios (.com, .app, .mx) y de nombres en App Store y Google Play.
- Mientras tanto, «Little México» es solo un nombre de trabajo. La landing lo dice.

## 4. Reglas de plataformas y privacidad (vigilar; no es asesoría legal)

| Tema | Hallazgo | Fuente | Implicación |
|---|---|---|---|
| COPPA (EUA) | Enmiendas vigentes desde el 23-jun-2025; cumplimiento obligatorio desde el 22-abr-2026; multas de hasta US$53,088 por violación | Hunton: https://www.hunton.com/privacy-and-cybersecurity-law-blog/coppa-rule-amendment-compliance-deadline-approaches · Finnegan: https://www.finnegan.com/en/insights/articles/coppas-amended-rule-is-now-in-full-effect-what-operators-need-to-know.html | Sin recopilar datos de menores, sin SDKs de terceros en la app infantil y con revisión legal antes del lanzamiento |
| Google Play Families | Anuncios solo mediante SDKs autocertificados; prohibida la monetización engañosa | https://support.google.com/googleplay/android-developer/answer/9893335 | No usar anuncios. Las compras van detrás del área adulta |
| Apple Kids Category | Sin envío de datos a terceros ni analítica o publicidad de terceros (Guidelines 1.3 y 5.1.4) | https://developer.apple.com/app-store/review/guidelines/ | Usar RevenueCat solo si se confirma que es compatible (evidencia anecdótica; PENDIENTE) |
| Meta Ads | En 2025 Meta eliminó exclusiones de segmentación detallada y consolidó opciones sensibles | MediaPost: https://www.mediapost.com/publications/article/408262/ · Social Media Today: https://www.socialmediatoday.com/news/meta-removes-detailed-targeting-exclusions-from-ad-campaigns/723389/ | Segmentar por ubicación, idioma y edad adulta. El propio creativo atrae a la audiencia correcta (no se segmenta por etnia) |
| México (LFPDPPP) | PENDIENTE revisar la versión vigente de la ley y su reglamento | — | El aviso de privacidad de la landing es un borrador |

## 5. Preguntas abiertas (para entrevistas y campaña)

1. ¿Qué pesa más en la compra: las raíces (A) o el español (B)?
2. ¿Prefieren pagar por mundo, por paquete o por suscripción? (EXP-E, `pay_pref`)
6. ¿Qué mundos eligen primero? (`worlds`, máx. 3)
3. ¿Su hijo de 3–5 años entiende audio en español sin apoyo?
4. ¿Qué usan hoy y qué les falta?
5. ¿Pagarían US$5 reembolsables por acceso anticipado?
