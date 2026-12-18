# Faro IPTV España

Sitio estático en español generado con la biblioteca estándar de Python 3.10 o posterior.

- Ejecuta `python3 tools/build.py` desde el repositorio. En la primera ejecución se crea una copia local de `site-config.defaults.json` como `site-config.json`.
- Edita los textos en `content/es.txt`, la navegación y las preguntas en `content/pages.json` y la plantilla en `tools/`. Los precios se almacenan en céntimos. Sin URL, el sitio se genera con indexación bloqueada.
- El generador reemplaza `dist/`. Guarda los cambios en las fuentes y regenera la salida antes de hacer commit. Vercel sirve exclusivamente `dist/` y no necesita instalar dependencias.
- La vista local se inicia con `python3 -m http.server 4321 --bind 127.0.0.1 --directory dist`. La URL local es http://127.0.0.1:4321/.
- Para publicar cambios de configuración, sincroniza únicamente los valores públicos con la plantilla predeterminada. No guardes datos personales de clientes, credenciales, material de revisión o documentación interna en el repositorio.
- Fuentes Inter y Manrope bajo OFL e iconos Lucide con licencias en assets. Fotografías ilustrativas generadas para este proyecto. El catálogo contiene identificadores de los originales y hashes. El proceso escribe el registro de uso en un archivo local excluido de Git.
