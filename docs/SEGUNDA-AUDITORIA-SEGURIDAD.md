# KALOS SpA — Segunda auditoría de seguridad

Fecha: 9 de diciembre de 2026. Rama: `redesign/kalos-v2`.
Implementación comprobada: `19f4e8e549897cbde1c6d2a2bcc6f918420abc58`.
Preview: https://deploy-preview-1--kalos-consultora.netlify.app/ . Producción y main no se modificaron ni fusionaron.

## 1. Hallazgos iniciales y correcciones por requisito

| Punto | Hallazgo previo | Resultado |
|---|---|---|
| 1a. Contacto duplicado | El respaldo ya estaba dentro de noscript, no visible con JS. Faltaba prueba real de recepción nativa. | Se conserva noscript, se verificó que no exista input de respaldo en el DOM activo con JS. El servidor valida y normaliza el respaldo a Email/Teléfono antes de Netlify Forms. |
| 1b. Honeypot | Estaba oculto mediante display:none. | CSS fuera de pantalla: left:-10000px; contenedor aria-hidden=true, tabindex=-1, autocomplete=off. Ausente del árbol de accesibilidad real del navegador. Se conserva data-netlify-honeypot y el atributo oficial netlify-honeypot. |
| 1c. Captcha | No existía integración. Netlify Forms no valida automáticamente un token Turnstile. | Integración cliente/servidor preparada, apagada por falta de claves reales. El servidor verifica con Siteverify, hostname y action=contact; bloquea errores, tokens ausentes/expirados/repetidos. No se usa reCAPTCHA. Activarla impide envío sin JS: requiere decisión explícita. |
| 1d. Campos | Había límites anteriores diferentes y validación principalmente cliente. | Nuevos límites en HTML y reglas compartidas navegador/servidor. Validación de servidor activa aunque Turnstile esté apagado. |
| 1e. Parámetros | Existía lista blanca, pero usaba demo. | Motivos exactos: cotizacion, diagnostico, reunion, capacitacion, demostracion. Servicios del select real, sincronizados con servidor. Valores desconocidos, repetidos y HTML se ignoran; sin innerHTML. Los enlaces antiguos tipo=demo dejan el motivo por defecto. |
| 1f. Confirmación | Mensajes estáticos y recibo de sesión, sin datos personales reflejados. | Se conserva. La URL no genera confirmación ni conversiones. Se comprobó que los mensajes enviados no aparecen en la respuesta nativa. Los errores de servidor también usan textos fijos. |
| 2. Cabeceras | Ya estaban presentes en site/_headers y netlify.toml, publish=site. | Se conservan y regeneran hashes JSON-LD. CSP de Cloudflare solo se habilita al activar el widget. No hay unsafe-inline ni unsafe-eval. |
| 3. Privacidad | Faltaban plazo propuesto y derechos enumerados. | Transferencia internacional mediante Netlify; [12 meses] editable; acceso, rectificación, supresión, oposición y portabilidad; canal formulario; textos legales marcados [REVISAR CON ABOGADO]. Sin prometer borrado automático. |
| 4. Contacto público | Ya se había eliminado correo del sitio publicado; quedaba una referencia literal en documentación histórica. JSON-LD tenía teléfono. | Sin correo personal literal en archivos actuales, incluidos documentación, HTML y metadatos. JSON-LD sin teléfono ni email. La historia Git no se reescribió y puede conservar versiones antiguas. |
| 5. Robustez | Sin sumideros peligrosos ni recursos externos activos. | Revisión repetida de eval/innerHTML/outerHTML/document.write/insertAdjacentHTML/setTimeout con string y enlaces _blank: sin hallazgos. Recursos de Cloudflare solo bajo activación explícita. Sitemap/robots con rutas públicas, sin rutas internas ni privadas. |
| 6. Entornos | CONTEXT ya separaba Preview y producción. Canonical usaba subdominio operativo Netlify. | Se mantiene noindex,nofollow global solo en deploy-preview/branch-deploy. Producción operativa comprobada indexable. production_url centralizado. kalos.cl figura como primary en Netlify pero DNS/HTTPS no están listos; su migración queda pendiente. |
| 7. Secretos | No había .env, package.json ni lockfile. Faltaban varias exclusiones locales. | .gitignore ampliado; 275 blobs históricos revisados por patrones, sin claves privadas/tokens detectados. No se hallaron secretos que rotar. Los identificadores públicos de proyecto/formulario no se consideran credenciales. |

