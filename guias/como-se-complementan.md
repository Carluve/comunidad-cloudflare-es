# Cómo se complementan los productos

> **En una frase:** Los productos de Cloudflare son piezas que se conectan con *bindings* dentro de la misma red: un Worker en el centro, la zona delante y los datos, la IA y las colas al lado.

```mermaid
flowchart LR
    U["Usuario"] --> Z["Zona: DNS, caché, WAF, bots"]
    Z --> W["Workers"]
    W --> DATOS[("D1, KV, R2, Durable Objects, Hyperdrive")]
    W --> IA("Workers AI, AI Gateway, AI Search")
    W -.-> ASYNC[["Queues, Workflows, Cron"]]
    EQ["Equipo"] --> AC["Access"]
    AC --> W
```

**Lo esencial**

1. La **zona** decide qué entra: DNS, certificados, caché, WAF, bots y rate limiting.
2. **Workers** es el cómputo; todo lo demás se le conecta con un *binding*, sin claves ni red privada.
3. **Datos**, **IA** y **asíncrono** son piezas que se añaden según el caso.
4. **Access** pone identidad delante de lo interno; **Tunnel** conecta lo que no está en Cloudflare.

Comprobado en la documentación oficial el **08-12-2026**.

<details>
<summary><strong>Detalle</strong>: mapa de capas, qué pieza usar para qué y combinaciones habituales</summary>

## Mapa de capas

| Capa | Productos | Qué aporta | Arquitecturas |
| --- | --- | --- | --- |
| Entrada | DNS, SSL/TLS, CDN, Cloudflare for SaaS | Nombres, certificados, caché, dominios de cliente | 01, 09, 14 |
| Protección | DDoS, WAF, rate limiting, Bots, Turnstile, API Shield, Client-side security | Filtrar antes de ejecutar nada | 06, 21 |
| Cómputo | Workers, Static Assets, Workers for Platforms, Containers | Lógica, front, código de terceros, contenedores | 01, 02, 15 |
| Estado y datos | D1, KV, R2, Durable Objects, Hyperdrive | Guardar y coordinar | 02, 03, 05, 13 |
| Asíncrono | Queues, Workflows, Cron Triggers, Pipelines | Desacoplar, reintentar, programar, ingerir | 11, 12, 18 |
| Medios | Images, Stream | Servir imágenes y vídeo | 17 |
| IA | Workers AI, AI Gateway, AI Search, Vectorize, Agents SDK | Modelos, control, búsqueda, agentes | 04, 19, 20 |
| Acceso | Access, Tunnel | Identidad y conectividad privada | 07 |
| Observación | Workers Logs, Analytics Engine, Logpush | Ver qué pasa y guardarlo | 18 |

## Qué pieza para qué

| Necesito… | Pieza | En vez de… |
| --- | --- | --- |
| Responder a una petición HTTP | Worker | — |
| Hacer algo después, sin que el usuario espere | Queue o `ctx.waitUntil()` | Hacerlo en la petición |
| Un proceso de varios pasos que no puede quedarse a medias | Workflow | Encadenar colas a mano |
| Algo cada hora | Cron Trigger | Un servidor con cron |
| Un contador exacto, una sala, un carrito, un agente con memoria | Durable Object | KV (no es consistente al instante) |
| Ejecutar un binario o un entorno completo | Containers o Sandbox | Forzarlo en un Worker |
| Que mi Worker llame a otro sin pasar por Internet | Service binding o RPC | `fetch` a una URL pública |
| Que el equipo entre a lo interno | Access | IP permitidas o VPN |
| Llegar a un servidor que no está en Cloudflare sin abrir puertos | Tunnel | Exponerlo a Internet |

## Por qué encajan

- **Bindings:** el Worker recibe `env.DB`, `env.BUCKET`, `env.AI`, `env.COLA`… Sin credenciales en el código ni configuración de red. Ver [Bindings](https://developers.cloudflare.com/workers/runtime-apis/bindings/).
- **Misma red:** las peticiones entre piezas no salen a Internet y la salida de R2 no se cobra.
- **Una factura y una cuenta:** también para PlanetScale y, con Unified Billing, para modelos externos.
- **Un despliegue:** el `wrangler.jsonc` describe Worker y bindings; Wrangler crea los recursos que faltan en el primer despliegue.

## Combinaciones habituales

Ver la tabla «Cómo combinarlas» del [catálogo](../arquitecturas/README.md#cómo-combinarlas) y la [Reference Architecture: Fullstack applications](https://developers.cloudflare.com/reference-architecture/diagrams/serverless/fullstack-application/).

</details>
