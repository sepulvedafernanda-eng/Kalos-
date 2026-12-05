> Registro histórico de la primera iteración. Para el estado actual, consultar `docs/ITERACION-2.md` y `docs/PRUEBAS-ITERACION-2.md`.

# Resultados técnicos — primera versión

Fecha de revisión: 4 de diciembre de 2026 (Chile).

## Ejecutado

- Generación completa con Python estándar: correcta.
- `python3 scripts/verify.py`: 12 documentos HTML y 317 enlaces/recursos internos verificados; cero destinos o anclas faltantes.
- Títulos y descripciones únicos, un H1 por página, JSON-LD válido y autorizado por hashes CSP, sitemap XML parseable, imágenes con atributo alt.
- Campos comerciales y marcadores de Netlify Forms presentes. Consentimiento obligatorio y honeypot incluidos.
- Protección de preview: generación con `--preview`, verificación y reconstrucción normal completadas.
- Servidor HTTP local: inicio devuelve HTTP 200.
- Chrome real, viewport móvil de 390 × 844: menú abre, enlaces se muestran y navegación a Contacto funciona; menú vuelve cerrado en destino.
- Formulario: envío vacío bloqueado por validación nativa; se completaron campos con datos ficticios y consentimiento. Envío local muestra la advertencia correcta y no intenta remitir la solicitud.
- Inicio en 768 × 1024 y 1440 × 1000: imagen cargada y ancho de documento igual al viewport. Contacto en 390 px: ancho 390, sin desborde horizontal.
- Capturas guardadas de escritorio y página completa móvil.
- Consola revisada: mensajes de error observados corresponden a extensión Zotero (`chrome-extension://`); no se observaron errores propios del sitio en ese registro.
- Paquete estático completo: aproximadamente 373 KB sin compresión; fotografía WebP: 201 KB. No hay dependencias frontend.

## Límites y pendientes

No se ejecutó Lighthouse ni axe: no se reportan puntajes inventados ni certificación WCAG 2.2 AA. Falta auditoría automática y revisión completa de accesibilidad con teclado y lector de pantalla. La revisión responsive no sustituye pruebas en dispositivos físicos y otros navegadores.

No se enviaron solicitudes al sitio de producción. Falta prueba integral en Netlify Preview con Forms habilitado: recepción, notificación, ruta de confirmación y manejo de errores del proveedor. Se comprobaron cabeceras HTTP del preview: CSP, HSTS, protección de marcos, MIME y noindex presentes. Falta medir Core Web Vitals y Lighthouse sobre HTTPS. Se prepararon hooks de conversión sin activar proveedores; no hay reserva de calendario confirmada.

Los enlaces externos conservan contactos del código base; no se enviaron mensajes por WhatsApp ni correo. El borrador de privacidad y las credenciales comerciales requieren revisión del titular antes de publicar.

## Deploy Preview

GitHub Actions completó correctamente el workflow Static website checks. Netlify reportó despliegue exitoso: https://deploy-preview-1--kalos-consultora.netlify.app/. Se verificaron HTTP 200 en inicio, contacto, consultoría, tecnología, gracias, sitemap, JavaScript e imagen WebP. Los marcadores data-netlify siguen presentes en el HTML recibido; no se pudo confirmar el procesamiento del formulario por Netlify. Hay que habilitar y comprobar Forms desde la cuenta de Netlify. No se verificó recepción ni notificación con un envío real. La rama main permanece en el commit base.
