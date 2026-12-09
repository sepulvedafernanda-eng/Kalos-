# Pruebas de la segunda iteración

Fecha: 4 de diciembre de 2026, hora de Chile. Rama `redesign/kalos-v2`, PR #1.

## Verificación estructural y de publicación

- Generación de 21 documentos HTML. 544 enlaces y recursos internos sin errores. También se verifican los archivos de `srcset`.
- Títulos y descripciones individuales, un H1 por página, canonical y Open Graph. Sitemap XML válido; páginas de productos incluidas.
- JSON-LD válido y hashes autorizados por la CSP. No se habilitan `unsafe-inline` ni `unsafe-eval`.
- Cuatro pruebas de regresión en copias temporales: cursos/SENCE no confirmados ocultos; estudios con estado visible solo si están aprobados; casos e indicadores sujetos a evidencia; reversión de noindex de preview a indexación de producción.
- Sintaxis de JavaScript comprobada con Node. Sitio sin dependencias frontend.
- GitHub Actions ejecutó correctamente las verificaciones y la primera auditoría Lighthouse. No se fusiona el PR.

## Navegador y conversión

Chrome real. Inicio, formación, SeremiOK y contacto comprobados a 320, 768 y 1440 píxeles efectivos: el ancho del documento coincide con el viewport. Se conservan resultados en `docs/responsive-iteracion-2.json`.

El menú móvil abre, permite desplegar Consultoría y navegar a Auditorías; en destino vuelve cerrado. Escape cierra el desplegable y devuelve el foco a su activador. Las preguntas frecuentes usan `details/summary` nativos. Se mantiene navegación sin JavaScript mediante estilos de mejora progresiva.

- Auditorías → cotización: propósito `cotizacion` y servicio `auditorias` preseleccionados.
- Landing SeremiOK → formulario: propósito `demo`, servicio `seremiok` y campos UTM de prueba presentes. Se conserva la ruta de la landing durante la sesión.
- Formación → Ciberseguridad: estado de filtro y CTA incluyen la categoría. Sin cursos ficticios; el estado vacío propone una consulta.
- Formulario vacío bloqueado por validación nativa. Datos de prueba completos: la vista local informa que no hay backend, sin simular recepción.
- Seleccionar KalosTasks y demostración actualiza el mensaje WhatsApp con ambos datos.

## Recepción real en Netlify

La detección de formularios estaba desactivada y se habilitó en la cuenta existente. El nuevo Deploy Preview procesó el formulario `solicitud-comercial`.

Se envió una solicitud técnica con datos ficticios (`qa@example.com`), identificada como `QA-KALOS-V2-20261204`, desde el Deploy Preview. El navegador llegó a `/gracias/`. En Netlify se verificó **una solicitud recibida** con nombre de prueba, propósito `demo`, servicio `seremiok`, mensaje y consentimiento. No se envió una consulta a producción ni se configuró un destinatario de correo.

Netlify informa que la protección adicional mediante honeypot está habilitada. Se realizó un POST de prueba adicional con `bot-field` completado, identificado como `QA-BOT-KALOS-V2-20261204`; la respuesta HTTP fue 200, por lo que se comprobó después que no apareció en la lista de solicitudes verificadas, que conservó únicamente la solicitud técnica legítima. Esta prueba comprueba el filtro observado, no garantiza la eliminación de todo spam.

Las capturas de evidencia se conservan como entregables locales, fuera del repositorio público, para evitar publicar metadatos de la cuenta.

## Lighthouse

La ejecución local de Lighthouse no pudo iniciar Chrome desde el entorno restringido. Se ejecutó la auditoría real en GitHub Actions, con Chrome del runner y Lighthouse 12.6.0, sobre el sitio estático servido localmente en ese runner; no es una medición de la red de Netlify.

Primera medición del inicio, commit `c75e137`: rendimiento **92**, accesibilidad **100**, buenas prácticas **100**, SEO **100**. [Ejecución verificable](https://github.com/sepulvedafernanda-eng/Kalos-/actions/runs/47457606144).

La auditoría encontró un nombre accesible que no coincidía con el texto visible y oportunidades de entrega de imágenes. Se ajustaron las etiquetas y se incorporaron variantes WebP responsivas. La ejecución final del commit `f722a7f` obtuvo **100 en rendimiento, accesibilidad, buenas prácticas y SEO del inicio**. Contacto y Formación obtuvieron **100 en accesibilidad, buenas prácticas y SEO**. La discrepancia entre texto visible y nombre accesible ya no aparece. [Ejecución final](https://github.com/sepulvedafernanda-eng/Kalos-/actions/runs/47458464555); resumen en `docs/lighthouse-iteracion-2.json`.

Un puntaje de accesibilidad no certifica conformidad WCAG completa. Falta validación con usuarios, lector de pantalla y dispositivos físicos. Core Web Vitals requieren datos de campo. El servidor de prueba del runner no aplica compresión ni caché de Netlify.

## HTTPS, indexación y seguridad

Deploy Preview confirmado con estado exitoso y HTTP 200 en inicio, contacto, SeremiOK y landing de asesoría SEREMI. Meta robots y cabecera `X-Robots-Tag` indican noindex en el preview. La prueba de regresión demuestra que las páginas principales recuperan indexación en el build normal; gracias y las landings conservan noindex intencional.

Se mantienen cabeceras CSP, HSTS, X-Content-Type-Options, X-Frame-Options y política de permisos. No hay claves, píxeles publicitarios, gestores de etiquetas ni webhooks en cliente.

La consola del navegador con extensiones incluye mensajes ajenos de Zotero; el preview puede bloquear la barra incrustada de Netlify mediante la CSP restrictiva. Estos mensajes no se resuelven debilitando la protección del sitio. La revisión final de consola del inicio del preview con la barra de Netlify oculta devolvió cero mensajes de error o advertencia. Para una revisión visual limpia se usa el parámetro documentado `?ntl-drawer-state=hidden`, sin debilitar la CSP ni cambiar permisos de la cuenta.

## Integraciones pendientes

Recepción en Netlify verificada. Pendientes: notificación automática al destinatario que confirme la titular; CRM/n8n; agenda con confirmación real; configuración de analítica/publicidad y consentimiento; verificación de Search Console. No se activan herramientas comerciales nuevas.

## Cierre

Se confirmó que `main` permanece en `36049342f88477799c77fffd341f52414a2fbc72`. La versión de código verificada es `f722a7fa1e36217b5fba73ffe25be31ab76c7ea7`, con Deploy Preview exitoso. Los registros técnicos finales se agregan mediante un commit documental sin reconstruir ni publicar el sitio.
