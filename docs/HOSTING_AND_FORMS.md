# Publicar la landing: hosting y formulario (comparación para A1 y A2)

**Estado:** investigación de escritorio (2026-12-17) para que decidas A1 (hosting y dominio) y A2 (formulario). **No se creó ninguna cuenta ni se publicó nada.** Las cifras vienen de documentación oficial cuando se indica; el resto se marca.

## Requisitos de Little México
- Sitio estático (`apps/landing/`, ~1 MB), sin trackers, sin cookies, con CSP estricta.
- Formulario solo para adultos: correo, interés, hasta 3 mundos, preferencia de pago, consentimientos. Sin datos de menores.
- Volumen esperado en la validación: decenas de registros, no miles.
- Costo $0 (salvo el dominio) y casi cero mantenimiento (4 h/semana).
- Doble opt-in deseable antes de enviar novedades.

## Hosting
| Opción | Costo | Límites relevantes | Tipo | Riesgos / notas |
|---|---|---|---|---|
| **Cloudflare Pages** | $0 | Peticiones a archivos estáticos ilimitadas; 500 builds/mes; 20,000 archivos por sitio | HECHO ([límites oficiales](https://developers.cloudflare.com/pages/platform/limits/), [changelog ene-2026](https://developers.cloudflare.com/changelog/post/2026-01-23-pages-file-limit-increase/index.md)) | No incluye formularios; hace falta un proveedor aparte. No activar Web Analytics. |
| **Netlify** | $0 | Hosting + **Forms gratis e ilimitados** en planes de créditos (cuentas nuevas) | HECHO ([changelog abr-2026](https://www.netlify.com/changelog/2026-04-14-pricing-updates-april-2026/), [docs de Forms](https://docs.netlify.com/manage/forms/usage-and-billing/)) | Planes heredados: 100 envíos/mes (fuente secundaria). Los datos los guarda Netlify (EUA): mencionarlo en el aviso de privacidad. |
| GitHub Pages | $0 | 1 GB, 100 GB/mes de ancho de banda (límite blando) | HECHO ([límites](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)) | Sus términos excluyen sitios cuyo fin principal sea comercial o SaaS: zona gris para una landing de un producto. **No recomendado.** Además exige subir el repo (push). |

## Formulario
| Opción | Costo | Límite | Tipo | Notas |
|---|---|---|---|---|
| **Netlify Forms** | $0 | Ilimitado (planes de créditos) | HECHO (arriba) | Sin script de terceros: el formulario HTML se envía al mismo dominio; la CSP queda casi igual. No hace doble opt-in por sí mismo. |
| Formspree | $0 | **50 envíos/mes** | HECHO ([límites](https://help.formspree.io/articles/account-management/account-limits)) | Suficiente para T1; requiere `connect-src` hacia formspree.io. |
| Tally | $0 | Ilimitado con «uso justo»; alojado en Europa; DPA disponible | Afirmación del propio proveedor ([precios](https://tally.so/pricing), [GDPR](https://tally.so/help/gdpr)) | Se incrusta como iframe o enlace: cambia el diseño y la CSP; difícil mantener nuestros campos y validación. |

## Recomendación definitiva (D-016; pasos exactos en docs/LAUNCH_GUIDE.md)
**Netlify para hosting y formulario (una sola cuenta).** Es lo más simple para 4 h/semana: un despliegue, sin scripts de terceros en la página y sin límite práctico de envíos. Cloudflare Pages + Formspree queda como alternativa si prefieres separar proveedores.

Estado de lo que faltaba (actualizado):
1. ✅ Modo `live` implementado solo en la carpeta de publicación (`tools/deploy/build_netlify.py`), probado con 7 E2E.
2. ✅ Aviso de privacidad del sitio publicado: responsable, contacto, datos, finalidad, Netlify (EUA), borrado. Falta tu revisión (y legal, recomendada).
3. ✅ Opción (a): en el sitio publicado no se ofrece la casilla de novedades; solo se contacta sobre la beta.
4. ⏳ Comprar el dominio (opcional; .com ≈ US$10–11/año en Cloudflare, ESTIMACIÓN) y conectarlo: tú, LAUNCH_GUIDE §1 y §4.

**Tú decides:** proveedor (A1/A2), dominio y quién es el responsable de datos que aparece en el aviso de privacidad.