## 2. Cambios por archivo fuente

| Archivo | Cambio |
|---|---|
| `scripts/commercial.py` | Campos y atributos accesibles, límites y patrones nuevos, respaldo noscript; widget Turnstile condicional con action contact. |
| `site/marketing-core.js` | Reglas compartidas para ambos lados; nuevos máximos, mínimos de nombre/empresa, teléfono internacional con + y motivo demostracion. |
| `site/app.js` | Requiere token cuando corresponde; reinicia reto tras fallo; envío JSON negociado; comentario sobre CSP/consentimiento/privacidad antes de agregar analítica. |
| `netlify/edge-functions/contact-guard.js` | Nuevo control antes de Netlify Forms, solo POST en todas las rutas. Valida campos, consentimiento, duplicados, Origin cuando viene, tipo de contenido y cuerpo máximo 32 KiB. Normaliza contacto sin JS. Verifica Turnstile en servidor cuando se activa; no fabrica éxitos ni refleja datos. |
| `netlify/shared/form-config.js` | Generado: servicios permitidos y estado compilado de Turnstile. Un captcha compilado activo no puede desactivarse accidentalmente por un scope runtime incorrecto. |
| `scripts/build.py` | Dominio de producción configurable y validado; clave pública y activación explícita; genera configuración de servidor; omite datos de contacto en JSON-LD; script de Cloudflare solo en páginas con formulario y solo si está habilitado. |
| `scripts/security.py` | CSP condicional: únicamente challenges.cloudflare.com en script-src/frame-src al habilitar Turnstile; mantiene connect-src self y todos los demás controles. |
| `content/settings.json` | SITE_KEY_AQUI; production_url; retención propuesta 12 meses; versión de consentimiento 2026-12-security-2. Nunca contiene clave secreta. |
| `content/fragments/privacidad.html` | Redacción solicitada y marcas jurídicas; estado real de la integración antispam. |
| `content/campaigns.json` | Motivo demostracion para mantener enlaces y select consistentes. |
| `scripts/normalize_lead.py`, `content/lead.schema.json` | Contrato del adaptador futuro alineado con demostracion; normalizador actualizado a límites y teléfono internacional. El adaptador offline no reemplaza al nuevo guard real. |
| `site/styles.css` | Solo honeypot fuera de pantalla y ocultación del botón sin JS si algún día se exige Turnstile. No cambia paleta, tipografías, transiciones, imágenes ni composición comercial. |
| `.gitignore` | Añade node_modules, .netlify, .codex, .agents, .vscode, .idea y archivos *.local. Mantiene .env y .DS_Store excluidos. |
| `scripts/test_security.py` | Pruebas de nuevos límites, respaldo/honeypot, canonical, configuración de captcha y CSP condicional. |
| `tests/contact-guard.test.mjs` | 13 pruebas de servidor, continuación de cuerpo, fallback, errores, antispam y fallo cerrado. |
| `tests/marketing.test.cjs` | Ajusta límites y motivo canónico; conserva privacidad de eventos y deduplicación. |
| `.github/workflows/static-checks.yml` | Ejecuta también las pruebas del guard. |
| `netlify.toml`, `site/_headers`, `firebase.json` | CSP/hashes regenerados. No se desplegó Firebase. |
| `site/config.js` | Configuración pública regenerada, sin secretos. |
| `docs/REDISENO.md` | Retira la referencia literal al correo personal anterior. |
| 21 HTML generados | Nuevos atributos de formularios, privacidad y JSON-LD mínimo; textos comerciales y estructura conservados. |

## 3. Límites efectivos

| Campo | Máximo | Reglas adicionales |
|---|---:|---|
| Nombre | 100 | mínimo 2, letras Unicode, espacios, puntos, apóstrofes y guiones; autocomplete=name |
| Empresa | 100 | mínimo 2 caracteres no vacíos; autocomplete=organization |
| Correo | 254 | type=email, inputmode=email, autocomplete=email; opcional si hay teléfono válido |
| Teléfono | 20 | type=tel, inputmode=tel, autocomplete=tel; + y código de país, 8–15 dígitos |
| Cargo | 100 | opcional, autocomplete=organization-title |
| Rubro | 100 | opcional |
| Mensaje | 2000 | opcional; admite saltos de línea, rechaza controles no imprimibles |

