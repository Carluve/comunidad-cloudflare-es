# Casos de uso de la plataforma SaaS

> **En una frase:** Las piezas para construir un SaaS sobre Cloudflare (aislamiento por cliente, dominios de cliente, código de cliente, IA por cliente y facturación por uso) y en qué orden se suman.

```mermaid
flowchart LR
    N1["1. Una app, muchos clientes"] --> N2["2. Datos aislados por cliente"]
    N2 --> N3["3. Dominio propio del cliente"]
    N3 --> N4["4. Código propio del cliente"]
    N4 --> N5["5. IA y uso medido por cliente"]
```

**Lo esencial**

1. Empieza con una app en Workers que resuelve el cliente en cada petición.
2. Aísla datos con una D1 (o un esquema) por cliente y un Durable Object por cliente para cuotas.
3. Da dominios propios con Cloudflare for SaaS cuando los clientes los pidan.
4. Deja que los clientes suban código con Workers for Platforms si tu producto es una plataforma.
5. Mide el uso (peticiones, IA, almacenamiento) por cliente para cobrarlo.

Comprobado en la documentación oficial el **08-12-2026**.

<details>
<summary><strong>Detalle</strong>: casos, piezas por caso, medir y cobrar por cliente</summary>

## Casos de uso

| Caso | Qué necesita | Arquitecturas |
| --- | --- | --- |
| SaaS B2B clásico (CRM, gestión, RR. HH.) | App, datos por cliente, panel interno | [13](../arquitecturas/13-saas-multiinquilino/), [07](../arquitecturas/07-panel-interno-access/) |
| Constructor de webs, tiendas o portales | Dominios de cliente, caché, imágenes | [14](../arquitecturas/14-cloudflare-for-saas/), [17](../arquitecturas/17-imagenes-video/), [08](../arquitecturas/08-cms-emdash/) |
| Plataforma con extensiones o *low code* | Código de cliente aislado | [15](../arquitecturas/15-workers-for-platforms/) |
| Plataforma de *vibe coding* o agentes para clientes | Código generado al vuelo, sandboxes, modelos | [15](../arquitecturas/15-workers-for-platforms/), [20](../arquitecturas/20-inferencia-ai-gateway/), [04](../arquitecturas/04-agente-ia-agents-sdk/) |
| SaaS con IA (copiloto, búsqueda) | Conocimiento por cliente, gasto de IA por cliente | [19](../arquitecturas/19-rag-ai-search/), [20](../arquitecturas/20-inferencia-ai-gateway/) |
| API como producto | Claves, límites por plan, esquema | [06](../arquitecturas/06-api-publica-api-shield/) |
| Integraciones con terceros | Webhooks entrantes y salientes | [11](../arquitecturas/11-webhooks-colas/) |
| Tareas por cliente (informes, facturas) | Trabajos programados por cliente | [12](../arquitecturas/12-cron-jobs-workflows/) |

## Medir y cobrar por cliente

| Qué medir | Dónde | Cómo |
| --- | --- | --- |
| Peticiones y CPU | Workers Analytics Engine | Un punto por petición con el ID de cliente como índice |
| Uso de IA | AI Gateway | Metadatos por cliente; límites de gasto por metadato |
| Almacenamiento | D1 por cliente, prefijos en R2 | Tamaño de la base o suma por prefijo |
| Cuotas en tiempo real | Durable Object por cliente | Contador exacto; corta al llegar al límite del plan |

## Decisiones que conviene tomar pronto

1. **Cómo se identifica el cliente** (subdominio, dominio propio, token): cambia luego es caro.
2. **Base por cliente o compartida**: ver [cómo elegir base de datos](elegir-almacenamiento-y-base-de-datos.md).
3. **Jurisdicción de los datos** si vendes a sector público o a clientes que la exigen.
4. **Cuándo pasar a Enterprise**: más de 50 000 dominios de cliente, certificados propios del cliente o reglas WAF por cliente son · *Enterprise*.

Referencias oficiales: [Leveraging Cloudflare for your SaaS applications](https://developers.cloudflare.com/reference-architecture/design-guides/leveraging-cloudflare-for-your-saas-applications/), [Extend Cloudflare's benefits to SaaS providers' end-customers](https://developers.cloudflare.com/reference-architecture/design-guides/extending-cloudflares-benefits-to-saas-providers-end-customers/), [Programmable Platforms](https://developers.cloudflare.com/reference-architecture/diagrams/serverless/programmable-platforms/) y [Enterprise AI Vibe Coding Platform](https://developers.cloudflare.com/reference-architecture/diagrams/ai/enterprise-ai-vibe-coding-platform/).

</details>
