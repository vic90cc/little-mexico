# Guía de publicación: landing en Netlify + dominio en Cloudflare

**Para:** el fundador. **Tiempo:** unos 60–75 min la primera vez. **Costo:** $0 en Netlify; el dominio cuesta lo que cobre el registro (.com ≈ US$10–11/año, ESTIMACIÓN; Cloudflare lo vende al costo, sin margen; ver el precio exacto antes de pagar).

Hacer estos pasos **es** dar las aprobaciones A1 (hosting y dominio) y A2 (captar datos reales). Nada de esto lo hace Claude.

Decisión: Netlify para hosting y formulario (D-016); dominio en Cloudflare Registrar. Comparación: docs/HOSTING_AND_FORMS.md.

---

## 0. Antes de empezar (5 min)
- [ ] Decide el **nombre del responsable** de los datos (tu nombre o el de tu empresa) y un **correo de contacto** para dudas y borrado (idealmente uno nuevo del proyecto, no tu correo personal).
- [ ] Decide si usarás **dominio propio** (recomendado para anuncios) o, para empezar sin gasto, la dirección gratuita `https://<nombre>.netlify.app`.
- [ ] Ten a mano la Mac con el repositorio actualizado.

## 1. Comprar el dominio (opcional, 10 min, gasto)
1. Crea una cuenta en https://dash.cloudflare.com (gratis).
2. Menú **Domain Registration → Register Domains**. Busca el nombre (p. ej. `littlemexico.app` o similar; antes haz la búsqueda de marca).
3. Revisa el precio anual y la renovación, y paga. Anota el gasto en `business/finops/expenses.csv` (fecha, concepto, USD, tipo de cambio, MXN, aprobación).
4. No toques nada más en Cloudflare todavía.

## 2. Generar la carpeta publicable (5 min)
1. Edita `deploy/site.config.json`:
   - `controller`: el responsable (paso 0).
   - `contact_email`: el correo de contacto.
   - `site_url`: `https://tudominio.com` (o `https://<nombre>.netlify.app` si no compraste dominio). Sin `/` al final.
2. En la terminal, desde la carpeta del repositorio:
   ```bash
   python3 tools/deploy/build_netlify.py
   ```
   Si falta un dato, el script lo dice y no genera nada.
3. Resultado: la carpeta `dist/netlify/` (y un ZIP con lo mismo).
4. Revisión rápida en tu Mac: `python3 -m http.server -d dist/netlify 8090` y abre `http://localhost:8090/?lang=es`. El aviso de privacidad debe mostrar tu responsable y tu correo. (El envío del formulario solo funciona ya publicado en Netlify.)

