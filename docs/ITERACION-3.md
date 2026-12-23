# KALOS Web 2.0 — Conversión comercial y marketing

Trabajo sobre `redesign/kalos-v2`, PR #1. Sin fusionar ni desplegar en producción. Se conservan la arquitectura estática, el generador y los componentes de la segunda iteración. La foto principal ya era de inspección industrial: se verifica su continuidad y la ausencia del chef.

## Contacto y campañas

Tres alternativas: **Agendar reunión exploratoria**, cotización mediante formulario y WhatsApp. Duración inicial propuesta: 20 minutos. Sin URL de reservas confirmada, el botón coordina por WhatsApp y no anuncia una reserva confirmada.

El mismo componente `scripts/commercial.py` genera el formulario de Contacto y de las seis landings. Obligatorios: nombre, empresa, servicio, consentimiento y al menos correo válido o teléfono válido. Cargo, rubro y mensaje son opcionales. La validación del navegador y las reglas puras usan mensajes específicos y atributos accesibles. Sin JavaScript aparece un campo nativo obligatorio de contacto alternativo; Netlify conserva el POST nativo. La validación entre campos en servidor se prepara en el normalizador, pero no se ha instalado como función activa: Netlify Forms no sustituye esa validación de negocio.

Las landings conservan sus rutas y suman problema, destinatarios, alcance, beneficios, entregables, FAQ, experiencia profesional verificable, formulario, agenda y WhatsApp contextual. No se incorporan testimonios, clientes ni acreditaciones nuevas. Se mantienen noindex para evitar duplicar las páginas SEO principales.

El formulario preselecciona servicio y propósito desde valores permitidos. Las campañas tienen ese contexto ya generado en HTML, incluso sin parámetros. Se mantiene honeypot y se impide doble envío mientras hay una petición en curso o un envío completado. Ante error permite reintentar conservando la identidad de la solicitud y los campos.

## Recepción, pruebas y agradecimiento

En JavaScript, solo se confirma tras respuesta exitosa del POST a Netlify. Si la detección de Forms no procesó el HTML, el formulario muestra una alternativa de contacto. Localhost informa que no envió. No hay éxito simulado.

En Deploy Preview y branch deploy, `submission_kind=test`. Solo el contexto Netlify `production` genera solicitudes reales por defecto; `?prueba=1` permite marcarlas como prueba. El cliente no permite convertir el preview en real mediante query. El campo es un clasificador operativo, no una prueba de confianza: el futuro servidor debe contrastar el entorno con metadatos verificados.

La confirmación guarda únicamente ID, instante y tipo de prueba en la sesión, sin nombre/contacto. `/gracias/` muestra éxito cuando encuentra ese comprobante de una respuesta procesada en la pestaña; una visita directa a la URL no anuncia que recibió datos. Si el almacenamiento no está disponible, la confirmación permanece en la página del formulario. La página de agradecimiento nunca emite conversiones.

No se pueden evitar todos los duplicados de almacenamiento usando solo Netlify Forms: por ejemplo, un corte de conexión puede ocurrir después de recibir un POST. El `lead_id` estable permite que el futuro CRM aplique una clave única/upsert. Sí se previenen los dobles clics y las conversiones repetidas de una misma solicitud.

## Configuración central

`content/settings.json` es la fuente única. `scripts/build.py` emite `site/config.js` con configuración pública (nunca secretos).

- `booking.appointment_url`: URL HTTPS real copiada de la agenda de Google Calendar; null por defecto. Solo se admiten hosts oficiales `calendar.google.com` y `calendar.app.google`.
- `booking.proposed_duration_minutes`: propuesta inicial 20. Al crear la agenda, configurar la misma duración en Google Calendar.
- `marketing.enabled`: false.
- `marketing.analytics_owner`: none; elegir **solo uno** entre ga4 y gtm al integrar el adaptador.
- `marketing.ga4.measurement_id`, `gtm.container_id`, `meta.pixel_id`: null. Ningún identificador inventado.
- `marketing.campaign_ids`: mapa de slug de landing a identificador confirmado; vacío. Se incorpora al formulario, nunca se deduce uno ficticio.
- `privacy.consent_version`: versión del consentimiento de tratamiento y de las preferencias.

La configuración no carga herramientas automáticamente. Hace falta implementar/revisar el adaptador correspondiente, su CSP y su consentimiento. Esta versión conserva todas las integraciones externas desactivadas.

## Consentimiento y medición

El consentimiento de tratamiento del formulario es obligatorio y **distinto** de la autorización opcional de medición. El pie compartido permite guardar/rechazar preferencias de analítica y publicidad; por defecto ambas son false. Solo se guarda esa elección/versionado en localStorage. El rechazo no impide contactar a KALOS. No se envían eventos históricos al aceptar posteriormente.

