# Tabla de pruebas — tercera iteración

Fecha: 4 de diciembre de 2026, Chile. Código verificado: `0499ec42982a7fc1b8c17c0ee1ef0feeb6d94595`. [GitHub Actions](https://github.com/sepulvedafernanda-eng/Kalos-/actions/runs/47461695711). Deploy Preview exitoso; no se publica en producción.

| Prueba | Método ejecutado | Resultado real | Estado |
| --- | --- | --- | --- |
| Generación, enlaces y SEO estructural | Python, 21 documentos, 591 enlaces/recursos, srcset, metadatos, JSON-LD y sitemap | Sin destinos faltantes ni errores | Realizada |
| Encabezado y pie compartidos | Comparación de los 21 documentos, normalizando solo estado activo y WhatsApp contextual | Misma estructura y componentes; logo/favicon/fuentes comunes | Realizada |
| Foto principal | Revisión de HTML y captura del sitio existente | Inspección industrial; no se reincorpora el chef | Realizada |
| Contacto solo con correo | Prueba unitaria de reglas | Válido con los demás campos obligatorios; sin mensaje, cargo o rubro | Realizada — unitaria |
| Contacto solo con teléfono | Chrome local y envío real de campaña al preview | Se acepta sin correo y sin mensaje; recepción comprobada en Netlify | Realizada — extremo a extremo |
| Ningún medio de contacto | Reglas automatizadas y validación de formulario vacío en Chrome | Errores claros; no se envía | Realizada |
| Correo/teléfono malformados | Pruebas unitarias | Se rechazan con mensajes específicos | Realizada — unitaria |
| Consentimiento y servicio requeridos | Reglas automatizadas y estado inválido en navegador | Se bloquea el envío sin autorización o servicio | Realizada |
| Preselección de servicio | Chrome: menú móvil → Auditorías → cotización; landing SeremiOK | Auditorías/cotización y SeremiOK/demo seleccionados correctamente | Realizada |
| Netlify Forms nuevo contrato | HTML del preview y panel autenticado de Netlify | Formulario procesado; una nueva solicitud QA ITERACION 3 con UUID, timestamp y consentimiento | Realizada |
| Solicitud de prueba | Build de preview y registro real | `submission_kind=test`; empresa de prueba, sin correo, mensaje vacío, servicio seremiok | Realizada |
| UTM | Campaña con parámetros QA y revisión del registro Netlify | source=qa, medium=test, campaign=iteracion3 y landing /soluciones/seremiok/ recibidos | Realizada |
| Doble clic | Doble clic real en Enviar del formulario del preview | Una sola solicitud nueva en Netlify | Realizada |
| Antispam | POST adicional al preview con bot-field completado | HTTP 200 del proveedor, pero no aparece como solicitud verificada; la lista contiene la prueba legítima nueva y la prueba histórica anterior | Realizada |
| Agradecimiento con recepción | Redirección tras el POST y recarga de /gracias/ | Muestra Solicitud de prueba recibida; no crea otra solicitud | Realizada |
| Acceso directo a agradecimiento | Chrome sin comprobante: /gracias/?estado=recibida | No anuncia recepción; el query no genera éxito | Realizada |
| Conversión duplicada | Node: ledger persistido, doble finalización, form_start repetido y máquina de estados | Un generate_lead por ID real, un demo_request por ID de demostración; pruebas excluidas | Realizada — unitaria |
| Datos personales en eventos | Inyección unitaria de correo, teléfono, empresa, ID y UTM | Se eliminan del payload; solo salen campos permitidos | Realizada — unitaria |
| Consentimiento de medición | Chrome: abrir, rechazar, reabrir; pruebas de canSend | Preferencias rechazadas persisten. Sin consentimiento/configuración no hay permiso de transmisión | Realizada |
| Proveedores de analítica | Código, settings y reglas | Ningún ID real configurado; no se cargan GA4/GTM/Meta. Un único dueño de analítica evita duplicidad GA4/GTM | Realizada — configuración desactivada |
| Agenda sin URL | UI y enlaces generados | Agendar reunión exploratoria usa WhatsApp y propone 20 minutos; no afirma reserva | Realizada |
| Agenda configurable | Copia temporal con URL sintética oficial y con host inválido | Se activa el destino Google solo en la copia de prueba; el host no autorizado falla el build | Realizada — automatizada, sin reserva real |
| booking_confirmed | Intento unitario de emisión desde el bus público | Rechazado; no se emite desde clics ni query | Realizada — unitaria |
| Normalización CRM | Python: teléfono, consentimiento, origen, UUID determinista, pruebas y honeypot | Contrato válido para los casos ensayados; no hace llamadas de red | Realizada — offline |
| Estado de productos | Prueba en copia temporal | Una función disponible sin confirmación no se publica; desarrollo queda en sección independiente | Realizada — automatizada |
| Navegación móvil | Chrome 390 px: Menú → Consultoría → Auditorías → cotización | Navega y vuelve con menú cerrado; servicio preseleccionado | Realizada |
| Responsive | Chrome: contacto, landing SeremiOK y tecnología a 320, 768 y 1440 px efectivos | Ancho del documento igual al viewport en nueve combinaciones | Realizada |
| Consola | Registro final del contacto en preview con barra Netlify oculta | Cero errores y advertencias en el registro revisado | Realizada |
| Protección de indexación | HTTP del preview y pruebas de cambio de entorno | X-Robots-Tag y meta noindex presentes; build normal devuelve indexación a páginas principales | Realizada |
| Rama de producción | Lectura del ref remoto main | Permanece en 36049342f88477799c77fffd341f52414a2fbc72 | Realizada |
| Error de red tras POST | Máquina de estados: fallo permite reintentar; mensaje implementado | Regla verificada, pero no se forzó un corte real de red en el preview | Parcial; ensayo de fallo de red pendiente |
| Sin JavaScript | Fallback HTML y normalizador preparados | No se ejecutó un envío E2E con JavaScript desactivado | Pendiente |
| Google Calendar real | Sin URL de reservas aportada | No hay reserva ni confirmación real para probar | Pendiente de URL de la titular |
| Notificación por correo | Instrucciones documentadas con documentación oficial | No hay destinatario nuevo configurado ni entrega de correo probada | Pendiente de destinatario confirmado |
| CRM/n8n | Esquema y normalizador offline | No existe webhook ni sincronización activa | Pendiente de configuración externa |
| GA4/GTM/Meta reales | IDs/adaptadores desactivados | No se transmiten eventos a proveedores | Pendiente de configuración, consentimiento y aprobación |
| WCAG integral y dispositivos físicos | Auditoría automática y revisión funcional realizadas | No equivalen a certificación WCAG ni prueba con lector de pantalla/dispositivos físicos | Pendiente de revisión especializada |
| Core Web Vitals de campo | Sin tráfico real medido | No se reportan cifras de usuarios reales | Pendiente tras publicación autorizada |

## Resultados de Lighthouse

Auditoría real con Lighthouse 12.6.0 y Chrome del runner de GitHub Actions, sobre el sitio estático generado en ese runner. No se presenta como medición de la red de Netlify.

| Página | Rendimiento | Accesibilidad | Buenas prácticas | SEO |
| --- | ---: | ---: | ---: | ---: |
| Inicio | 99 | 100 | 100 | 100 |
| Contacto | No medido | 100 | 100 | 100 |
| Formación | No medido | 100 | 100 | 100 |
| Landing asesoría SEREMI | 99 | 100 | 100 | No medido; noindex intencional |

Se completaron **29 pruebas automatizadas**: 17 de reglas de marketing/conversión en Node, 6 de normalización/consistencia/campañas y 6 de publicación/configuración. Ambas tareas de CI finalizaron correctamente. Resumen de auditoría en `docs/lighthouse-iteracion-3.json`; reportes completos en el artefacto de la ejecución.

La prueba de recepción utilizó un teléfono ficticio de ceros, una empresa identificada como prueba y ningún correo. Se verificó únicamente almacenamiento en Netlify; no se contactó al teléfono ni se enviaron mensajes de WhatsApp. La prueba se mantiene identificada como QA y no debe tratarse como una oportunidad comercial.

Las capturas de Netlify se conservan fuera del repositorio público, como entregables locales, para no publicar metadatos de la cuenta.