Consentimiento, servicio y motivo válidos se comprueban en el servidor. Los atributos HTML se mantienen para el navegador sin JS. La página local no dispone del proveedor Netlify Forms: un HTTP 200 aislado no se considera prueba de registro.

## 4. Turnstile: configuración pendiente

Estado entregado: **integrado, pero no activado**. No se carga Cloudflare ni se muestra una protección ficticia con SITE_KEY_AQUI.

1. En Cloudflare, crear/configurar un widget Turnstile y autorizar los hostnames reales: Preview y subdominio operativo Netlify. Agregar kalos.cl solo cuando esté operativo. Crear/aceptar la cuenta y sus condiciones corresponde a su titular.
2. Pegar la clave pública en `security.turnstile.site_key` de `content/settings.json`, reemplazando literalmente `SITE_KEY_AQUI`.
3. En Netlify → Environment variables, crear `TURNSTILE_SECRET_KEY` como secreto con scope **Functions** para el contexto que se probará. No pegarla en Git, HTML, JSON público ni chats. El código usa Netlify.env en servidor.
4. Definir `TURNSTILE_ENABLED=true` con scopes **Builds y Functions** en el contexto elegido y volver a desplegar. La política compilada evita que la ausencia accidental de un flag de runtime permita saltar un captcha activo. Clave secreta ausente o fallo de verificación bloquean el envío; no se hace fail-open.
5. Probar primero Preview con claves reales: éxito, fallo, expiración, reenvío del mismo token, bloqueo del proveedor y consola/CSP. La verificación real con Cloudflare sigue pendiente; las pruebas automatizadas usan respuestas controladas, no un captcha real.
6. Para desactivar, definir false en ambos scopes y volver a desplegar. No modificar CSP manualmente: security.py la adapta al widget generado.

Activarlo obligatoriamente elimina el envío sin JS; se indica WhatsApp como alternativa. No existe un bypass de confianza para visitantes que afirmen no tener JS, porque también lo podrían usar bots. Esta incompatibilidad requiere elegir entre conservar envío nativo o exigir el captcha. La configuración actual conserva el envío nativo y aplica el guard de servidor más el honeypot/filtros de Netlify.

El navegador solo permite `https://challenges.cloudflare.com` en script-src y frame-src cuando se activa. La llamada privada a Siteverify ocurre en servidor: no requiere abrir connect-src del navegador a Cloudflare ni exponer su secreto. No se añadieron dependencias, hCaptcha, reCAPTCHA, analítica ni publicidad.

## 5. Pruebas realizadas y pendientes

CI aprobada: https://github.com/sepulvedafernanda-eng/Kalos-/actions/runs/48375674737 .

| Comprobación | Resultado real |
|---|---|
| Build y verificación estática | 21 páginas y 615 enlaces/activos internos sin errores |
| Node | 34 pruebas aprobadas: 21 marketing/cliente y 13 servidor |
| Python | 19 pruebas aprobadas: 6 contenido, 6 conversión, 7 seguridad |
| Total | 53 pruebas aprobadas |
| JavaScript activo, campo de respaldo | No existe input de respaldo en DOM; solo correo y teléfono |
| Honeypot | Display block, left -10000px, atributos correctos; etiqueta ausente del árbol de accesibilidad |
| POST directo inválido | 422 en /, /contacto/, /gracias/ y landing SEREMI; no se delega al proveedor |
| URL con tipo script/alert | Motivo por defecto, sin ejecución ni reflexión textual; consola final sin errores |
| Envío con JS | Registro real en Verificados de Netlify, marcado PRUEBA TECNICA; confirmación de prueba sin datos personales |
| Envío nativo sin ejecución JS | POST HTML al action real; registros recibidos en Spam de Netlify, incluido respaldo normalizado a Email. No se cambiaron ni eliminaron esas clasificaciones. |
| Interfaz de Chrome con JS desactivado manualmente | Pendiente de comprobación manual: el control disponible no permitió desactivar el motor JS. Se verificaron noscript en fuente, ausencia con JS, atributos HTML, POST nativo y almacenamiento real por separado. |
| Turnstile con claves reales | Pendiente; integración apagada. Pruebas de servidor y generación/CSP activa solo en fixtures aisladas. |
| Secretos | Sin hallazgos por patrones en archivos actuales e historial revisado; no es garantía universal de ausencia de secretos desconocidos |
| Recursos externos activos | Ninguno en el HTML actual; recursos futuros de Cloudflare declarados condicionalmente |
| Correo personal literal | Sin coincidencias en archivos actuales del repo ni work-assets; historial anterior no reescrito |
| SEO/entornos | Preview excluido de indexación; producción operativa actual indexable, sin X-Robots-Tag global |
| Escáneres externos | No ejecutados; instrucciones abajo, sin puntuaciones atribuidas |

