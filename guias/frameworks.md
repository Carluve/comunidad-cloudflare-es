[Inicio](../README.md) › [Guías](README.md) › Frameworks

# Frameworks en Workers

> **En una frase:** Qué frameworks web y SDK propios funcionan en Workers según la documentación oficial, cómo se crea el proyecto, en qué estado están, con qué bindings trabajan y en qué arquitecturas del repositorio encajan.

```mermaid
flowchart TD
    Q{"¿Qué construyes?"}
    Q -- "Web de contenido" --> A["Astro o EmDash"]
    Q -- "App web completa" --> R["React Router, Next.js, SvelteKit, Nuxt…"]
    Q -- "API" --> H["Hono"]
    Q -- "Agente o tiempo real" --> AG["Agents SDK"]
    Q -- "Trabajo de varios pasos" --> WF["Workflows"]
```

**Lo esencial**

1. Todos se despliegan como un Worker con Static Assets: el front se sirve sin coste y el servidor tiene los mismos bindings que cualquier Worker.
2. Proyecto nuevo: `npm create cloudflare@latest -- mi-app --framework=<nombre>` (C3). Proyecto existente: `npx wrangler setup`, que configura el adaptador y crea `wrangler.jsonc`.
3. En el desarrollo local, el plugin de Vite de Cloudflare ejecuta tu código en el mismo runtime que producción (workerd), con los bindings simulados.
4. Para Next.js, Cloudflare recomienda hoy **vinext**, que está en beta. OpenNext sigue disponible.

Comprobado en la documentación oficial el **08-12-2026**.

<details>
<summary><strong>Detalle</strong>: tabla de frameworks, SDK propios, fichas de los recomendados y fuentes</summary>

## Estado de soporte: cómo leerlo

