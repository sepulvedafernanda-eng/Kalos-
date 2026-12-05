> Registro histórico de la primera iteración. Para el estado actual, consultar `docs/ITERACION-2.md` y `docs/PRUEBAS-ITERACION-2.md`.

# KALOS v2 — Diagnóstico, arquitectura y operación

Fecha: 4 de diciembre de 2026. Base: commit `3604934`. Rama: `redesign/kalos-v2`.

## Diagnóstico del sitio anterior

Se revisó el repositorio público `sepulvedafernanda-eng/Kalos-` y se confirmó una respuesta HTTP 200 de https://kalos-consultora.netlify.app/. La auditoría detallada corresponde al código de la revisión base; no se verificó que el despliegue publicado use exactamente ese commit.

**Mantener:** HTML/CSS estáticos, Netlify con carpeta `site`, fuentes locales, logo existente, WhatsApp +56 9 8769 5102, correo sepulveda.fernanda@gmail.com y LinkedIn profesional. Mantener el perfil de Fernanda Sepúlveda, experiencia de más de 14 años y los servicios complementarios mediante partners. Las credenciales se transcriben del sitio/repo: no se verificaron diplomas ni registros externos.

**Mejorar:** página única con navegación por anclas, titulares extensos en mayúsculas, concentración de servicios y CTA poco diferenciados. Faltaban páginas individuales, formulario, confirmación, sitemap, metadatos por servicio y una presentación diferenciada de tecnología. No había menú móvil desplegable. La política CSP anterior prohibía scripts y formularios: adecuada al sitio anterior, incompatible con las nuevas funciones.

**Eliminar/reemplazar:** repetición del logo en base64 (ahora archivo local), sobrecarga de tarjetas homogéneas y afirmaciones comerciales no verificadas. No se agregaron clientes, cifras de resultados, testimonios ni certificaciones de la empresa.

**Seguridad:** conservar CSP restrictiva, HSTS, protección contra marcos y MIME sniffing, política de permisos y fuentes locales. Habilitar únicamente scripts propios, conexión y formularios al mismo origen. JSON-LD autorizado mediante hashes SHA-256 regenerados. Sin secretos, cookies de marketing o servicios pagos nuevos.

**Rendimiento:** mantener cero dependencias frontend y compilar con biblioteca estándar de Python. La imagen principal es WebP local, prioritaria y con dimensiones; el resto del sitio usa texto y logo. No hay imágenes fuera de pantalla adicionales que requieran lazy loading. No hay videos, librerías de animación ni llamadas a terceros durante la carga.

## Propuesta visual implementada

Azul #0B1F3A y #23466B, gris #F4F6F9, blanco y acento dorado #B79A65. Inter local, titulares en caja normal, composición editorial con fotografía y filas de servicios. Se alternan bloques claros y azul profundo para jerarquizar tecnología. Se conservó el logo original. Monograma tipográfico para la directora: no se inventó una fotografía personal. Diseño adaptable, foco visible, enlace de salto, menú con estado accesible y reducción de movimiento.

## Arquitectura

- `/`: propuesta de valor, credenciales, servicios, tecnología, cinco etapas de metodología, industrias y dirección técnica.
- `/nosotros/`: enfoque, perfil y partners estratégicos.
- `/consultoria/`, `/auditorias/`, `/capacitacion/`, `/asuntos-regulatorios/`: alcance y llamada a cotizar.
- `/tecnologia/`: SeremiOK, KalosTasks y servicios digitales. Sin afirmar funcionalidades específicas o disponibilidad no verificadas.
- `/recursos/`: orientación inicial y punto de entrada al futuro blog. No presenta publicaciones ficticias.
- `/contacto/`: solicitud de diagnóstico, cotización y consulta tecnológica; coordinación de reuniones por WhatsApp.
- `/gracias/`, `/privacidad/`, `404.html`.

Casos de éxito: componente generado desde `content/cases.json`, vacío por defecto. Solo renderiza registros con `approved: true` y `source` no vacío. Requiere revisión humana de la evidencia y autorización antes de marcar aprobado. Campos: `title`, `summary`, `result` opcional, `testimonial` opcional, `source`, `approved`. Los textos se escapan al generar. No mostrar el origen privado de la evidencia en el sitio.

## Actualización de contenidos

