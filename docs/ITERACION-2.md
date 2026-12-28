# KALOS WEB 2.0 — Segunda iteración

Continuación de la rama `redesign/kalos-v2`, PR #1. Se mantienen HTML/CSS/JavaScript propios, generador Python y carpeta de publicación `site`. Sin dependencias frontend nuevas. Producción y `main` no se modifican.

## Cambios

- Símbolo y logo completo entregados por la titular, optimizados y recortados únicamente en sus márgenes blancos. Se mantienen formas y proporciones. El logo completo está en Nosotros y el símbolo en la cabecera.
- Se reemplazó la fotografía gastronómica por inspección industrial y se incorporaron laboratorio y trabajo colaborativo. Fotografías de contexto, no se presentan como equipo o instalaciones propias. Registro de procedencia/licencia en `content/media.json`. Se generaron variantes responsivas de 480, 800 y 1200 píxeles para servir imágenes acordes al dispositivo. Imagen principal: TECNIC Bioprocess Solutions, https://unsplash.com/photos/a-man-inspects-equipment-in-a-modern-factory--Wt8AyCr9i4, licencia https://unsplash.com/license. Las fotografías se alojan localmente en WebP. No se integraron imágenes generadas por IA.
- Navegación principal: Consultoría (desplegable), Formación empresarial, Tecnología, Nosotros y Recursos. Se conservan páginas SEO independientes de consultoría, auditorías, capacitación y asuntos regulatorios.
- Servicios con contexto específico, problemas, destinatarios, alcance, entregables, metodología, beneficios y FAQ. No se promete certificación ni aprobación sanitaria.
- Formación empresarial con categorías y catálogo centralizado, filtro accesible y consulta contextual. Sin cursos publicados porque todavía no hay programas confirmados. La capacitación alimentaria conserva su página independiente.
- Páginas `/tecnologia/seremiok/` y `/tecnologia/kalostasks/`. Alcances basados en documentación de los repositorios de la titular. Esto no confirma disponibilidad productiva. Accesos y capturas se mantienen ocultos hasta aprobación. Las funciones documentadas se presentan como capacidades para revisar en demostración.
- Diferenciación de digitalización, automatización e IA de KALOS frente a servicios con partners: ISO 27001, ciberseguridad, seguridad de la información, continuidad y datos personales.
- Equipo preparado para fotos, estudios y certificaciones con estado explícito. Al no contar con confirmación, se ocultaron los grados académicos y certificaciones del perfil visible; no se presentaron estudios pendientes como finalizados. Se conservan nombre, dirección técnica, experiencia y LinkedIn del sitio base.
- Casos de éxito con rubro, situación inicial, desafío, intervención, resultados e indicadores con evidencia. Todo oculto por defecto.
- Formulario reducido: nombre, empresa, correo y mensaje; teléfono opcional. Cargo y rubro quedan en un bloque opcional desplegable. Cinco propósitos: cotización, diagnóstico, reunión, capacitación y demostración. Se conserva consentimiento, honeypot y límites de longitud.
- CTA con propósito y servicio preseleccionados; mensajes WhatsApp diferenciados por contexto. Las reuniones se solicitan, no se simula una reserva confirmada.
- Seis landings en `/soluciones/`: asesoría SEREMI, BPM/HACCP, etiquetado nutricional, capacitación empresarial, auditorías ISO y SeremiOK. Plantilla común y contenido diferenciado desde `content/campaigns.json`. Noindex deliberado para estas landings incluso en producción; las páginas SEO principales son indexables en el build normal.
- UTM: source, medium, campaign, content y term; ruta de entrada sin query. Se conserva únicamente la sesión de la pestaña y se adjunta al formulario. Se rechazan valores que parezcan emails/URLs y caracteres de control. No se inicia Google, Meta, GTM ni un CRM. La información se elimina de la sesión después de una recepción exitosa.
- Detección de Forms habilitada en Netlify para el proyecto existente. No se cambió la rama de producción ni se inició una compra. Se verificó la recepción real de una solicitud técnica en Netlify y la ruta de confirmación; ver `docs/PRUEBAS-ITERACION-2.md`.