Se crearon tres solicitudes controladas: una JS y dos nativas (antes/después de normalizar). Todas se identifican como PRUEBA TECNICA y submission_kind=test; no son prospectos ni requieren respuesta. Las pruebas HTTP automatizadas fueron clasificadas como Spam por Netlify; confirmar almacenamiento no implica que el filtro las considere legítimas. El encabezado X-Kalos-Form-Guard=validated solo prueba que pasaron el guard y nunca sustituye revisar el registro del proveedor.

Lighthouse del último código, en servidor estático del runner (no medición de la red de Netlify):

| Página | Rendimiento | Accesibilidad | Buenas prácticas | SEO |
|---|---:|---:|---:|---:|
| Inicio | 99 | 100 | 100 | 100 |
| Contacto | No medido | 100 | 100 | 100 |
| Formación | No medido | 100 | 100 | 100 |
| Campaña SEREMI | 99 | 100 | 100 | No medido: noindex intencional |

## 6. Probar localmente

Desde el repositorio:

```sh
python3 scripts/build.py
python3 scripts/security.py
python3 scripts/verify.py
python3 scripts/test_content.py
python3 scripts/test_conversion.py
python3 scripts/test_security.py
node --test tests/marketing.test.cjs tests/contact-guard.test.mjs
python3 -m http.server 8081 --directory site
```

En este equipo Node también se encuentra en `/Applications/ChatGPT.app/Contents/Resources/node`. No se requiere Node para el build estático. No existen package.json/lockfile ni dependencias npm del proyecto; npm audit no aplica. No se añadieron paquetes para simular ese análisis.

Abrir `http://localhost:8081/contacto/`: correo/teléfono deben ser las únicas opciones de contacto visibles. Probar mínimos, máximos, formatos, falta de consentimiento y teléfono sin +. La vista Python no ejecuta Edge Functions ni recibe formularios; las pruebas Node ejercitan el handler en aislamiento.

Probar `?tipo=demostracion&servicio=seremiok` para preselección y `?tipo=%3Cscript%3Ealert(1)%3C%2Fscript%3E` para rechazo. No debe aparecer ninguna alerta ni texto inyectado. También probar dos parámetros servicio: deben ignorarse.

Prueba manual adicional sin JS: en una pestaña dedicada de Chrome abrir DevTools → menú de comandos (Ctrl/Cmd+Shift+P) → Disable JavaScript; recargar. Debe aparecer el respaldo noscript, la navegación base seguir disponible y no aparecer el honeypot. Completar nombre, empresa, servicio, contacto de respaldo y consentimiento; enviar SOLO en Preview con datos de prueba. Confirmar el registro en Netlify Verificados o Spam. Restaurar Enable JavaScript y recargar al terminar. Mientras Turnstile sea obligatorio, esa prueba debe mostrar la alternativa WhatsApp y no permitir enviar sin reto.

La página /gracias/ no refleja campos ni toma una URL como prueba de éxito. El envío nativo no dispone de recibo sessionStorage, por lo que puede mostrar el mensaje neutral: revisar la recepción real en Netlify, no asumir éxito solo por el destino.

## 7. Cabeceras y escáneres externos

```sh
curl -sI https://deploy-preview-1--kalos-consultora.netlify.app/contacto/
```