1. Editar textos y lista `services` en `scripts/build.py`; `shell` centraliza cabecera, pie, SEO y datos estructurados. `nav` centraliza navegación. Las páginas generadas se versionan para poder previsualizar sin herramientas adicionales.
2. Editar estilos en `site/styles.css`, comportamiento en `site/app.js` y casos aprobados en `content/cases.json`.
3. Ejecutar `python3 scripts/build.py`, luego `python3 scripts/security.py`, luego `python3 scripts/verify.py`.
4. Para revisar: `python3 -m http.server 8080 --directory site` y abrir http://localhost:8080/.
5. No editar solo los HTML generados: el siguiente build los reemplaza. No requiere Node, npm ni dependencias Python externas.
6. Si cambia el dominio, actualizar `BASE` en `scripts/build.py`, reconstruir y revisar canonical, OG y sitemap.

La fotografía fue descargada de Unsplash: https://images.unsplash.com/photo-1577219491135-ce391730fb2c y convertida a WebP. Es ilustrativa, no representa al equipo de KALOS ni a un cliente. Revisar su adecuación visual y conservar la referencia de origen antes de publicación comercial. El logo y las fuentes proceden del repositorio anterior.

## Formularios y datos

Un único formulario Netlify `solicitud-comercial` contiene todos los campos comerciales y un selector de propósito. Las llamadas a diagnóstico/cotización preseleccionan `tipo` mediante parámetros permitidos. Contiene honeypot, validación nativa, límites de longitud, consentimiento obligatorio sin marketing y alternativa de correo/WhatsApp.

El POST AJAX va al mismo origen y solo redirige a `/gracias/` tras una respuesta exitosa. Si falla, muestra un mensaje y permite reintentar. Sin JavaScript se conserva POST nativo. En localhost se informa que no hay backend: nunca se simula el envío. No se guardan solicitudes en localStorage ni se agregan datos personales a eventos de analítica.

Antes de usar públicamente: habilitar detección de Forms en Netlify, confirmar que reconoce el formulario, configurar destinatarios, revisar límites/cuotas del plan y ejecutar una prueba integral de recepción. No se activó un plan de pago. Honeypot y filtrado del proveedor reducen spam, sin garantizar su eliminación. Agregar controles adicionales solo si el tráfico lo requiere.

La política de privacidad es un borrador operativo. La empresa debe confirmar identidad jurídica/contacto, base de tratamiento, proveedor, plazo de conservación, procedimientos y condiciones aplicables antes de publicar. No constituye una validación legal.

## Conversiones e integraciones pendientes

`site/app.js` emite `CustomEvent('kalos:conversion')` en memoria, sin almacenamiento ni envío de datos. Eventos preparados: `whatsapp_click`, `service_interest`, `form_success`, `quote_request`, `diagnostic_request`, `meeting_request`. `form_success` y solicitud se emiten solo tras respuesta exitosa del backend. El clic de reunión representa una solicitud: **no** una reserva confirmada.

- GA4/GTM/Meta: sin IDs inventados ni scripts activos. Incorporar un adaptador suscrito al evento solo después de configurar consentimiento; revisar CSP para los dominios estrictamente necesarios.
- Search Console: verificar propiedad con el método elegido y enviar `/sitemap.xml` después de aprobar publicación.
- WhatsApp Business: enlace conservado; API, cuenta y automatizaciones pendientes.
- Google Calendar: coordinación manual disponible; falta calendario/link autorizado o integración de disponibilidad. Emitir `meeting_confirmed` únicamente con confirmación real del proveedor.
- n8n/CRM: conectar Netlify Forms mediante webhook de servidor. Mantener URL secreta/tokens fuera del cliente y deduplicar registros en destino. No se configuró endpoint externo.
- Blog, cursos, recursos descargables, portal y SaaS: arquitectura extensible; requieren contenidos, alcance, accesos y backend propios. No se agregaron accesos ficticios.

## Netlify y aprobación

`netlify.toml` conserva `site` como publicación. Build: Python para generar páginas y hashes. Deploy Preview y branch deploy aplican `noindex,nofollow` y `X-Robots-Tag`. El dominio canonical sigue apuntando al dominio existente. No cambiar la rama de producción ni fusionar hasta aprobación. Las vistas de prueba de Netlify no son privadas por el mero hecho de ser previews; no subir información confidencial.

La compatibilidad con Firebase se conserva con las mismas cabeceras, pero Forms es exclusivo de Netlify: requiere otro backend si cambia el hosting. Ninguna modificación fue desplegada a producción por este trabajo.
