# KALOS SpA — revisión de seguridad web

Fecha: 9 de diciembre de 2026. Rama: `redesign/kalos-v2`. Commit de implementación: `5151472f4cb2230b7d41e7e466c991c6e179adf1`.

## Hallazgos antes de modificar

Se revisaron los 90 archivos versionados, fuentes del generador, 21 páginas generadas, contenido, configuración Netlify/Firebase, scripts, pruebas, CI y cabeceras HTTPS del Deploy Preview. No se modificó producción.

Las seis cabeceras solicitadas ya estaban presentes y servidas. La CSP anterior utilizaba `default-src 'none'` y `base-uri 'none'`, sin permisos inseguros. Solo hay scripts ejecutables locales (`config.js`, `marketing-core.js`, `app.js`), Inter local, imágenes WebP locales y SVG de datos en CSS. No había JavaScript inline ejecutable ni estilos inline. Los bloques JSON-LD son metadatos SEO y estaban autorizados mediante hashes CSP.

El formulario ya tenía honeypot Netlify, casilla requerida de consentimiento enlazada a privacidad, límites HTML y listas blancas a partir de opciones permitidas. Faltaban límites de longitud en la validación JavaScript de campos pegados o manipulados, y rechazo explícito de parámetros repetidos. El correo personal figuraba en pie, contacto, privacidad y JSON-LD.

No se encontraron scripts de terceros, iframes, `eval`, `innerHTML`, `document.write` ni enlaces `_blank` sin ambos valores de `rel`. No se encontraron archivos `.env` ni patrones de credenciales en los archivos actuales. La búsqueda de nombres sensibles en el historial fue negativa y se analizaron 194 blobs históricos con patrones de claves privadas y tokens de proveedores, sin coincidencias. Es una revisión por patrones, no una garantía de ausencia de secretos desconocidos. El correo anterior permanece en el historial público: retirarlo del sitio no despublica copias ni reescribe el historial.

No existen `package.json`, lockfiles ni dependencias npm instaladas en el proyecto. Node se utiliza para pruebas con módulos internos. `npm audit` no aplica a esta arquitectura y no se creó un manifiesto para simular una auditoría. Lighthouse es una herramienta de CI ya existente, no una dependencia incorporada al sitio.

## Cambios por archivo fuente

| Archivo | Cambio |
|---|---|
| `scripts/security.py` | Detecta `CONTEXT=deploy-preview` y `branch-deploy`; rechaza `--preview` en producción. Ajusta CSP según lo solicitado: default/base self, frames y workers none, mantiene hashes JSON-LD y recursos exclusivamente locales. |
| `netlify.toml` | CSP regenerada; conserva build por contexto y las otras cabeceras. |
| `site/_headers` | CSP regenerada para Netlify; conserva nosniff, DENY, referrer, permissions y HSTS. El build de Preview añade X-Robots-Tag. |
| `firebase.json` | CSP sincronizada para evitar una configuración de alojamiento alternativa divergente. No se desplegó Firebase. |
| `scripts/commercial.py` | Mantiene atributo honeypot oficial y añade alias data-netlify-honeypot; incorpora patrones de nombre/correo/teléfono y descripción accesible del error de mensaje. |
| `site/marketing-core.js` | Límites completos en cliente (100 nombre, 150 empresa, 200 correo, 40 teléfono, 4000 mensaje, 100 cargo, 150 rubro); formato de contacto/nombre, controles prohibidos y motivos permitidos. Helper de parámetros únicos en listas blancas. |
| `site/app.js` | Aplica validación a todos los campos y parámetros; presenta errores con textContent, conserva flujo Netlify y prevención de envíos/conversiones duplicados. |
| `scripts/build.py` | Sustituye correo personal por enlace al formulario; omite correo en JSON-LD hasta configurar uno público; valida y escapa el futuro correo corporativo. |
| `content/settings.json` | Nuevo `contact.public_email: null`, único lugar para configurar el correo público futuro. |
| `content/fragments/privacidad.html` | Canal de contacto mediante formulario; conserva información de finalidad, proveedor y derechos. |
| `site/config.js` | Regenerado con configuración pública central, sin credenciales. |
| `tests/marketing.test.cjs` | Cuatro regresiones adicionales de límites, Unicode, formatos, controles y parámetros hostiles/repetidos. |
| `scripts/test_security.py` | Cuatro pruebas aisladas de contexto, cabeceras/código seguro, contrato de formulario y correo configurable. |
| `.github/workflows/static-checks.yml` | Ejecuta las pruebas nuevas de seguridad en CI. |

