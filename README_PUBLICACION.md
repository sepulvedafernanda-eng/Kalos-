# KALOS SpA — Rediseño v2

Sitio estático sin dependencias frontend. Publicación Netlify: `site`.

```sh
python3 scripts/build.py
python3 scripts/security.py
python3 scripts/verify.py
python3 -m http.server 8080 --directory site
```

Abrir http://localhost:8080/. El formulario local no envía datos; requiere Netlify Forms habilitado.

Ver `docs/REDISENO.md` para diagnóstico, arquitectura, diseño, edición de contenidos e integraciones pendientes. Ver `docs/PRUEBAS.md` para resultados y límites de verificación.

Rama de revisión: `redesign/kalos-v2`. No fusionar ni publicar en producción hasta aprobación.
