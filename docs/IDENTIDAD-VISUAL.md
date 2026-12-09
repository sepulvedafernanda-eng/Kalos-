# Identidad visual conservadora — 8 de diciembre de 2026

Referencia: kalos-carey.html proporcionado por la usuaria. Se adopta la dirección editorial con títulos Georgia del sistema, acentos dorados, superficies neutras, formulario con líneas inferiores y pie claro. Se conserva Inter local para el cuerpo y la navegación. No se añaden fuentes, imágenes, scripts ni solicitudes externas.

## Base de búsqueda y conversión

El único archivo de implementación modificado es `site/styles.css`. Comparación SHA-256 antes/después: los 45 archivos no CSS generados permanecen idénticos, incluidos HTML, metadatos, canonical, encabezados, datos estructurados, sitemap, imágenes y JavaScript. Se mantienen logo y favicon oficiales, fotografías WebP responsivas, URLs, tres líneas comerciales y formularios Netlify. La protección noindex del Deploy Preview se conserva.

No se importaron las imágenes base64, los textos, el formulario de descarga ni la estructura de página única de la referencia. El cambio es de presentación; no cambia el contenido orientado a búsquedas. Esto preserva la base técnica, sin garantizar posiciones futuras en buscadores.

## Pruebas realizadas

| Comprobación | Resultado |
|---|---|
| Build y validación estática | 21 páginas y 591 enlaces/activos internos sin errores |
| Regresiones automatizadas | 29 pruebas aprobadas en GitHub Actions (6 contenido, 6 conversión, 17 marketing) |
| Comparación de archivos no CSS | 45 idénticos por SHA-256 |
| Vista de escritorio | Contacto revisado a 1440 × 1000, sin desbordamiento |
| Vista móvil | Inicio, contacto, tecnología y campaña SEREMI a 390 × 844, sin desbordamiento horizontal |
| Menú móvil | Apertura confirmada y enlaces visibles |
| Formulario vacío | Mensajes accesibles de nombre, empresa, contacto, servicio y consentimiento confirmados; sin envío |
| Consentimiento | Diálogo abre/cierra en Preview; no hay herramientas de terceros activas |
| Deploy Preview | HTTP 200 en las cuatro rutas; CSS remoto idéntico al local; noindex en HTML y cabecera |
| Consola | Sin errores propios del sitio en contacto; dos errores de la extensión Zotero del navegador |
| Recepción efectiva Netlify | No repetida: contrato y JavaScript idénticos; evidencia de recepción en la iteración 3 |
| Posicionamiento y métricas reales | Pendiente tras una eventual publicación autorizada; Preview excluido de indexación |

## Configuración externa

Esta actualización visual no requiere configuración externa. Siguen pendientes los datos reales ya documentados en ITERACION-3.md: agenda, identificadores de medición, contenidos confirmados y notificaciones/automatización. No se habilitan rastreadores ni se inventan credenciales o funcionalidades.

No se fusiona ni se publica producción. La rama de revisión es `redesign/kalos-v2`.

## Lighthouse real

Ejecución: https://github.com/sepulvedafernanda-eng/Kalos-/actions/runs/48122289570
Commit probado: b6193aba17beb643509a6bff7e1f6735d9025485.

| Página | Rendimiento | Accesibilidad | Buenas prácticas | SEO |
|---|---:|---:|---:|---:|
| Inicio, estilo anterior en el mismo runner | 90 | 100 | 100 | 100 |
| Inicio actualizado | 99 | 100 | 100 | 100 |
| Contacto | No medido | 100 | 100 | 100 |
| Formación | No medido | 100 | 100 | 100 |
| Campaña SEREMI | 97 | 100 | 100 | No medido: noindex intencional |

Dos mediciones iniciales de inicio arrojaron 88 y 89 en rendimiento; las otras categorías permanecieron en 100. Se añadió una medición de control con el estilo anterior en el mismo entorno, sin reducir umbrales de CI. La ejecución comparativa aprobó todos los controles. La variabilidad impide atribuir una ganancia de velocidad al diseño. Los resultados son de Lighthouse 12.6.0 sobre el servidor estático del runner, no sobre la conexión real de Netlify ni datos de usuarios. No se modificaron scripts, imágenes ni arquitectura para obtener estos resultados.