## 3. Publicar en Netlify (15 min)
1. Crea una cuenta en https://app.netlify.com (plan gratuito). Las cuentas nuevas usan planes de créditos, donde los formularios son gratuitos e ilimitados (https://www.netlify.com/changelog/2026-04-14-pricing-updates-april-2026/).
2. Abre https://app.netlify.com/drop y **arrastra la carpeta `dist/netlify`** (la carpeta, no el ZIP). Netlify publica los archivos tal cual, sin compilar (https://docs.netlify.com/start/get-started-with-drop/).
3. Te dará una dirección aleatoria `https://<algo>.netlify.app`. En **Project configuration → General → Project details → Change project name**, ponle un nombre (p. ej. `littlemexico-beta`).
4. **Formularios:** abre la sección **Forms** del proyecto. Si aparece el botón **Enable form detection**, actívalo. Después vuelve a desplegar (paso 3.6), porque Netlify detecta los formularios al desplegar (https://docs.netlify.com/manage/forms/setup/).
5. Si no compraste dominio y el nombre del paso 3.3 cambió tu dirección: pon esa dirección en `site_url`, repite el paso 2 y vuelve a desplegar.
6. **Volver a desplegar:** en **Deploys**, arrastra de nuevo la carpeta `dist/netlify` a la zona de arrastre.
7. En **Forms** debe aparecer el formulario **`beta-padres`**.
8. **Avisos por correo:** en **Project configuration → Notifications → Emails and webhooks → Form submission notifications**, agrega una notificación por correo al correo de contacto del proyecto para el formulario `beta-padres`.

## 4. Conectar el dominio (15 min; solo si hiciste el paso 1)
1. En Netlify: **Domain management → Add a domain** y escribe tu dominio. Elige la opción de DNS externo (no muevas los DNS a Netlify).
2. En Cloudflare: **tu dominio → DNS → Records**, agrega:
   - `CNAME` · nombre `@` · destino `<nombre>.netlify.app` · **Proxy desactivado (nube gris, «DNS only»)**.
   - `CNAME` · nombre `www` · destino `<nombre>.netlify.app` · **DNS only**.
   Cloudflare permite CNAME en la raíz (CNAME flattening).
3. Vuelve a Netlify. En **Domain management → HTTPS** espera a que el certificado quede activo (minutos a unas horas) y verifica que `https://tudominio.com` abra la landing.
4. Si `site_url` no era ya tu dominio, corrígelo, repite el paso 2 y vuelve a desplegar.

## 5. Prueba final antes de anunciar (10 min)
- [ ] Abre `https://tudominio.com/?lang=es&msg=roots` en el teléfono. Envía un registro con **tu propio correo** eligiendo 2 mundos.
- [ ] Haz lo mismo con `?lang=en&msg=spanish`.
- [ ] En Netlify → **Forms → beta-padres** aparecen los 2 envíos, con `msg`, `offer`, `worlds` y `utm_campaign`. Te llegó el aviso por correo.
- [ ] **Borra** esos 2 envíos de prueba (en el detalle de cada envío).
- [ ] No aparece la franja roja «Configuración incompleta» ni la de «VISTA PREVIA».
- [ ] Vista previa del enlace en Meta: pega la URL en https://developers.facebook.com/tools/debug/ y verifica imagen y título.
- [ ] Prueba cada URL de anuncio de `MUSE_CAMPAIGN_KIT/03_URLS.csv` (cambia `{DOMINIO}`): el titular cambia según `msg`.

## 5b. Si el formulario muestra «No pudimos registrarte» (D-037)
- **Causa raíz encontrada:** con el sitio **privado** (protegido), la landing enviaba el formulario sin la cookie de acceso (`credentials: "omit"`). Netlify lo rechazaba con 401 y no se guardaba nada. Se corrigió en el ZIP de 2026-12-17 (`credentials: "same-origin"`).
- El mensaje ahora muestra el código de error, por ejemplo «(401)» o «(404)»:
  - **401:** el sitio sigue protegido y el navegador no tiene acceso. Vuelve a entrar con la contraseña o la cuenta, o desactiva la protección.
  - **404:** Netlify no detectó el formulario en ese despliegue. Revisa Forms → `beta-padres` y vuelve a desplegar.
- Si aún falla con el sitio privado, haz la prueba con el sitio **público** un momento. Para la campaña tendrá que ser público de todos modos.
- Revisa también **Forms → beta-padres → Spam**: los envíos marcados como spam no aparecen en «Verified».

## 6. Operación semanal (≈ 15 min)
1. **Forms → beta-padres → Download as CSV**. Guarda el archivo **fuera del repositorio** o en `private/` (ignorado por git). Nunca lo subas.
2. Pasa a `business/analytics/experiment_metrics.csv` **solo totales** por anuncio y día (leads, selecciones de mundos). Nada de correos.
3. Marca como spam o borra envíos basura.
4. **Solicitudes de borrado:** si alguien escribe al correo de contacto, borra su envío en Netlify en cuanto puedas (meta: 5 días hábiles) y respóndele.
5. Al terminar la beta: descarga el CSV para tu archivo privado si lo necesitas y **borra todos los envíos** de Netlify, como dice el aviso de privacidad.

## 7. Cómo despublicar o volver atrás
- **Volver a la versión anterior:** Netlify → **Deploys** → elige una publicación anterior → **Publish deploy**.
- **Despublicar todo:** **Project configuration → General → Danger zone → Delete project**. Borra antes los envíos si ya no los necesitas.

## Lo que esta guía NO activa
- La reserva de US$5 (requiere A5).
- El envío de novedades (no hay doble opt-in; la casilla está oculta en el sitio publicado).
- Ningún pixel ni analítica (prohibidos por la regla de seguridad infantil).

**Limitación:** los nombres de menús de Netlify y Cloudflare cambian con frecuencia. Si un menú no coincide, busca la opción con el mismo nombre en la documentación enlazada. Revisión legal del aviso de privacidad: sigue PENDIENTE (riesgo bajo para un formulario de adultos, pero no es asesoría legal).
