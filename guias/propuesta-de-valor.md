[Inicio](../README.md) › [Guías](README.md) › Qué aporta Cloudflare

# Qué aporta Cloudflare a cada tipo de aplicación

> **En una frase:** Para cada familia del catálogo, qué cambia al construir sobre Cloudflare, con el enlace o la prueba para comprobarlo, y en qué casos conviene otra cosa.

```mermaid
flowchart LR
    Z["Zona: WAF, DDoS, TLS"] --> W["Worker"]
    W --> D["D1, KV, R2, Durable Objects"]
    W --> I["Workers AI, AI Gateway"]
    W --> Q["Queues, Workflows"]
```

**Lo esencial**

1. La protección de la zona (WAF, DDoS, TLS) y el código se configuran en la misma cuenta.
2. Workers cobra peticiones y tiempo de CPU, no el tiempo esperando; las peticiones a Static Assets y la salida de datos de R2 no se cobran.
3. Con nuestros supuestos, el MVP cuesta 6,35 $/mes o menos en 13 de los 22 casos del catálogo.
4. Cada afirmación de esta página lleva un enlace o una prueba para comprobarla.

Datos comprobados el **08-12-2026** (los de la red, el 06-12-2026).

<details>
<summary><strong>Detalle</strong>: qué aporta en cada familia, cómo comprobarlo y cuándo conviene otra cosa</summary>

## La plataforma en cifras

| Dato | Valor | Fuente |
| --- | --- | --- |
| Ciudades con presencia de la red | 340, en más de 130 países | [cloudflare.com/about-overview](https://www.cloudflare.com/about-overview/) (06-12-2026) |
| Capacidad de la red | 500 Tbps | [cloudflare.com/ddos](https://www.cloudflare.com/ddos/) (06-12-2026) |
| Peticiones HTTP | 115 millones por segundo de media | [cloudflare.com/about-overview](https://www.cloudflare.com/about-overview/) (06-12-2026) |

## Qué aporta en cada familia

| Familia | Qué aporta | Cómo comprobarlo |
| --- | --- | --- |
| **Web y contenidos** | Las peticiones que sirven un fichero de Static Assets no se cobran: una web estática no tiene coste de cómputo. | [Precios de Workers](https://developers.cloudflare.com/workers/platform/pricing/), nota sobre Static Assets. |
| | EmDash es un CMS que corre en Workers con D1 y R2: no hay servidor ni PHP que mantener. | [Guía de EmDash](https://developers.cloudflare.com/workers/framework-guides/web-apps/emdash/): despliega la plantilla. |
| | Con APO, WordPress sirve el HTML desde la caché sin cambiar de hosting: 5 $/mes sobre Free o incluido en Pro. | [APO](https://developers.cloudflare.com/automatic-platform-optimization/): mide el tiempo hasta el primer byte antes y después. |
| **APIs y backend** | Se cobra el tiempo de CPU, no la duración: el tiempo esperando a una base de datos o a otra API no se factura. | [Precios de Workers](https://developers.cloudflare.com/workers/platform/pricing/): «no charge or limit for duration». |
| | Colas (Queues), trabajos de varios pasos (Workflows) y Cron Triggers están en la misma cuenta, sin servidores que gestionar. | [Queues](https://developers.cloudflare.com/queues/) y [Workflows](https://developers.cloudflare.com/workflows/). |
| | Hyperdrive conecta un Postgres o MySQL existente y no tiene coste adicional en Workers Paid. | [Precios de Hyperdrive](https://developers.cloudflare.com/hyperdrive/platform/pricing/). |
| **SaaS** | Dominios de cliente con certificado automático: 100 incluidos y 0,10 $ por dominio a partir de ahí. | [Cloudflare for SaaS: planes](https://developers.cloudflare.com/cloudflare-for-platforms/cloudflare-for-saas/plans/). |
| | Workers for Platforms ejecuta código de cada cliente aislado y con límites por cliente, desde 25 $/mes. | [Workers for Platforms: precios](https://developers.cloudflare.com/cloudflare-for-platforms/workers-for-platforms/reference/pricing/). |
| | Se puede crear una base D1 por cliente para aislar sus datos, sin un servidor por base. | [D1: límites](https://developers.cloudflare.com/d1/platform/limits/). |
| **Datos y almacenamiento** | R2 no cobra la salida de datos; se pagan almacenamiento y operaciones. | [Precios de R2](https://developers.cloudflare.com/r2/pricing/). |
| | R2 Data Catalog guarda tablas en formato Apache Iceberg, que leen otros motores de consulta. | [R2 Data Catalog](https://developers.cloudflare.com/changelog/post/2026-08-03-r2-data-catalog-billing-enabled/). |
| **Tiempo real** | Cada sala o documento puede ser un Durable Object; con la API de hibernación, las conexiones WebSocket inactivas no cobran duración. | [WebSockets en Durable Objects](https://developers.cloudflare.com/durable-objects/best-practices/websockets/). |
| **IA** | Modelos (Workers AI), búsqueda (AI Search), agentes (Agents SDK) y AI Gateway se usan desde un Worker con bindings y se facturan en la misma cuenta. | [Workers AI](https://developers.cloudflare.com/workers-ai/), [AI Search](https://developers.cloudflare.com/ai-search/), [Agents](https://developers.cloudflare.com/agents/), [AI Gateway](https://developers.cloudflare.com/ai-gateway/). |
| | Las funciones básicas de AI Gateway no tienen coste: registros, caché, límites y modelo de respaldo, también para proveedores externos. | [Precios de AI Gateway](https://developers.cloudflare.com/ai-gateway/reference/pricing/). |
| **Seguridad y acceso** | La protección DDoS está en todos los planes; Turnstile tiene un plan sin coste. | [DDoS Protection](https://developers.cloudflare.com/ddos-protection/), [Turnstile: planes](https://developers.cloudflare.com/turnstile/plans/). |
| | Zero Trust (Access incluido) no tiene coste hasta 50 usuarios. | [Planes de Zero Trust](https://www.cloudflare.com/plans/zero-trust-services/). |

## Cuándo conviene otra cosa

- **Cargas que necesitan GPU propias o entrenamiento de modelos:** Workers AI es inferencia sobre un catálogo; para entrenar necesitas otra infraestructura.
- **Una base de datos relacional muy grande y central con escritura intensa:** D1 no es para eso; usa Postgres con Hyperdrive (y la base vive fuera de Workers).
- **Software que exige un sistema operativo completo y procesos de larga duración:** Containers y Sandbox cubren parte, pero revisa sus límites y su precio por recursos aprovisionados.
- **Funciones Enterprise** (Bot Management, Advanced Rate Limiting, API Shield completo): tienen precio a medida y no se pueden estimar aquí.

## Cómo comprobarlo con tus números

1. Elige la arquitectura más parecida en el [catálogo](../arquitecturas/README.md).
2. Cambia los supuestos en [`herramientas/costes.py`](../herramientas/costes.py) y ejecútalo.
3. Despliega la arquitectura en una cuenta de pruebas y mira el uso real en el panel durante una semana.

</details>