Las 21 páginas HTML se regeneraron para actualizar el contacto común y, en siete páginas, los atributos del formulario compartido. No se editaron CSS, fotografías, fuentes, navegación, títulos, descripciones ni URLs. El único texto visible sustituido es el canal de correo y su referencia en privacidad; los nuevos errores aparecen solo al validar datos inválidos. Los JSON-LD permanecen inline como datos no ejecutables, con hash recalculado por build: externalizarlos como si fueran JavaScript arriesgaría la interpretación SEO.

## Pruebas realizadas

| Comprobación | Resultado |
|---|---|
| Build + verificador | 21 páginas; 614 enlaces/activos internos sin errores |
| Python contenido/conversión/seguridad | 16 pruebas aprobadas |
| Node marketing/seguridad | 21 pruebas aprobadas |
| Parámetros válidos en navegador | Diagnóstico/consultoría preseleccionados |
| Parámetros con HTML y servicios repetidos | Ignorados; sin inyección ni ejecución |
| Nombre/correo inválidos | Errores accesibles; envío detenido |
| Nombre Unicode y teléfono chileno | Patrones HTML válidos en navegador |
| CSP real del Preview | Scripts y diálogo de consentimiento funcionan; consola sin errores en la comprobación final |
| Archivos desplegados | app.js, marketing-core.js y styles.css coinciden con archivos locales |
| Correo público | Ausente en Preview, incluidas privacidad y campaña comprobadas |
| Preview | HTTP 200; noindex,nofollow en meta; X-Robots-Tag en cabecera |
| Producción actual | HTTP 200; index,follow,max-image-preview:large; sin X-Robots-Tag; main sin modificar |
| Recepción real Netlify tras este cambio | No se envió una nueva solicitud; contrato y endpoint conservados, recepción previa documentada en iteración 3 |
| securityheaders / Observatory | No ejecutados; pasos abajo, sin puntuaciones inventadas |

## Indexación

`CONTEXT=production` genera páginas comerciales indexables y elimina el X-Robots-Tag del archivo generado. `deploy-preview` y `branch-deploy` excluyen todas las páginas; `--preview` es una opción local de prueba, pero se rechaza en contexto production. Las campañas, agradecimiento y páginas que ya tenían noindex intencional conservan `noindex,follow` en producción: no se vuelve indexable contenido excluido por la estrategia anterior. El requisito `noindex,nofollow` global corresponde solo a los entornos de prueba. Netlify también añade una cabecera noindex propia en previews.

## Probar localmente

Desde la raíz del repositorio:

```sh
python3 scripts/build.py
CONTEXT=production python3 scripts/security.py
python3 scripts/verify.py
python3 scripts/test_content.py
python3 scripts/test_conversion.py
python3 scripts/test_security.py
node --test tests/marketing.test.cjs
python3 -m http.server 8081 --directory site
```

Node solo es necesario para las pruebas, no para construir/publicar. En este equipo también está disponible `/Applications/ChatGPT.app/Contents/Resources/node`.

Abrir `http://localhost:8081/contacto/?tipo=diagnostico&servicio=consultoria`. Probar datos inválidos, campos vacíos y consentimiento. Probar `?tipo=desconocido&servicio=consultoria&servicio=auditorias`: debe conservar motivo por defecto y no seleccionar servicio. El servidor Python no interpreta `_headers` y la vista local no envía solicitudes; las cabeceras y la recepción real requieren Netlify.

```sh
CONTEXT=deploy-preview python3 scripts/security.py
python3 scripts/verify.py
CONTEXT=production python3 scripts/security.py
curl -sSI https://deploy-preview-1--kalos-consultora.netlify.app/contacto/
```

La última regeneración production elimina la exclusión global de prueba. En Netlify los comandos por contexto ya ejecutan estas operaciones automáticamente.

## Verificar después de desplegar

1. En https://securityheaders.com/ introducir `https://deploy-preview-1--kalos-consultora.netlify.app/`, ejecutar el análisis y revisar las seis cabeceras y CSP. No añadir unsafe-inline para perseguir una nota. Confirmar también `/contacto/` con DevTools → Network → documento → Response Headers.
2. En https://observatory.mozilla.org/ (HTTP Observatory de Mozilla/MDN: https://developer.mozilla.org/en-US/observatory) introducir el hostname `deploy-preview-1--kalos-consultora.netlify.app`, iniciar el análisis y revisar directivas, HTTPS y protección de frames. El análisis externo puede conservar un informe público del hostname, que ya es público.
3. En una eventual publicación autorizada, repetir ambos análisis con el dominio de producción real. Verificar que no exista X-Robots-Tag global ni meta noindex,nofollow. Probar navegación, formulario y consola con la CSP activa; los escáneres no comprueban por sí solos la recepción de solicitudes.