Confirmar CSP, HSTS, nosniff, DENY/frame-ancestors, Referrer-Policy, Permissions-Policy y noindex del Preview. Repetir en / y una landing. El servidor Python no aplica _headers. No fue necesario usar Report-Only: la CSP activa pasó las comprobaciones de esta versión; la futura activación real del widget requiere su propia prueba en Preview.

En https://securityheaders.com/ introducir la URL HTTPS del Preview y ejecutar el análisis. En https://observatory.mozilla.org/ (herramienta actual: https://developer.mozilla.org/en-US/observatory) introducir el hostname, ejecutar y revisar cada hallazgo. No usar unsafe-inline para conseguir una nota. Los escáneres no verifican por sí solos envíos, consentimiento ni que un captcha se valide en servidor. Repetir con producción solo después de un despliegue autorizado.

## 8. Producción, dominio y decisiones pendientes

La producción operativa comprobada sigue siendo https://kalos-consultora.netlify.app/ con index,follow y sin cabecera global de exclusión. CONTEXT=production restaura esa intención; deploy-preview y branch-deploy generan noindex,nofollow. Las páginas ya excluidas intencionalmente (campañas, agradecimiento, etc.) conservan noindex,follow en producción.

Netlify muestra kalos.cl como Primary domain, pero también muestra que no pudo aprovisionar el certificado Let's Encrypt y que requiere DNS correcto. La comprobación HTTPS estricta de https://kalos.cl/ falló por resolución de nombre desde este entorno. No se evitó ninguna validación TLS ni se cambiaron DNS, dominio o certificados.

Para la migración: revisar los registros de kalos.cl en su proveedor DNS siguiendo Domain management de Netlify; esperar la verificación y un certificado válido; comprobar HTTPS y las rutas; entonces cambiar `site.production_url` en content/settings.json a `https://kalos.cl`, regenerar sitemap/robots/canonical/og:image y revisar el Preview. Hacerlo antes de publicar el rediseño en producción. Actualmente canonical y og:image apuntan al dominio operativo Netlify, no al dominio final todavía no operativo. Este punto permanece pendiente de intervención del titular del DNS.

La retención está propuesta como [12 meses], editable mediante privacy.retention_months en settings.json; no se implementó una tarea que borre registros. Deben definirse revisión jurídica, procedimiento de atención de derechos y eliminación/anonimización de formularios y copias al aprobar la política. Las marcas [REVISAR CON ABOGADO] son intencionales en el Preview, no una declaración de cumplimiento legal.

Antes de activar publicidad/analítica deben revisarse CSP, banner de consentimiento y privacidad, como indican los comentarios del código. No se activaron herramientas de marketing. Se conserva el correo público como null y el enlace al formulario; cuando exista correo de dominio propio se configura en contact.public_email. No se añade a JSON-LD salvo una decisión posterior justificada.

## 9. Fuentes técnicas primarias

- Cloudflare: https://developers.cloudflare.com/turnstile/get-started/ y https://developers.cloudflare.com/turnstile/reference/content-security-policy/ .
- Netlify: https://docs.netlify.com/manage/forms/spam-filters/ , https://docs.netlify.com/build/edge-functions/api/ y https://docs.netlify.com/build/edge-functions/optional-configuration/ .
- Transferencias del proveedor: https://www.netlify.com/privacy/ . La ubicación específica del servicio contratado debe validarse al revisar las condiciones de tratamiento.

## 10. Inventario exacto de archivos de implementación modificados

- `.github/workflows/static-checks.yml`
- `.gitignore`
- `content/campaigns.json`
- `content/fragments/privacidad.html`
- `content/lead.schema.json`
- `content/settings.json`
- `docs/REDISENO.md`
- `firebase.json`
- `netlify.toml`
- `netlify/edge-functions/contact-guard.js`
- `netlify/shared/form-config.js`
- `scripts/build.py`
- `scripts/commercial.py`
- `scripts/normalize_lead.py`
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
- `site/styles.css`
- `site/tecnologia/index.html`
- `site/tecnologia/kalostasks/index.html`
- `site/tecnologia/seremiok/index.html`
- `tests/contact-guard.test.mjs`
- `tests/marketing.test.cjs`

Adicionalmente se incorporan este informe y docs/segunda-auditoria-evidencia.json.
