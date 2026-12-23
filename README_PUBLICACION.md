# KALOS SpA — Rediseño v2

Sitio estático sin dependencias frontend. Publicación Netlify: `site`.

```sh
python3 scripts/build.py
python3 scripts/security.py
python3 scripts/verify.py
python3 scripts/test_content.py
python3 scripts/test_conversion.py
node --test tests/marketing.test.cjs
python3 -m http.server 8080 --directory site
```

Abrir http://localhost:8080/. El formulario local no envía datos; requiere Netlify Forms habilitado.

Estado actual: tercera iteración. Ver `docs/ITERACION-3.md` para cambios, administración de contenidos e integraciones pendientes, y `docs/PRUEBAS-ITERACION-3.md` para pruebas. `docs/REDISENO.md` y `docs/PRUEBAS.md` conservan el diagnóstico y los resultados históricos de la primera versión.

Rama de revisión: `redesign/kalos-v2`. No fusionar ni publicar en producción hasta aprobación.

El sitio no requiere Node para publicarse: Node solo se usa para las pruebas automatizadas de marketing. Configuración pública central en content/settings.json. Sin agenda real, el botón de reunión coordina por WhatsApp.