El bus `kalos:conversion` trabaja en memoria y filtra todos los campos. No transmite nombre, empresa, correo, teléfono, mensaje, ID de prospecto, URL libre ni UTM a analítica. Los adaptadores futuros reciben únicamente nombre de evento, servicio permitido, propósito permitido y canal. Para emitir hacia proveedores hacen falta configuración activa, identificador válido, consentimiento específico y un adaptador instalado. Los previews no transmiten a adaptadores aunque alguien configure IDs.

| Evento | Disparador y protección |
| --- | --- |
| whatsapp_click | Clic real; rebote de 600 ms por control. Un botón de agenda que abre WhatsApp identifica ambos hechos, sin generar prospecto. |
| form_start | Primera edición de un formulario, una vez por lead_id. |
| generate_lead | Solo una respuesta exitosa de una solicitud real; una vez por lead_id. Las pruebas quedan excluidas. |
| booking_click | Clic en la agenda o su alternativa de WhatsApp. No confirma reunión. |
| booking_confirmed | Reservado para una integración de servidor que verifique una reserva real. No puede emitirse con el bus público del navegador. No está activo. |
| demo_request | Solicitud real de demostración recibida, una vez por lead_id. No se cuenta además de generate_lead como otro prospecto. |

`site/marketing-core.js` contiene las reglas puras y las pruebas están en `tests/marketing.test.cjs`. El ledger de deduplicación de sesión contiene nombres de evento e IDs aleatorios, sin datos de contacto. El futuro CRM debe deduplicar por `lead_id`; cada plataforma debe tratar generate_lead como la única conversión principal si corresponde.

## UTM y futuro CRM/n8n

Se conservan en la sesión source, medium, campaign, content, term y ruta de entrada sin query; se adjuntan al formulario bajo su consentimiento de tratamiento. Se rechazan UTM con apariencia de correo, URL, marcado o caracteres de control. Los UTM pueden contener etiquetas introducidas por terceros: no deben contener datos personales. No se transmiten mediante eventos de analítica. Se eliminan de la sesión al confirmar el envío.

Contrato: `content/lead.schema.json`. Normalizador offline: `scripts/normalize_lead.py`, que lee JSON desde stdin y no ejecuta llamadas de red. Campos: versión, UUID de prospecto, fecha recibida con zona horaria, nombre, empresa, contacto, servicio, propósito, canal, ID del proveedor, landing, UTM/campaña, estado comercial, próximo seguimiento nullable, indicador de prueba y consentimiento.

Flujo futuro: Netlify verified submission → endpoint autenticado en servidor → normalización/validación → rechazo de pruebas y spam → upsert por lead_id → CRM → próximo seguimiento. El normalizador exige contexto de despliegue verificado; sin él trata el registro como prueba. Para envíos sin JS genera un ID determinista a partir del ID confiable de Netlify. No instalar un webhook que confíe solo en valores del cliente. Guardar tokens y URL privada en variables de entorno del servidor, nunca en settings.json/config.js.

## Productos

Comparación explícita: SeremiOK se orienta a gestión documental/inocuidad; KalosTasks a equipos/tareas. Funciones con estados `documentada`, `disponible` o `en_desarrollo`. Publicar una disponible requiere aprobación, evidencia y `availability_confirmed`; la documentación de repositorio por sí sola no acredita disponibilidad operativa. El roadmap vacío no se muestra. Capturas y videos reales requieren aprobación/fuente; los videos locales requieren subtítulos. No se añadieron capturas ni videos ficticios. CSP preparada para medios locales, sin habilitar marcos remotos.

## Acciones externas de la titular

1. Crear o confirmar agenda de Google Calendar de 20 minutos y copiar la URL en settings.json. [Compartir una agenda](https://support.google.com/calendar/answer/10733297?hl=es).
2. Confirmar destinatario de correo. En Netlify: proyecto → **Forms → Submission notifications → Add notification → Email notification**. Seleccionar solicitud-comercial o todos los formularios y un destinatario autorizado; completar la confirmación si Netlify la exige. [Documentación de notificaciones](https://docs.netlify.com/manage/forms/notifications/). No se crean destinatarios sin indicación de la titular.
3. Configurar CRM/n8n en servidor y sus credenciales; validar metadatos de origen y aplicar deduplicación.
4. Proporcionar IDs reales de GA4/GTM/Meta si se decide usarlos. Mantener un único responsable de analítica, implementar adaptadores y revisar consentimiento/CSP antes de activar.
5. Confirmar estados operativos de productos y aportar capturas/videos cuando estén disponibles.

Netlify Forms ya estaba habilitado y se había comprobado en la segunda iteración. Esta entrega repite la recepción de la nueva versión y conserva evidencia en la tabla de pruebas; no confunde resultados históricos con pruebas actuales.
