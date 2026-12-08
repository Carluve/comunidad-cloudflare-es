[Inicio](../../README.md) › [Guías](../README.md) › [Migraciones](README.md) › Frontend a Workers

# De otro alojamiento de frontend a Workers

> **En una frase:** Una web estática, una SPA o una aplicación con SSR (Astro, Next.js, Nuxt, SvelteKit, React Router, TanStack Start) se despliega en un único Worker que sirve los estáticos y ejecuta el servidor.

## Cuándo tiene sentido

- Quieres el frontend, la API y los datos (D1, R2, KV, Durable Objects) en la misma plataforma y con bindings, sin claves entre servicios.
- Tu framework tiene adaptador para Workers ([frameworks](../frameworks.md)).
- No encaja si dependes de módulos nativos de Node.js (por ejemplo `sharp` o `canvas`) o escribes en el sistema de ficheros en tiempo de ejecución: en Workers no funcionan.

## Requisitos

- El dominio como zona en tu cuenta de Cloudflare, o un plan para llevarlo ([CDN o WAF](cdn-o-waf.md)).
- Del panel del alojamiento actual: el comando de compilación, el directorio de salida y las variables de entorno.
- Las aplicaciones con SSR suelen necesitar Workers Paid: el plan Free da 10 ms de CPU por petición.

## Pasos

1. Instala las dependencias antes de nada: la configuración automática no detecta el framework sin `node_modules`.
2. Fija el `name` del Worker a mano (las herramientas toman el de `package.json`, que suele ser el de una plantilla) y usa una `compatibility_date` de 2026-08-04 o posterior: así Node.js compat viene activado.
3. **Web estática o SPA:**

   ```jsonc
   {
     "name": "mi-web",
     "compatibility_date": "2026-12-08",
     "assets": {
       "directory": "./dist",
       "not_found_handling": "single-page-application" // solo para SPA
     }
   }
   ```

4. **Con SSR:** cambia el adaptador del alojamiento anterior por el de Cloudflare. La documentación tiene guías probadas para Astro (`@astrojs/cloudflare`), Next.js (vinext), Nuxt (preset `cloudflare_module`), React Router y SvelteKit (`adapter-cloudflare`) y TanStack Start. Si tu framework no aparece, `npx wrangler setup` intenta configurarlo solo.
5. Añade `.wrangler/` y `.dev.vars*` a `.gitignore`. Si tienes varias cuentas, define `CLOUDFLARE_ACCOUNT_ID`.
6. Equivalencias habituales: almacenamiento de claves a KV, ficheros a R2, configuración global a variables o KV, tareas programadas a Cron Triggers ([funciones y cron](funciones-y-cron.md)).
7. Despliegue continuo con Workers Builds, con el mismo comando de compilación que usabas y `npx wrangler deploy` como comando de despliegue.

## Probar sin cortar el servicio

- Prueba en la URL de `workers.dev` o en una URL de vista previa mientras el alojamiento anterior sigue sirviendo el dominio.
- En `workers.dev`, Cloudflare sirve un `robots.txt` propio si tu aplicación no tiene uno: no lo tomes como el de producción.
- Compara rutas clave, cabeceras, redirecciones y tiempos con las dos versiones en paralelo.

## Cambiar el tráfico y marcha atrás

- Añade el Custom Domain al Worker (**Settings › Domains & Routes**). Si el nombre ya tiene un CNAME hacia el alojamiento anterior, bórralo justo antes; apunta antes su valor.
- **Marcha atrás:** quita el Custom Domain y restaura el registro DNS anterior. No des de baja el alojamiento anterior hasta que el Worker lleve un tiempo estable.

## Coste y riesgos

- **Coste:** los estáticos no se cobran; el SSR se cobra por petición y CPU de Workers. Usa el bloque de coste de la [arquitectura 01](../../arquitecturas/01-web-estatica-workers-assets/) o la [10](../../arquitecturas/10-ecommerce-headless/) como referencia.
- **Riesgos:** dependencias de Node.js no compatibles, límites de CPU en Free y funciones propias del alojamiento anterior (por ejemplo, regeneración incremental) que hay que rehacer.

**Arquitecturas relacionadas:** [01. Web estática](../../arquitecturas/01-web-estatica-workers-assets/), [10. Comercio headless](../../arquitecturas/10-ecommerce-headless/).

Fuentes: [Migrate from Vercel to Workers](https://developers.cloudflare.com/workers/static-assets/migration-guides/vercel-to-workers/) (11-11-2026), [Migrate from Netlify to Workers](https://developers.cloudflare.com/workers/static-assets/migration-guides/netlify-to-workers/) (23-04-2026).
