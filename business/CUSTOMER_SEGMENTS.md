# Segmentos y ofertas A/B

Estos perfiles son **hipótesis**, no personas reales. El comprador siempre es una persona adulta. La niña o el niño nunca es objeto de segmentación ni de captación.

## Ciudad piloto: Los Ángeles (DMA Los Ángeles)

**Decisión D-003.** Se eligió **una sola** ciudad, porque el brief (§4) lo pide cuando el presupuesto no permite comparar de forma útil: US$600 de la primera prueba no alcanzan para comparar dos ciudades × dos mensajes.

| Criterio | Los Ángeles | Houston |
|---|---|---|
| Audiencia absoluta | La más grande de EUA: 5.8 M de hispanos, 74% de origen mexicano (Pew, dato antiguo) | Unos 2.07 M de hispanos en Harris County (ACS 2023) |
| Estado | California: 35% de los inmigrantes mexicanos (MPI) | Texas: 22% |
| Generaciones | Mucha 2.ª y 3.ª generación (HIPÓTESIS, coherente con una migración más antigua) | Más inmigración reciente (HIPÓTESIS) |
| CPC | Posiblemente más caro (HIPÓTESIS) | Posiblemente más barato (HIPÓTESIS) |

Se eligió LA por tamaño y por un perfil generacional que encaja con el segmento A. **Riesgo:** CPC alto. **Alternativa:** Houston, como segunda prueba si el CPC de LA supera US$1.50 en los primeros US$150 (regla en VALIDATION_PLAN.md).

## Oferta A — Raíces (50% del esfuerzo)

- **Para:** madres, padres y familiares adultos con peques de 3 a 5 años que crecen en EUA; en casa se habla sobre todo inglés o se alternan los dos idiomas.
- **Promesa (futuro, concepto):** «Un pedacito de México, dondequiera que crezcan tus hijos» / *"A little piece of Mexico, wherever your kids grow up."*
- **Prueba de valor:** el pueblito (casas de colores, plaza, piñata) y la lotería imprimible para jugar en familia.
- **Landing:** `?msg=roots` (alias antiguo `?v=a`).

## Oferta B — Español jugando (35% del esfuerzo)

- **Para:** familias bilingües o multiculturales con un peque que empieza a hablar español o solo lo entiende.
- **Promesa (futuro, concepto):** «Primeras palabras en español, jugando en un México mágico» / *"First words in Spanish, playing in a magical Mexico."*
- **Prueba de valor:** 16 palabras ilustradas con audio (futuro) y la lotería ES/EN.
- **Landing:** `?msg=spanish` (alias antiguo `?v=b`).

## Lo que comparten A y B (requisito del brief)

Las dos usan el **mismo catálogo, los mismos precios y la misma landing**; solo cambian el titular y el creativo. Precios (modelo v2, compra única) desde `business/catalog/catalog.json`: mundo gratis / US$4.99 por mundo / paquetes de US$8.99 a US$39.99, todos HIPÓTESIS. Los mensajes `edu` y `nofee` y las ofertas viven en `business/experiments/experiments.json` (EXP-A…E).

Los segmentos C (abuelos) y D (docentes) quedan **fuera** de la validación de 14 días.

## Objeciones por validar y respuesta honesta actual

| Objeción | Respuesta en la landing |
|---|---|
| «Ya usamos YouTube» | Sin anuncios, actividades cortas y juego en familia (aún sin probar) |
| «No entiende español» | Visual, con audio corto y apoyo en inglés para adultos; se validará |
| «Otra suscripción» | Sin mensualidades obligatorias: mundo gratuito y pago único por mundo o paquete |
| «¿Pago dos veces si ya tengo un mundo?» | La tienda parental muestra qué es nuevo y recomienda individuales si conviene (FAQ) |
| «Privacidad» | Sin cuentas infantiles ni rastreo; la landing no recopila nada |
| «Tiempo de pantalla» | Actividades de 1–3 minutos, límites para adultos y retos fuera de la pantalla |
