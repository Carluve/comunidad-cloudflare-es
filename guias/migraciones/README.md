[Inicio](../../README.md) › [Guías](../README.md) › Migraciones

# Migrar a Cloudflare

> **En una frase:** Ocho migraciones habituales, cada una con cuándo tiene sentido, requisitos, pasos, cómo probar sin cortar el servicio, cómo volver atrás, coste y riesgos.

Todas siguen el mismo patrón: **montar en paralelo, probar con tráfico real o de prueba, cambiar el tráfico y conservar el origen hasta estar seguro.** Ninguna exige apagar lo que ya funciona antes de tiempo.

| Migración | Desde | Hacia | Arquitectura |
| --- | --- | --- | --- |
| <img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="" align="absmiddle"> [Pages a Workers](pages-a-workers.md) | Cloudflare Pages | Workers con Static Assets | [01](../../arquitecturas/01-web-estatica-workers-assets/) |
| <img src="../../img/iconos/naranja/g-app-window.svg" width="24" height="24" alt="" align="absmiddle"> [Otro alojamiento de frontend](frontend-a-workers.md) | Un alojamiento de webs y SSR | Workers | [01](../../arquitecturas/01-web-estatica-workers-assets/), [10](../../arquitecturas/10-ecommerce-headless/) |
| <img src="../../img/iconos/naranja/r2.svg" width="24" height="24" alt="" align="absmiddle"> [Bucket S3 a R2](bucket-s3-a-r2.md) | Cualquier almacenamiento compatible con S3 | R2 (Super Slurper y Sippy) | [05](../../arquitecturas/05-subida-ficheros-r2-queues/), [17](../../arquitecturas/17-imagenes-video/) |
| <img src="../../img/iconos/naranja/hyperdrive.svg" width="24" height="24" alt="" align="absmiddle"> [Bases de datos](bases-de-datos.md) | Postgres o MySQL | Hyperdrive, D1 o PlanetScale | [02](../../arquitecturas/02-api-workers-d1/), [13](../../arquitecturas/13-saas-multiinquilino/) |
| <img src="../../img/iconos/naranja/images.svg" width="24" height="24" alt="" align="absmiddle"> [Imágenes y vídeo](imagenes-y-video.md) | Otro servicio de imágenes o vídeo | Images y Stream | [17](../../arquitecturas/17-imagenes-video/) |
| <img src="../../img/iconos/naranja/waf.svg" width="24" height="24" alt="" align="absmiddle"> [CDN o WAF](cdn-o-waf.md) | Otro CDN o WAF | Cloudflare (DNS completo o CNAME) | [21](../../arquitecturas/21-application-security-completa/) |
| <img src="../../img/iconos/naranja/workflows.svg" width="24" height="24" alt="" align="absmiddle"> [Funciones y cron](funciones-y-cron.md) | Funciones serverless y tareas programadas | Workers, Workflows y Cron Triggers | [11](../../arquitecturas/11-webhooks-colas/), [12](../../arquitecturas/12-cron-jobs-workflows/) |
| <img src="../../img/iconos/naranja/access.svg" width="24" height="24" alt="" align="absmiddle"> [VPN a Access y Tunnel](vpn-a-access-y-tunnel.md) | Una VPN de acceso remoto | Access y Tunnel | [07](../../arquitecturas/07-panel-interno-access/) |

Los proveedores de origen se nombran solo como punto de partida. No comparamos productos de otras empresas.

Todas las guías se comprobaron en la documentación oficial el **08-12-2026**. Las fuentes están en [FUENTES.md](../../FUENTES.md#migraciones).
