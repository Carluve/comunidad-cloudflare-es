[Inicio](../../README.md) › [Arquitecturas](../README.md) › [Web y contenidos](../README.md#web-y-contenidos) · [08 →](../08-cms-emdash/)

# 01. Web estática con Workers Static Assets

<img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers"> <img src="../../img/iconos/naranja/cache.svg" width="24" height="24" alt="Static Assets" title="Static Assets">

> **En una frase:** Una web de ficheros (HTML, CSS, imágenes) servida desde la red de Cloudflare, con un Worker solo para las rutas que necesitan código.

![Diagrama de la arquitectura 01: Web estática con Workers Static Assets. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Qué es y para qué sirve.** Una web que son sobre todo ficheros ya hechos se sirve desde la red de Cloudflare con *Static Assets*, gratis y sin servidor. Solo las rutas que necesitan lógica (un formulario, una API pequeña) ejecutan un [Worker](../../CONCEPTOS.md#worker). Es el punto de partida más barato y sencillo.

**Lo esencial**

1. Sube la carpeta de la web con Workers Static Assets.
2. Pon la web en tu dominio, no en workers.dev.
3. Usa un Worker solo para las rutas dinámicas.
4. Las peticiones a ficheros estáticos no se cobran.

**Familia:** web y contenidos  
**Nivel:** básico  
**Piezas:** Workers, Static Assets  
**Framework recomendado:** [Astro](../../guias/frameworks.md#astro) (o [React + Vite](../../guias/frameworks.md#react--vite) si es una SPA)  
**Precio orientativo:** 0 $/mes (Free) a 20 $/mes con el plan Pro en la zona  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, cuándo usarla, coste, límites, seguridad y código</summary>

> Publicar una web estática o una SPA (Astro, Vite, React, Vue, documentación) en la red de Cloudflare, con la opción de añadir lógica en un Worker cuando haga falta.


## Cómo funciona

1. Compilas la web (`npm run build`) y la carpeta de salida se sube como Static Assets con el Worker.
2. Si la petición coincide con un fichero, se sirve directamente, **sin ejecutar el Worker** y sin coste.
3. Si no coincide (o configuras `run_worker_first` para ciertas rutas), se ejecuta el Worker: ahí va tu API, redirecciones o autenticación.
4. Para SPA, `not_found_handling: "single-page-application"` devuelve `index.html` en rutas desconocidas.

## Cuándo usarla y cuándo no

**Úsala si…**

- Webs de marketing, blogs, documentación, landings de producto.
- SPA que consumen una API (propia o de terceros).
- Proyectos nuevos que antes irían a Pages: la documentación oficial tiene guía de migración de Pages a Workers.

**No la uses si… (y qué usar)**

- Si cada página depende de datos del usuario en servidor (SSR intensivo): usa el adaptador de tu framework para Workers, con la misma base.
- Si tienes más ficheros de los que permite una versión (ver límites): divide o usa R2 para los contenidos pesados.

## Cómo escala y sus límites

- Las peticiones a Static Assets no se cobran ni tienen límite: una web estática escala sola.
- Si añades lógica en el Worker (formularios, cabeceras), esas peticiones sí cuentan como peticiones de Workers.

- 20 000 ficheros por versión (Workers Free) / 100 000 (Workers Paid).
- 25 MiB por fichero.

Fuente: [Workers limits](https://developers.cloudflare.com/workers/platform/limits/).

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | Static Assets | R2 para ficheros grandes o que suben los usuarios ([05](../05-subida-ficheros-r2-queues/)). |
| Base de datos | Ninguna | D1 cuando la web necesite guardar algo ([02](../02-api-workers-d1/)). |
| IA y modelos | Ninguno | AI Search si quieres un buscador con IA sobre tu web ([19](../19-rag-ai-search/)). |

Guías: [almacenamiento y base de datos](../../guias/elegir-almacenamiento-y-base-de-datos.md) y [modelos de IA](../../guias/elegir-modelos-de-ia.md).

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| DDoS | Mitigación automática | Todos |
| WAF: reglas gestionadas | Poco que proteger si no hay formularios; actívalas si los hay | Free Managed Ruleset en todos; completas desde Pro |
| Bots | Bot Fight Mode contra el *scraping* agresivo | Todos |
| Turnstile | Si añades un formulario | Todos, sin coste |
| Client-side security | Vigila los scripts de terceros (analítica, chat) | Monitor en todos |

Más en [application security de punta a punta](../../guias/application-security.md).

## Precio: MVP, crecimiento y escala

<!-- costes:01 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Tráfico | Peticiones a Static Assets: gratis e ilimitadas |
| Plan de zona | Free en MVP y crecimiento; Pro cuando quieres las reglas gestionadas completas del WAF |

| Escenario | Total al mes |
| --- | --- |
| MVP | **0,00 $** |
| Crecimiento | **0,00 $** |
| Escala | **20,00 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Sin conceptos de pago | | | 0,00 $ |
| **Total** | | | **0,00 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Sin conceptos de pago | | | 0,00 $ |
| **Total** | | | **0,00 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Plan Pro | Plan Pro en la zona | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **20,00 $** |

Si añades lógica (formularios, API) entra Workers Paid: ver 02.

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:01 -->

## Seguridad

- Dominio propio (Custom Domain) y `workers_dev: false` (ver [checklist](../../buenas-practicas/worker-en-produccion.md#1-dominio-propio-en-lugar-de-workersdev)).
- Cabeceras de seguridad con un fichero `_headers` en la carpeta pública.
- Si hay zona privada (borradores, intranet), protégela con Access.

## Código mínimo

```jsonc
// wrangler.jsonc
{
  "name": "mi-web",
  "compatibility_date": "2026-12-07",
  "main": "src/worker.ts",
  "assets": {
    "directory": "./dist",
    "binding": "ASSETS",
    "not_found_handling": "single-page-application",
    "run_worker_first": ["/api/*"]
  },
  "routes": [{ "pattern": "www.example.com", "custom_domain": true }],
  "workers_dev": false
}
```

```ts
// src/worker.ts: solo se ejecuta para /api/* (y lo que no sea un fichero)
export default {
  async fetch(request, env): Promise<Response> {
    const url = new URL(request.url);
    if (url.pathname === "/api/salud") return Response.json({ ok: true });
    return env.ASSETS.fetch(request);
  },
} satisfies ExportedHandler<Env>;
```

```text
# dist/_headers
/*
  X-Content-Type-Options: nosniff
  Referrer-Policy: strict-origin-when-cross-origin
```

Si no necesitas lógica, quita `main` y `run_worker_first`: solo Static Assets.

</details>

## Enlaces oficiales

- [Static Assets](https://developers.cloudflare.com/workers/static-assets/)
- [Routing de Static Assets](https://developers.cloudflare.com/workers/static-assets/routing/)
- [Cabeceras con `_headers`](https://developers.cloudflare.com/workers/static-assets/headers/)
- [Migrar de Pages a Workers](https://developers.cloudflare.com/workers/static-assets/migration-guides/migrate-from-pages/)
