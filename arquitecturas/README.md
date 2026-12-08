[Inicio](../README.md) › Arquitecturas

# Arquitecturas de referencia

> **En una frase:** Los 22 casos de uso más habituales sobre Cloudflare, en siete familias, cada uno con diagrama, funcionamiento, cómo escala, qué decidir, qué capa de seguridad le toca y su precio en tres escenarios.

```mermaid
flowchart TD
    P{"¿Qué vas a construir?"}
    P --> F1["Web y contenidos: 01, 08, 09, 10"]
    P --> F2["APIs y backend: 02, 06, 11, 12, 22"]
    P --> F3["SaaS: 13, 14, 15, 16"]
    P --> F4["Datos y almacenamiento: 05, 17, 18"]
    P --> F5["Tiempo real: 03"]
    P --> F6["IA: 04, 19, 20"]
    P --> F7["Seguridad y acceso: 07, 21"]
```

**Qué es y para qué sirve.** Los iconos son los de producto de la documentación oficial ([fichas de servicio](../guias/servicios.md)). Cada arquitectura es una receta completa con la misma plantilla: diagrama, cómo funciona paso a paso, cuándo usarla y cuándo no, cómo escala y sus límites, opciones (almacenamiento, base de datos, IA), la capa de application security y el precio en tres escenarios (MVP, crecimiento y escala) con desglose y supuestos. Si un término no te suena, está en [Conceptos](../CONCEPTOS.md).

**Lo esencial**

1. Busca tu caso en la tabla de abajo por familia.
2. Lee «Cuándo usarla y cuándo no» antes de decidir.
3. Cambia los supuestos de precio por tus números con [`herramientas/costes.py`](../herramientas/costes.py).
4. Combínalas: lo normal es una web (01 u 08) con una API (02) y alguna pieza más.

<details>
<summary><strong>Detalle</strong>: catálogo por familias, cómo se eligieron, cómo combinarlas y guías transversales</summary>

## Catálogo

Precio al mes con los supuestos de cada página, a precios de lista comprobados el 08-12-2026, sin impuestos ni créditos. «A medida» es Enterprise: no publicamos cifras que no son públicas.

### Web y contenidos

| # | Productos | Arquitectura | Piezas | MVP | Crecimiento | Escala |
| --- | --- | --- | --- | --- | --- | --- |
| 01 | <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/cache.svg" width="20" height="20" alt=""> | [Web estática](01-web-estatica-workers-assets/) | Workers, Static Assets | 0 $ | 0 $ | 20 $ |
| 08 | <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/d1.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/r2.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/images.svg" width="20" height="20" alt=""> | [Gestor de contenidos con EmDash](08-cms-emdash/) | Workers, D1, R2, Images | 5 $ | 33,50 $ | 353,45 $ |
| 09 | <img src="../img/iconos/naranja/automatic-platform-optimization.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/waf.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/access.svg" width="20" height="20" alt=""> | [WordPress con APO](09-wordpress-apo/) | APO, WAF, Bots, Access | 5 $ | 20 $ | 200 $ + a medida |
| 10 | <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/kv.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/d1.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/workflows.svg" width="20" height="20" alt=""> | [Tienda online headless](10-ecommerce-headless/) | Workers, KV, D1, Images, Workflows | 25,20 $ | 268,25 $ | 782,50 $ + a medida |

### APIs y backend

| # | Productos | Arquitectura | Piezas | MVP | Crecimiento | Escala |
| --- | --- | --- | --- | --- | --- | --- |
| 02 | <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/d1.svg" width="20" height="20" alt=""> | [API REST con D1](02-api-workers-d1/) | Workers, D1 | 5 $ | 28,65 $ | 347,65 $ |
| 06 | <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/waf.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/api-shield.svg" width="20" height="20" alt=""> | [API pública con API Shield](06-api-publica-api-shield/) | Workers, WAF, API Shield | 25 $ | 221,40 $ | 201,40 $ + a medida |
| 11 | <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/queues.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/d1.svg" width="20" height="20" alt=""> | [Webhooks y colas](11-webhooks-colas/) | Workers, Queues, D1 | 5,80 $ | 21,40 $ | 278,75 $ |
| 12 | <img src="../img/iconos/naranja/g-clock.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/workflows.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/queues.svg" width="20" height="20" alt=""> | [Tareas programadas y trabajos largos](12-cron-jobs-workflows/) | Cron Triggers, Workflows | 5 $ | 9,20 $ | 88,20 $ |
| 22 | <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/d1.svg" width="20" height="20" alt=""> | [Gateway de API con service bindings](22-gateway-api-service-bindings/) | Workers, service bindings (RPC), D1 | 5,10 $ | 25,65 $ | 317,65 $ |

