[Inicio](../../README.md) › [Guías](../README.md) › [Migraciones](README.md) › Pages a Workers

# De Cloudflare Pages a Workers con Static Assets

> **En una frase:** Mismo sitio y mismo coste de estáticos, pero en Workers, donde tienes Durable Objects, Cron Triggers, Workflows y mejor observabilidad.

## Cuándo tiene sentido

- Vas a empezar algo nuevo: la documentación de Pages recomienda empezar los proyectos nuevos en Workers.
- Necesitas algo que Pages no tiene: Durable Objects, Cron Triggers, Queues como consumidor o Workflows en el mismo Worker.
- Si el sitio es estático, funciona y no va a crecer, no hay prisa.

## Requisitos

- Wrangler reciente y el dominio en una zona de tu cuenta de Cloudflare (Custom Domains solo funciona con zonas de la cuenta).
- La lista de variables, secretos y bindings del proyecto de Pages.

## Pasos

1. **Fichero de configuración.** Crea `wrangler.jsonc` en la raíz:

   ```jsonc
   {
     "name": "mi-sitio",
     "compatibility_date": "2026-12-08",
     "assets": {
       "directory": "./dist",                         // sustituye a pages_build_output_dir
       "not_found_handling": "single-page-application" // o "404-page"; Pages lo deducía solo
     },
     "workers_dev": false,
     "preview_urls": false
   }
   ```

2. **Ficheros que Pages ignoraba.** Crea `.assetsignore` dentro del directorio de estáticos con `node_modules`, `.DS_Store`, `.git` y `/_routes.json`.
3. **`_headers` y `_redirects`.** Funcionan igual: déjalos en el directorio de estáticos.
4. **Funciones.**
   - Con un framework: cambia el adaptador de Pages por el de Workers ([frameworks](../frameworks.md)).
   - Con una carpeta `functions/`: compílala con `npx wrangler pages functions build --outdir=./dist/worker/` y pon `"main": "./dist/worker/index.js"`. Este comando no lee tu configuración: pasa `--compatibility-date` y `--compatibility-flags` a mano.
   - Con `_worker.js`: sácalo del directorio de estáticos y apúntalo con `main`.
   - `_routes.json` se sustituye por `assets.run_worker_first`.
   - Si reescribes a mano: `context.env` pasa a `env`, `context.waitUntil()` a `ctx.waitUntil()` y `context.next()` a `env.ASSETS.fetch(request)` (necesita `"assets": { "binding": "ASSETS" }`).
5. **Variables y secretos.** Los bindings van en `wrangler.jsonc`; los secretos, con `npx wrangler secret put` o en el panel. En Workers las variables de compilación y las de ejecución se configuran por separado.
6. **Compilación continua.** Conecta el repositorio a Workers Builds (**Workers & Pages › Create › Import a repository**) y desactiva los despliegues automáticos del proyecto de Pages. Cambia `CF_PAGES` por `WORKERS_CI` y `CF_PAGES_BRANCH` por `WORKERS_CI_BRANCH` en tus scripts.
7. **Comandos.** `wrangler pages dev` pasa a ser `wrangler dev` (puerto 8787 en lugar de 8788) y `wrangler pages deploy`, `wrangler deploy`.

## Probar sin cortar el servicio

- Despliega con `workers_dev: true` o con URLs de vista previa y prueba ahí (protegidas con Access si el contenido no es público).
- Opcional: añade una ruta temporal del Worker en la zona para probar con tráfico de producción mientras Pages sigue activo.

## Cambiar el dominio

Un Custom Domain no se puede añadir sobre un nombre que ya tiene un CNAME, como el de Pages. Por eso hay un momento de corte:

1. Apunta el registro DNS actual y la configuración del dominio en Pages.
2. Borra el CNAME de Pages en **DNS › Records** y quita el dominio en el proyecto de Pages (**Custom domains**).
3. En seguida, añade el Custom Domain al Worker (**Settings › Domains & Routes › Add › Custom domain**) y quita la ruta temporal.
4. Comprueba el dominio. Entre los pasos 2 y 3 puede haber unos segundos o minutos sin servicio: hazlo en una hora tranquila.

## Marcha atrás

Quita el Custom Domain del Worker y restaura el registro DNS y el dominio del proyecto de Pages que apuntaste. No borres el proyecto de Pages hasta que el Worker lleve un tiempo estable.

## Coste y riesgos

- **Coste:** las peticiones a estáticos no se cobran ni en Pages ni en Workers, y las de funciones se cobran igual en los dos.
- **Riesgo principal:** el corte del dominio. Mitígalo con la ruta temporal y una hora de poco tráfico.
- **Desfase de versiones:** durante un despliegue, una página HTML antigua puede pedir ficheros de una versión nueva. Revisa [Version skew](https://developers.cloudflare.com/workers/versions-and-deployments/version-skew/).

**Arquitectura relacionada:** [01. Web estática con Workers Static Assets](../../arquitecturas/01-web-estatica-workers-assets/).

Fuente: [Migrate from Pages to Workers](https://developers.cloudflare.com/workers/static-assets/migration-guides/migrate-from-pages/) (12-11-2026).