Netlify devuelve actualmente HSTS con el sufijo `preload`, además del mínimo solicitado. Esto procede del alojamiento; no se solicitó registrar ningún dominio en la lista de preload. No se modifica TLS ni el panel de dominios.

## Configuración y límites pendientes

- Cuando exista correo corporativo, cambiar solo `contact.public_email` en `content/settings.json`, por ejemplo a una dirección real del dominio propio, y regenerar. `null` conserva el formulario. El valor configurado será público en enlaces, JSON-LD y config.js: no colocar secretos allí.
- No hay validación propia en servidor. `maxlength`, patrones y JS mejoran el formulario pero un POST directo puede eludirlos. Netlify aplica el honeypot y sus filtros; imponer límites de negocio antes de aceptar cada envío necesitaría una función o servicio adicional. No se añadió ninguno ni se promete esa protección.
- El normalizador offline para futuro CRM no está conectado a Netlify; no se presenta como una defensa actual. Un adaptador futuro debe validar los datos no confiables y escapar salida; nunca interpretar mensajes como HTML.
- El consentimiento técnico requerido, enlace, finalidad y versión ya existen. Esto no certifica cumplimiento jurídico integral. La identidad/domicilio del responsable, plazos de conservación, atención de derechos y condiciones de tratamiento/transferencias del proveedor deben verificarse por KALOS frente al texto legal vigente. Referencias oficiales: https://www.bcn.cl/leychile/navegar?i=141599 y https://www.bcn.cl/leychile/navegar?i=1209272 . No se reescribió la política ni se inventaron datos legales.
- Mantener sin activar los proveedores analíticos hasta configurar consentimiento, identificadores y adaptar CSP expresamente. No se incorporaron dependencias ni terceros.
- No se fusionó ni publicó producción. La seguridad del rediseño está disponible solo en Deploy Preview.

## Inventario exacto de archivos de implementación modificados

- `.github/workflows/static-checks.yml`
- `content/fragments/privacidad.html`
- `content/settings.json`
- `firebase.json`
- `netlify.toml`
- `scripts/build.py`
- `scripts/commercial.py`
- `scripts/security.py`
- `scripts/test_security.py`
- `site/404.html`
- `site/_headers`
- `site/app.js`
- `site/asuntos-regulatorios/index.html`
- `site/auditorias/index.html`
- `site/capacitacion/index.html`
- `site/config.js`
- `site/consultoria/index.html`
- `site/contacto/index.html`
- `site/formacion/index.html`
- `site/gracias/index.html`
- `site/index.html`
- `site/marketing-core.js`
- `site/nosotros/index.html`
- `site/privacidad/index.html`
- `site/recursos/index.html`
- `site/soluciones/asesoria-seremi/index.html`
- `site/soluciones/auditorias-iso/index.html`
- `site/soluciones/bpm-haccp/index.html`
- `site/soluciones/capacitacion-empresarial/index.html`
- `site/soluciones/etiquetado-nutricional/index.html`
- `site/soluciones/seremiok/index.html`
- `site/tecnologia/index.html`
- `site/tecnologia/kalostasks/index.html`
- `site/tecnologia/seremiok/index.html`
- `tests/marketing.test.cjs`

## Resultado final de CI y Lighthouse

Ejecución aprobada: https://github.com/sepulvedafernanda-eng/Kalos-/actions/runs/48355538524 .

| Página | Rendimiento | Accesibilidad | Buenas prácticas | SEO |
|---|---:|---:|---:|---:|
| Inicio | 99 | 100 | 100 | 100 |
| Contacto | No medido | 100 | 100 | 100 |
| Formación | No medido | 100 | 100 | 100 |
| Campaña SEREMI | 99 | 100 | 100 | No medido: noindex intencional |

Son mediciones de laboratorio sobre el servidor estático del runner, no datos reales de usuarios ni mediciones de la red de Netlify. La comprobación HTTPS del Preview fue independiente. Se confirmó que Netlify procesó el formulario (retiró data-netlify), conservó bot-field y que el JS de validación funcionó bajo CSP, sin errores de consola en la prueba. No se registró una nueva solicitud comercial de prueba.

Documentación oficial consultada: https://docs.netlify.com/manage/forms/spam-filters/ y https://developer.mozilla.org/en-US/observatory .

Este informe y docs/seguridad-cabeceras-verificadas.json son los dos archivos documentales adicionales al inventario de implementación.
