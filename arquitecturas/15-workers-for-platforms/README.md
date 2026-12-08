[Inicio](../../README.md) › [Arquitecturas](../README.md) › [SaaS](../README.md#saas) · [← 14](../14-cloudflare-for-saas/) · [16 →](../16-backend-app-movil/)

# 15. Plataforma programable con Workers for Platforms

<img src="../../img/iconos/naranja/cloudflare-for-platforms.svg" width="24" height="24" alt="Cloudflare for Platforms" title="Cloudflare for Platforms"> <img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers">

> **En una frase:** Dejar que tus clientes (o sus agentes de IA) suban su propio código y lo ejecuten en tu plataforma, aislado, con límites por cliente y sin que tengas que gestionar servidores.

![Diagrama de la arquitectura 15: Plataforma programable con Workers for Platforms. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. Los scripts de los clientes viven en un espacio de despacho (*dispatch namespace*).
2. Tu Worker de despacho decide qué script atiende cada petición.
3. Cada script corre aislado y con los límites de CPU y subpeticiones que le pongas.
4. Un Worker de salida opcional controla a qué puede llamar el código del cliente.

**Familia:** SaaS  
**Nivel:** avanzado  
**Piezas:** Workers for Platforms, Workers, Cloudflare for SaaS (dominios de cliente), D1/KV/R2 por cliente  
**Framework recomendado:** [Hono](../../guias/frameworks.md#hono) en el Worker de despacho, con [RPC](../../guias/frameworks.md#rpc-entre-workers)  
**Precio orientativo:** de 25 $/mes (MVP) a unos 3600 $/mes (1000 M de peticiones y 50 000 scripts)  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>

## Cómo funciona

1. Tu plataforma sube el código de cada cliente al espacio de despacho por API, con sus bindings (su D1, su KV, su R2).
2. Las peticiones llegan a tu Worker de despacho (con dominios de cliente si usas [14](../14-cloudflare-for-saas/)).
3. El Worker de despacho autentica, resuelve el cliente y llama a `env.DESPACHO.get(nombre, {}, { limits })` con límites de CPU y subpeticiones.
4. El script del cliente se ejecuta aislado. Si llama a Internet, pasa por el Worker de salida, que puede bloquear, registrar o añadir credenciales.
5. Para código efímero o generado por IA que no necesita guardarse, valora Dynamic Workers (cargar código al vuelo desde otro Worker).

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| Plataformas de ecommerce o CMS con extensiones, *low code*, funciones de usuario, plataformas de *vibe coding*. | Solo configuras comportamiento con datos (reglas, plantillas): guárdalo en D1 y usa [13](../13-saas-multiinquilino/). |
| Necesitas aislar el código de cada cliente y cobrarle por uso. | El código lo escribe tu equipo: un Worker normal con servicios por cliente. |

## Cómo escala y sus límites

- **Incluido:** 20 M de peticiones, 60 M ms de CPU y **1000 scripts** al mes; luego 0,02 $ por script.
- **Límites por cliente:** tú fijas CPU y subpeticiones por invocación en el despacho; un cliente abusivo no tumba a los demás.
- **CPU por invocación:** hasta 5 minutos (30 s por defecto), igual que Workers.
- Cada script de cliente puede tener sus propios recursos (una D1 por cliente, como en [13](../13-saas-multiinquilino/)).

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | KV o R2 por cliente, vinculados a su script | Un bucket compartido con prefijos si el cliente no accede directamente. |
| Base de datos | D1 por cliente | Hyperdrive a tu Postgres si los scripts consultan datos comunes. |
| IA y modelos | Workers AI con AI Gateway | Un gateway por cliente o metadatos por cliente para medir y limitar su gasto en modelos. |
| Código efímero | Workers for Platforms | Dynamic Workers para código generado al vuelo que no hace falta guardar. |

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| Aislamiento de scripts | Cada cliente en su propio aislamiento | Incluido |
| Worker de salida | Lista de destinos permitidos, registro y credenciales | Incluido |
| Límites personalizados | CPU y subpeticiones por cliente | Incluido |
| WAF, DDoS y bots | En la zona por la que entra el tráfico | Según el plan de la zona |
| Tokens de API con permisos mínimos | Solo tu backend sube scripts | Todos |

## Precio: MVP, crecimiento y escala

<!-- costes:15 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Scripts de clientes | 200 / 5000 / 50 000 |
| Peticiones/mes | 5 M / 100 M / 1000 M |
| CPU media | 5 ms |

| Escenario | Total al mes |
| --- | --- |
| MVP | **25,00 $** |
| Crecimiento | **247,80 $** |
| Escala | **3 587,80 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers for Platforms | Workers for Platforms | 25,00 $ / mes | 25,00 $ |
| Peticiones (Workers for Platforms) | 5 M | dentro de lo incluido (20 M peticiones) | 0,00 $ |
| CPU (Workers for Platforms) | 25 M ms | dentro de lo incluido (60 M ms de CPU) | 0,00 $ |
| Scripts de clientes | 200 scripts | dentro de lo incluido (1 000 script) | 0,00 $ |
| **Total** | | | **25,00 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers for Platforms | Workers for Platforms | 25,00 $ / mes | 25,00 $ |
| Peticiones (Workers for Platforms) | 100 M | (100 − 20) × 0,30 $ / M peticiones | 24,00 $ |
| CPU (Workers for Platforms) | 500 M ms | (500 − 60) × 0,02 $ / M ms de CPU | 8,80 $ |
| Scripts de clientes | 5000 scripts | (5 000 − 1 000) × 0,02 $ / script | 80,00 $ |
| Cloudflare for SaaS: hostnames de cliente | 1000 dominios de cliente | (1 000 − 100) × 0,10 $ / nombre de host | 90,00 $ |
| Plan Pro | Plan Pro | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **247,80 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers for Platforms | Workers for Platforms | 25,00 $ / mes | 25,00 $ |
| Peticiones (Workers for Platforms) | 1000 M | (1 000 − 20) × 0,30 $ / M peticiones | 294,00 $ |
| CPU (Workers for Platforms) | 5000 M ms | (5 000 − 60) × 0,02 $ / M ms de CPU | 98,80 $ |
| Scripts de clientes | 50 000 scripts | (50 000 − 1 000) × 0,02 $ / script | 980,00 $ |
| Cloudflare for SaaS: hostnames de cliente | 20 000 dominios | (20 000 − 100) × 0,10 $ / nombre de host | 1 990,00 $ |
| Plan Business | Plan Business | 200,00 $ / zona/mes (anual) | 200,00 $ |
| **Total** | | | **3 587,80 $** |

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:15 -->

## Código mínimo

```ts
// Worker de despacho
export default {
  async fetch(req, env): Promise<Response> {
    const cliente = req.headers.get("x-cliente"); // en producción: desde el hostname o un token verificado
    if (!cliente) return new Response("Falta el cliente", { status: 400 });
    try {
      const script = env.DESPACHO.get(cliente, {}, { limits: { cpuMs: 50, subRequests: 20 } });
      return await script.fetch(req);
    } catch {
      return new Response("Script no encontrado", { status: 404 });
    }
  },
} satisfies ExportedHandler<Env>;
```

</details>

## Enlaces oficiales

- [Workers for Platforms](https://developers.cloudflare.com/cloudflare-for-platforms/workers-for-platforms/)
- [Workers for Platforms: precios](https://developers.cloudflare.com/cloudflare-for-platforms/workers-for-platforms/reference/pricing/)
- [Dynamic Workers](https://developers.cloudflare.com/dynamic-workers/)
- [Reference Architecture: Programmable Platforms](https://developers.cloudflare.com/reference-architecture/diagrams/serverless/programmable-platforms/)
- [Reference Architecture: AI Vibe Coding Platform](https://developers.cloudflare.com/reference-architecture/diagrams/ai/ai-vibe-coding-platform/)
