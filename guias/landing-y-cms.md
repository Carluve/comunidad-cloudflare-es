[Inicio](../README.md) › [Guías](README.md) › Landing pages y CMS

# Landing pages y gestores de contenidos

> **En una frase:** Las opciones reales hoy para montar una landing o una web con gestor de contenidos sobre Cloudflare, con su plantilla oficial, su despliegue y su coste.

```mermaid
flowchart TD
    Q{"¿Quién edita el contenido?"}
    Q -- "El equipo técnico, en el repositorio" --> A["Astro en Static Assets"]
    Q -- "Marketing, con un panel" --> E["EmDash o Payload sobre Workers"]
    Q -- "Ya usáis WordPress" --> W["WordPress con APO"]
```

**Lo esencial**

1. **Landing sin panel:** Astro (u otro generador) en Static Assets. Coste de cómputo: 0 $.
2. **CMS nativo de Workers:** EmDash, la guía oficial de Cloudflare para un CMS sobre Astro, D1 y R2.
3. **CMS *headless* con plantilla de un clic:** Payload, con D1 y R2.
4. **WordPress existente:** se queda en su hosting y Cloudflare sirve el HTML desde la caché con APO.
5. Formularios con Turnstile y un Worker que guarda en D1: sin servicios externos.

Comprobado el **08-12-2026** en la documentación oficial y en el blog de Cloudflare.

<details>
<summary><strong>Detalle</strong>: comparación, despliegue, coste, formularios y fuentes</summary>

## Comparación

| Opción | Para quién | Cómo se despliega | Coste mensual orientativo | Arquitectura |
| --- | --- | --- | --- | --- |
| **Astro en Static Assets** | Landing, web corporativa o documentación editada en el repositorio | `npm create cloudflare@latest -- mi-web --framework=astro`, o la plantilla oficial `astro-blog-starter-template` | 0 $ (Free); 20 $ con el plan Pro de la zona si quieres las reglas gestionadas completas | [01](../arquitecturas/01-web-estatica-workers-assets/) |
| **EmDash** | Web con panel para marketing, blog, plugins y servidor MCP | `npm create emdash@latest -- mi-sitio` y desplegar: Wrangler crea D1, R2 y KV | Desde 5 $ (Workers Paid, que necesitan los plugins aislados) | [08](../arquitecturas/08-cms-emdash/) |
| **Payload** | CMS *headless* con panel de administración y API para tu front | Plantilla oficial de Payload con botón «Deploy to Cloudflare», que crea el Worker con D1 y R2 | Desde 5 $ (Workers Paid) más el uso de D1 y R2; ver la nota sobre el plan en «Sin confirmar» | [08](../arquitecturas/08-cms-emdash/) como referencia de piezas |
| **Astro + CMS *headless* externo** | Equipos que ya tienen un CMS *headless* | El front en Workers lee el contenido por API en el *build* o en cada petición (con caché) | 0-5 $ en Cloudflare más el CMS externo | [01](../arquitecturas/01-web-estatica-workers-assets/) |
| **WordPress con APO** | Sitios WordPress que no se van a migrar | Plugin de Cloudflare en WordPress, DNS completo en Cloudflare, APO activado | 5 $ sobre el plan Free; incluido en Pro (20 $) y Business, más tu hosting | [09](../arquitecturas/09-wordpress-apo/) |

## Lo que conviene saber

- **Static Assets no se cobra.** Las peticiones que sirven un fichero estático no cuentan como peticiones de Workers ([precios de Workers](https://developers.cloudflare.com/workers/platform/pricing/)).
- **Pon un dominio propio desde el primer día.** En `workers.dev` no se aplican las reglas de tu zona (WAF, bots, rate limiting). Ver [Empezar con Cloudflare](empezar.md#1-workersdev-y-dominio-propio).
- **EmDash** es la respuesta de la documentación de Astro en Workers a «quiero un CMS»: la guía de Astro remite a EmDash ([guía de Astro](https://developers.cloudflare.com/workers/framework-guides/web-apps/astro/)).
- **Payload** tiene plantilla del propio equipo de Payload, presentada en el blog de Cloudflare el 30-09-2025 ([Payload on Workers](https://blog.cloudflare.com/payload-cms-workers/)).
- **Tamaño del Worker:** el límite actual es de 64 MiB sin comprimir en los dos planes ([límites de Workers](https://developers.cloudflare.com/workers/platform/limits/)). Algunas guías de la comunidad sobre Payload piden Workers Paid por un límite de 3 MB que ya no figura en la documentación.

## Formulario de contacto sin servicios externos

1. Turnstile en el formulario (sin coste).
2. Un Worker en la misma web valida el token de Turnstile en el servidor y guarda el envío en D1.
3. Opcional: una cola avisa al equipo por correo o por un webhook ([11](../arquitecturas/11-webhooks-colas/)).

Guía paso a paso: [Turnstile en un formulario](../buenas-practicas/seguridad/turnstile-formulario.md).

## Sin confirmar

- Si la plantilla de Payload necesita hoy Workers Paid: lo dicen *forks* de la comunidad por un límite de tamaño antiguo; no lo hemos comprobado desplegándola.
- Plantillas de otros CMS *headless* para Workers: no hemos encontrado plantillas oficiales más allá de las citadas.

## Fuentes

- [EmDash](https://developers.cloudflare.com/workers/framework-guides/web-apps/emdash/) (página del 05-11-2026)
- [Astro](https://developers.cloudflare.com/workers/framework-guides/web-apps/astro/) y [plantillas oficiales](https://github.com/cloudflare/templates) (lista consultada el 08-12-2026)
- [Payload on Workers](https://blog.cloudflare.com/payload-cms-workers/), blog de Cloudflare
- [APO](https://developers.cloudflare.com/automatic-platform-optimization/)
- [Límites de Workers](https://developers.cloudflare.com/workers/platform/limits/)

</details>