### SaaS

| # | Productos | Arquitectura | Piezas | MVP | Crecimiento | Escala |
| --- | --- | --- | --- | --- | --- | --- |
| 13 | <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/d1.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/durable-objects.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/r2.svg" width="20" height="20" alt=""> | [SaaS multiinquilino](13-saas-multiinquilino/) | Workers, D1 por cliente, Durable Objects, R2 | 5,15 $ | 68,85 $ | 907,35 $ |
| 14 | <img src="../img/iconos/naranja/cloudflare-for-platforms.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/ssl.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> | [Dominios de cliente con Cloudflare for SaaS](14-cloudflare-for-saas/) | Custom hostnames, Workers | 20 $ | 110 $ | 2190 $ + a medida |
| 15 | <img src="../img/iconos/naranja/cloudflare-for-platforms.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> | [Plataforma programable con Workers for Platforms](15-workers-for-platforms/) | Workers for Platforms | 25 $ | 247,80 $ | 3587,80 $ |
| 16 | <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/d1.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/kv.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/r2.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/queues.svg" width="20" height="20" alt=""> | [Backend de app móvil](16-backend-app-movil/) | Workers, D1, KV, R2, Queues | 5,35 $ | 111,75 $ | 1626,25 $ + a medida |

### Datos y almacenamiento

| # | Productos | Arquitectura | Piezas | MVP | Crecimiento | Escala |
| --- | --- | --- | --- | --- | --- | --- |
| 05 | <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/r2.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/queues.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/d1.svg" width="20" height="20" alt=""> | [Subida de ficheros con R2 y Queues](05-subida-ficheros-r2-queues/) | Workers, R2, Queues, D1 | 6,35 $ | 34,85 $ | 348,35 $ |
| 17 | <img src="../img/iconos/naranja/r2.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/images.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/stream.svg" width="20" height="20" alt=""> | [Imágenes y vídeo](17-imagenes-video/) | R2, Images, Stream | 33,10 $ | 687,75 $ | 6929,25 $ |
| 18 | <img src="../img/iconos/naranja/pipelines.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/r2-data-catalog.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/r2-sql.svg" width="20" height="20" alt=""> | [Analítica de eventos y logs](18-analitica-logs/) | Pipelines, R2, R2 Data Catalog, R2 SQL | 5,03 $ | 43,08 $ | 518,73 $ |

### Tiempo real

| # | Productos | Arquitectura | Piezas | MVP | Crecimiento | Escala |
| --- | --- | --- | --- | --- | --- | --- |
| 03 | <img src="../img/iconos/naranja/durable-objects.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> | [Chat y colaboración en tiempo real](03-sala-tiempo-real-durable-objects/) | Durable Objects, WebSockets con hibernación | 5,15 $ | 27,85 $ | 783,25 $ |

### IA