## Fuentes de producto

- SeremiOK: `sepulvedafernanda-eng/seremiOK-software`, README `e81bf4f285e15455d6d1ebc225f6fdaa0cea873b`.
- KalosTasks: `sepulvedafernanda-eng/TaskFlow-V2`, README `49cc62b8db3467ee85c37ad5765edc09610b4d63`.

No se reutilizan credenciales de demostración ni se publican valores técnicos de configuración. Aunque el README contiene una dirección de KalosTasks, la titular indicó que aún no cuenta con URLs confirmadas; por ello no se publica un acceso al software.

## Administración centralizada

Editar los archivos en `content/`, después ejecutar:

```sh
python3 scripts/build.py
python3 scripts/security.py
python3 scripts/verify.py
python3 scripts/test_content.py
```

- `services.json`: páginas de consultoría, auditorías y asuntos regulatorios. Campos `name`, `title`, `description`, `intro`, `problem`, `audience`, `includes`, `deliverables`, `steps`, `benefits`, `faq`, `image`.
- `courses.json`: categorías y lista `courses`. Cada curso: `id`, `category`, `name`, `description`, `duration` o null, `modality` o null, `audience`, `contents`, `sence_code` o null, `sence_confirmed`, `available`, `approved`, `source`. Solo se publican cursos con aprobación, disponibilidad y fuente. El código SENCE requiere confirmación adicional. No confundir categorías de interés con cursos a la venta.
- `products.json`: `description`, `problem`, `features`, `benefits`, `availability`, `screenshots`, `app_url`. Para capturas reales: `src`, `alt`, `width`, `height`, `caption`, `approved`, `source`. Si la lista está vacía, la galería no se renderiza. Confirmar URLs HTTPS antes de añadir acceso. No usar capturas con datos personales o confidenciales.
- `team.json`: miembros con `photo` o null, especialidades y LinkedIn. Educación/certificaciones requieren `name`, `status` (`finalizado` o `en_curso`), `approved: true` y `source`. El estado `por_confirmar` no se publica.
- `cases.json`: requiere `title`, `industry`, `initial_situation`, `challenge`, `intervention`, `results`, `approved`, `source`. Indicadores en `metrics` requieren `label`, `value`, `verified: true` y `source`.
- `media.json`: fotografía de contexto o corporativa, dimensiones y registro de licencia. Sustituir el `src` y `alt` para incorporar material corporativo real, sin modificar las plantillas.
- `campaigns.json`: contenido y CTA de las páginas de campaña. Las rutas se generan desde `slug`; no se duplican manualmente los HTML.
- `content/fragments/`: contenido editorial y de privacidad conservado de la primera versión; se aplica la cabecera compartida. La plantilla de contacto sigue en `scripts/build.py`.

## Agendamiento y CRM

El formulario tiene un contrato estable de campos. Integrar el CRM en el servidor mediante webhook de Netlify, no mediante una URL secreta expuesta en JavaScript. Aplicar idempotencia/deduplicación en destino. No hay webhooks, tokens ni destinatarios de notificación creados.

Para agendamiento: incorporar la URL o proveedor confirmado, verificar disponibilidad y emitir `meeting_confirmed` solo desde una confirmación real. Hasta entonces, el flujo coordina por WhatsApp.

Eventos locales mediante `kalos:conversion`: `whatsapp_click`, `cta_click`, `form_success`, `quote_request`, `diagnostic_request`, `meeting_request`, `training_request` y `demo_request`. No contienen datos personales del formulario ni se transmiten a terceros. Los adaptadores futuros deben respetar el consentimiento que corresponda y actualizar la CSP de forma acotada.

## Información que puede incorporarse más adelante

No se requiere ahora para revisar el diseño. Pendiente de la titular: estudios finalizados/en curso y respaldo; certificaciones; fotos de equipo; cursos reales y condiciones; códigos SENCE confirmados; capturas sin datos sensibles y URLs oficiales de software; casos autorizados; calendario; CRM y destinatarios de notificación. La titular indicó que todavía no tiene estos datos; se dejó todo preparado y oculto donde corresponde.