- **GA**: anunciado como disponible para producción en el [changelog del 08-04-2025](https://developers.cloudflare.com/changelog/post/2025-04-08-fullstack-on-workers/) (React Router, Astro, Hono, Vue, Nuxt y SvelteKit).
- **Beta**: la guía oficial lo dice expresamente.
- **Guía oficial**: tiene guía en la documentación de Workers, pero no declara estado. Pruébalo antes de llevarlo a producción.

## Frameworks web

| Framework | Qué es | Cómo se crea | Estado | Encaja en |
| --- | --- | --- | --- | --- |
| [Astro](#astro) | Webs de contenido con islas de interactividad | `npm create cloudflare@latest -- mi-app --framework=astro` | GA | [01](../arquitecturas/01-web-estatica-workers-assets/), [08](../arquitecturas/08-cms-emdash/), [10](../arquitecturas/10-ecommerce-headless/) |
| [EmDash](#emdash) | Gestor de contenidos sobre Astro, D1 y R2 | `npm create emdash@latest -- mi-sitio` | Guía oficial | [08](../arquitecturas/08-cms-emdash/) |
| [React + Vite](#react--vite) | SPA de React con el plugin de Vite de Cloudflare y API en el mismo Worker | `npm create cloudflare@latest -- mi-app --framework=react` | Guía oficial | [01](../arquitecturas/01-web-estatica-workers-assets/), [07](../arquitecturas/07-panel-interno-access/) |
| [React Router](#react-router) | Antes Remix: app de React con SSR, *loaders* y acciones | `npm create cloudflare@latest -- mi-app --framework=react-router` | GA | [10](../arquitecturas/10-ecommerce-headless/), [13](../arquitecturas/13-saas-multiinquilino/) |
| Remix 3 | Nueva versión de Remix sobre Vite+ y la CLI `cf` | Ver la [guía](https://developers.cloudflare.com/workers/framework-guides/web-apps/remix/) | Beta (usa el plugin de Vite y `cf` en beta) | — |
| [Next.js](#nextjs) | Framework de React con SSR, RSC y Server Actions | `create-vinext-app` o `npx vinext check` en un proyecto existente | Beta (vinext); OpenNext como alternativa | [10](../arquitecturas/10-ecommerce-headless/), [13](../arquitecturas/13-saas-multiinquilino/) |
| Vue | SPA de Vue con el plugin de Vite | `npm create cloudflare@latest -- mi-app --framework=vue` | GA | [01](../arquitecturas/01-web-estatica-workers-assets/) |
| Nuxt | Framework de Vue con SSR | `npm create cloudflare@latest -- mi-app --framework=nuxt` | GA | [10](../arquitecturas/10-ecommerce-headless/), [13](../arquitecturas/13-saas-multiinquilino/) |
| SvelteKit | Framework de Svelte con SSR | `npm create cloudflare@latest -- mi-app --framework=svelte` | GA | [10](../arquitecturas/10-ecommerce-headless/), [13](../arquitecturas/13-saas-multiinquilino/) |
| TanStack Start | Framework de React con SSR sobre el plugin de Vite | `npm create cloudflare@latest -- mi-app --framework=tanstack-start` | Guía oficial | [13](../arquitecturas/13-saas-multiinquilino/) |
| RedwoodSDK | Framework de React pensado para Workers | `npx create-rwsdk mi-app` | Guía oficial | [13](../arquitecturas/13-saas-multiinquilino/) |
| Angular | Framework de Google para apps web | `npm create cloudflare@latest -- mi-app --framework=angular` | Guía oficial | [13](../arquitecturas/13-saas-multiinquilino/) |
| Analog | Meta-framework de Angular | `npm create cloudflare@latest -- mi-app --framework=analog` | Guía oficial | — |
| SolidStart | Framework de Solid con SSR | `npm create cloudflare@latest -- mi-app --framework=solid --experimental` | Beta | — |
| Qwik | Framework con carga diferida extrema | `npm create cloudflare@latest -- mi-app --framework=qwik` | Guía oficial | [01](../arquitecturas/01-web-estatica-workers-assets/) |
| Vike | Capa SSR/SPA/SSG sobre Vite | Ver la [guía](https://developers.cloudflare.com/workers/framework-guides/web-apps/vike/) | Guía oficial | — |
| Waku | Framework mínimo de React Server Components | `npm create cloudflare@latest mi-app -- --framework=waku` | Guía oficial | — |
| Docusaurus | Sitios de documentación | `npm create cloudflare@latest -- mi-app --framework=docusaurus` | Guía oficial | [01](../arquitecturas/01-web-estatica-workers-assets/) |
| Gatsby | Generador de sitios estáticos de React | `npm create cloudflare@latest -- mi-app --framework=gatsby` | Guía oficial | [01](../arquitecturas/01-web-estatica-workers-assets/) |
| Foldkit, fate | Frameworks más nuevos con guía propia | Ver [web apps](https://developers.cloudflare.com/workers/framework-guides/web-apps/) | Guía oficial | — |
| Microfrontends | Varios Workers detrás de un Worker router | Plantilla desde el panel | Guía oficial | [15](../arquitecturas/15-workers-for-platforms/) |

## APIs

| Framework | Qué es | Cómo se crea | Estado | Encaja en |
| --- | --- | --- | --- | --- |
| [Hono](#hono) | Framework de rutas pequeño y rápido, con tipos para `env` | `npm create cloudflare@latest -- mi-api` (plantilla «Hello World») e instalar `hono`, o la plantilla de la [guía](https://developers.cloudflare.com/workers/framework-guides/web-apps/more-web-frameworks/hono/) | GA | [02](../arquitecturas/02-api-workers-d1/), [03](../arquitecturas/03-sala-tiempo-real-durable-objects/), [05](../arquitecturas/05-subida-ficheros-r2-queues/), [06](../arquitecturas/06-api-publica-api-shield/), [11](../arquitecturas/11-webhooks-colas/), [14](../arquitecturas/14-cloudflare-for-saas/), [15](../arquitecturas/15-workers-for-platforms/), [16](../arquitecturas/16-backend-app-movil/), [17](../arquitecturas/17-imagenes-video/), [18](../arquitecturas/18-analitica-logs/), [19](../arquitecturas/19-rag-ai-search/) |
| FastAPI y Flask | APIs en Python Workers | Con `pywrangler`, ver la [guía de FastAPI](https://developers.cloudflare.com/workers/languages/python/packages/fastapi/) | Guía oficial | [02](../arquitecturas/02-api-workers-d1/) si tu equipo es de Python |
| Expo | Hosting de las rutas de API de una app de Expo en el runtime de Workers | Ver la [documentación de Expo](https://docs.expo.dev/eas/hosting/reference/worker-runtime/) | Externa | [16](../arquitecturas/16-backend-app-movil/) |

## SDK y APIs propios de Cloudflare

| SDK | Qué es | Cómo se crea | Bindings | Encaja en |
| --- | --- | --- | --- | --- |
| [Agents SDK](#agents-sdk) (`agents`) | Clases `Agent` y `AIChatAgent` sobre Durable Objects: estado, SQLite, WebSockets, tareas programadas, MCP y `useAgent` en React | `npm create cloudflare@latest -- mi-agente --type=hello-world --lang=ts` y `npm i agents`; o la [guía rápida](https://developers.cloudflare.com/agents/getting-started/quick-start/) | Durable Objects (obligatorio), Workers AI, AI Gateway, AI Search, D1, R2 | [04](../arquitecturas/04-agente-ia-agents-sdk/), [19](../arquitecturas/19-rag-ai-search/), [20](../arquitecturas/20-inferencia-ai-gateway/) |
| [Workflows](#workflows) | Clase `WorkflowEntrypoint` con `step.do`, `step.sleep` y `step.waitForEvent`: trabajos de varios pasos que se reanudan solos | `npm create cloudflare@latest workflows-starter -- --template "cloudflare/workflows-starter"` | `workflows` y cualquier binding en los pasos | [10](../arquitecturas/10-ecommerce-headless/), [11](../arquitecturas/11-webhooks-colas/), [12](../arquitecturas/12-cron-jobs-workflows/) |
| [RPC](#rpc-entre-workers) | Llamar a métodos de otro Worker o de un Durable Object como funciones (`WorkerEntrypoint`, `DurableObject`) | Sin plantilla: se declara un service binding | `services`, `durable_objects` | [07](../arquitecturas/07-panel-interno-access/), [13](../arquitecturas/13-saas-multiinquilino/), [15](../arquitecturas/15-workers-for-platforms/) |
| [Plugin de Vite](#plugin-de-vite) (`@cloudflare/vite-plugin`) | Ejecuta el código de servidor en workerd durante `vite dev` y genera la salida para desplegar | `npm i -D vite @cloudflare/vite-plugin wrangler` | Todos, simulados en local | Base de React, Vue, React Router y TanStack Start |

## Fichas de los recomendados

### Astro

Para webs de contenido, documentación y marketing. Con el adaptador `@astrojs/cloudflare`, las páginas estáticas se sirven como Static Assets y las dinámicas se renderizan en el Worker con acceso a `env` (D1, KV, R2). Es la base de EmDash. [Guía](https://developers.cloudflare.com/workers/framework-guides/web-apps/astro/).

### EmDash

Gestor de contenidos completo sobre Astro: entradas y usuarios en D1, medios en R2, sesiones en KV, Images y Cron Triggers; los plugins se ejecutan aislados en Dynamic Workers (requiere Workers Paid). Trae un servidor MCP. [Guía](https://developers.cloudflare.com/workers/framework-guides/web-apps/emdash/).

### React + Vite

SPA con API en el mismo Worker: el plugin de Vite compila el front a Static Assets y el código de servidor al Worker. Opción sencilla para paneles internos. [Guía](https://developers.cloudflare.com/workers/framework-guides/web-apps/react/).

### React Router

App completa con SSR: los *loaders* y las acciones reciben el contexto de Cloudflare con los bindings. Encaja en tiendas y SaaS. [Guía](https://developers.cloudflare.com/workers/framework-guides/web-apps/react-router/).

### Next.js

Cloudflare recomienda [vinext](https://developers.cloudflare.com/workers/framework-guides/web-apps/nextjs/) para Next.js en Workers: soporta SSR, RSC, Server Actions, *route handlers* y *middleware*. Está en beta: antes de migrar una app en producción, ejecuta `npx vinext check` y revisa su tabla de compatibilidad. El [adaptador OpenNext](https://developers.cloudflare.com/workers/framework-guides/web-apps/opennext/) sigue disponible para apps existentes.

### Hono

El framework por defecto para APIs en este repositorio: rutas, *middleware* (CORS, JWT, validación) y tipos para `c.env`, sin dependencias pesadas. [Guía](https://developers.cloudflare.com/workers/framework-guides/web-apps/more-web-frameworks/hono/).

### Agents SDK

Cada agente es un Durable Object con nombre: estado sincronizado con el cliente, SQLite, WebSockets con hibernación, `schedule()` y herramientas MCP. Con `createAI` (de `agents/models/ai-sdk`) se llama a modelos con respaldo. [Documentación](https://developers.cloudflare.com/agents/).

### Workflows

Ejecución duradera: cada `step.do` se reintenta por separado y guarda su resultado; las esperas de `step.sleep` y `step.waitForEvent` no consumen CPU. [Guía](https://developers.cloudflare.com/workflows/get-started/guide/).

### RPC entre Workers

Un `WorkerEntrypoint` expone métodos que otro Worker llama por service binding, sin pasar por Internet y sin URL pública. Ver [Workers que se llaman](../buenas-practicas/workers-que-se-llaman.md) y la [referencia de RPC](https://developers.cloudflare.com/workers/runtime-apis/rpc/).

### Plugin de Vite

Une el desarrollo local con el runtime real: `vite dev` ejecuta el Worker en workerd con sus bindings y `vite build` deja la salida lista para Wrangler. [Documentación](https://developers.cloudflare.com/workers/vite-plugin/).

## Fuentes

- [Framework guides](https://developers.cloudflare.com/workers/framework-guides/) y [web apps](https://developers.cloudflare.com/workers/framework-guides/web-apps/), consultadas el 08-12-2026.
- [Automatic configuration](https://developers.cloudflare.com/workers/framework-guides/automatic-configuration/) (`wrangler setup`), página del 05-11-2026.
- [Full-stack frameworks GA](https://developers.cloudflare.com/changelog/post/2025-04-08-fullstack-on-workers/), 08-04-2025.
- Guías de [Next.js con vinext](https://developers.cloudflare.com/workers/framework-guides/web-apps/nextjs/) y [Solid](https://developers.cloudflare.com/workers/framework-guides/web-apps/more-web-frameworks/solid/), donde consta el estado beta.

</details>