| # | Productos | Arquitectura | Piezas | MVP | Crecimiento | Escala |
| --- | --- | --- | --- | --- | --- | --- |
| 19 | <img src="../img/iconos/naranja/ai-search.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/workers-ai.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/ai-gateway.svg" width="20" height="20" alt=""> | [Asistente sobre tus documentos con AI Search](19-rag-ai-search/) | AI Search, Workers AI | 14,75 $ | 225,50 $ | 2351,10 $ |
| 04 | <img src="../img/iconos/naranja/agents.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/durable-objects.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/workers-ai.svg" width="20" height="20" alt=""> | [Agente de IA con Agents SDK](04-agente-ia-agents-sdk/) | Agents SDK, Durable Objects, Workers AI | 26 $ | 222,65 $ | 2384,45 $ |
| 20 | <img src="../img/iconos/naranja/ai-gateway.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/workers-ai.svg" width="20" height="20" alt=""> | [Inferencia con Workers AI y AI Gateway](20-inferencia-ai-gateway/) | AI Gateway, Workers AI, modelos externos | 26,36 $ | 432,14 $ | 8563,90 $ |

### Seguridad y acceso

| # | Productos | Arquitectura | Piezas | MVP | Crecimiento | Escala |
| --- | --- | --- | --- | --- | --- | --- |
| 07 | <img src="../img/iconos/naranja/access.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/workers.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/d1.svg" width="20" height="20" alt=""> | [Panel interno detrás de Access](07-panel-interno-access/) | Workers, Access, D1 | 5 $ | 5 $ | 1056,40 $ |
| 21 | <img src="../img/iconos/naranja/ddos-protection.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/waf.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/bots.svg" width="20" height="20" alt=""> <img src="../img/iconos/naranja/api-shield.svg" width="20" height="20" alt=""> | [Application security completa](21-application-security-completa/) | DDoS, WAF, Bots, Turnstile, API Shield, Client-side security | 20 $ | 200 $ | a medida |

Las cifras de esta tabla salen de `python3 herramientas/costes.py --resumen`. Si cambias un supuesto, vuelve a generarlas.

## Cómo se eligieron los casos

1. **Decisión que ayudan a tomar:** qué piezas usar y cuánto cuesta para lo que una startup, un equipo de producto o un developer construye en su primer año.
2. **Criterio de entrada:** casos que aparecen en la [Reference Architecture](https://developers.cloudflare.com/reference-architecture/) oficial, en las guías de producto (EmDash, AI Search, Workers for Platforms) o en las preguntas habituales de la comunidad, y que se pueden montar con productos de autoservicio.
3. **Fuera:** redes corporativas (WAN, SASE para sedes) y correo, que no son de aplicación y tienen su propia referencia oficial; el acceso del equipo está en [07](07-panel-interno-access/) y en la [landing zone](../landing-zone/05-zero-trust.md).
4. **Precio:** tres escenarios con supuestos explícitos. Si un supuesto no se parece a tu caso, cámbialo: el precio de estas plataformas depende sobre todo de las peticiones, la CPU y los tokens.

## Cómo combinarlas

| Producto | Combinación habitual |
| --- | --- |
| Web de empresa con blog | 08 (o 01) + 21 |
| SaaS B2B | 01 + 13 + 14 + 11 + 07 + 21 |
| App móvil de consumo | 16 + 05 + 17 + 11 |
| Producto con IA | 13 + 19 + 04 + 20 |
| Marketplace | 10 + 17 + 13 + 21 |
| Plataforma para que otros construyan | 15 + 14 + 20 |

## Guías transversales

- [Cómo elegir almacenamiento y base de datos](../guias/elegir-almacenamiento-y-base-de-datos.md)
- [Cómo elegir modelos de IA](../guias/elegir-modelos-de-ia.md)
- [Cómo se complementan los productos](../guias/como-se-complementan.md)
- [Application security de punta a punta](../guias/application-security.md)
- [Casos de uso de la plataforma SaaS](../guias/plataforma-saas.md)
- [Qué aporta Cloudflare, por familia](../guias/propuesta-de-valor.md)
- [Fichas de servicio: qué es cada producto](../guias/servicios.md)
- [Frameworks en Workers](../guias/frameworks.md)
- [Guías de migración](../guias/migraciones/)

## Más arquitecturas

- [Reference Architecture oficial](https://developers.cloudflare.com/reference-architecture/) de Cloudflare.
- ¿Quieres añadir una? Usa la [plantilla](../plantillas/arquitectura.md) y lee [CONTRIBUTING.md](../CONTRIBUTING.md).

</details>
