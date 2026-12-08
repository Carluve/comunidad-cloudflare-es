[Inicio](../../README.md) › [Arquitecturas](../README.md) › [SaaS](../README.md#saas) · [← 22](../22-gateway-api-service-bindings/) · [14 →](../14-cloudflare-for-saas/)

# 13. SaaS multiinquilino

<img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers"> <img src="../../img/iconos/naranja/d1.svg" width="24" height="24" alt="D1" title="D1"> <img src="../../img/iconos/naranja/durable-objects.svg" width="24" height="24" alt="Durable Objects" title="Durable Objects"> <img src="../../img/iconos/naranja/r2.svg" width="24" height="24" alt="R2" title="R2">

> **En una frase:** Un producto SaaS con muchos clientes, cada uno con sus datos aislados, sobre una sola aplicación en Workers: una base D1 por cliente, un Durable Object por cliente para cuotas y tiempo real, y R2 para ficheros.

![Diagrama de la arquitectura 13: SaaS multiinquilino. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. Identifica al cliente en cada petición (subdominio, dominio propio o token) antes de tocar datos.
2. Una base D1 por cliente aísla los datos y reparte la carga.
3. Un Durable Object por cliente lleva cuotas, límites de plan y tiempo real.
4. Una base de control guarda qué base corresponde a cada cliente.

**Familia:** SaaS  
**Nivel:** avanzado  
**Piezas:** Workers, D1, Durable Objects, R2, KV, Queues, Access (panel interno)  
**Framework recomendado:** [React Router](../../guias/frameworks.md#react-router) para la app y [Hono](../../guias/frameworks.md#hono) para la API  
**Precio orientativo:** de unos 5 $/mes (50 clientes) a unos 900 $/mes (10 000 clientes y 500 M de peticiones)  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>


## Cómo funciona

1. El Worker resuelve el cliente desde el hostname o el token y lo busca en KV (copia de la base de control).
2. Pide al Durable Object del cliente que compruebe cuota y plan (contadores exactos, sin carreras entre peticiones).
3. Consulta la base D1 del cliente. Las bases se crean por API al dar de alta al cliente y se vinculan al Worker de forma dinámica o por un Worker por grupo de clientes.
4. Los ficheros van a R2 con el prefijo del cliente; las descargas, con URLs firmadas de corta duración.
5. Los trabajos pesados (exportaciones, importaciones) van por cola o Workflow ([11](../11-webhooks-colas/), [12](../12-cron-jobs-workflows/)).
6. El panel interno de soporte queda detrás de Access ([07](../07-panel-interno-access/)).

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| B2B con datos de cada cliente separados y consultas sobre todo dentro de un cliente. | Necesitas consultas que cruzan todos los clientes en tiempo real: una base central en Postgres con Hyperdrive, y analítica aparte ([18](../18-analitica-logs/)). |
| Quieres poder borrar o exportar un cliente entero de un golpe. | Ya tienes el producto en Postgres o MySQL: mantenlo con Hyperdrive y usa esta arquitectura solo para la capa de Workers. |
| Clientes que piden sus datos en una jurisdicción concreta. | Tienes pocos clientes muy grandes con más de 10 GB cada uno: base por cliente en PlanetScale o Postgres. |

## Cómo escala y sus límites

- **Por cliente:** cada D1 admite hasta **10 GB** y procesa las consultas de una en una; al repartir por cliente, la carga de uno no frena a otro.
- **Por cuenta:** el número de bases D1 por cuenta tiene un límite por defecto que se puede ampliar; compruébalo en [límites de D1](https://developers.cloudflare.com/d1/platform/limits/) antes de pasar de miles de clientes.
- **Durable Objects:** un objeto por cliente es un único punto de coordinación; si un cliente tiene muchísimo tráfico, reparte (un objeto por cliente y recurso).
- **R2:** hasta 100 000 buckets incluidos; usar prefijos dentro de un bucket es lo más sencillo.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | KV para el mapa cliente → base; R2 para ficheros | Durable Object si el mapa cambia a menudo y lo necesitas al día al instante. |
| Base de datos | D1 por cliente | Una sola base Postgres con `tenant_id` y Hyperdrive si los clientes son muchos y pequeños y cruzas datos; PlanetScale si quieres Postgres gestionado facturado por Cloudflare. |
| IA y modelos | Workers AI por cliente | AI Gateway con un gateway o metadatos por cliente para repartir el coste de los modelos y ponerle límite. |
| Aislamiento de código | Un Worker para todos | [Workers for Platforms](../15-workers-for-platforms/) si cada cliente sube su propio código. |

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| Aislamiento por cliente en el código | Ninguna consulta sin el cliente resuelto; nunca un ID de base que venga del usuario | Código propio |
| WAF: reglas gestionadas | Ataques comunes contra la app | Conjunto completo desde Pro |
| Rate limiting | Por cliente y por usuario: login, API, exportaciones | Todos; por cabecera o clave de API con Advanced Rate Limiting · *Enterprise* |
| Bots y Turnstile | Registro y login | Turnstile en todos; Bot Management · *Enterprise* |
| API Shield | Si das API a tus clientes ([06](../06-api-publica-api-shield/)) | Según plan |
| Access | Panel interno y herramientas de soporte | Free hasta 50 usuarios |

## Precio: MVP, crecimiento y escala

<!-- costes:13 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Clientes (tenants) | 50 / 1000 / 10 000 |
| Peticiones/mes | 5 M / 50 M / 500 M |
| Datos | Una base D1 por cliente; ficheros en R2 |
| Coordinación | Un Durable Object por cliente para cuotas y tiempo real |

| Escenario | Total al mes |
| --- | --- |
| MVP | **5,15 $** |
| Crecimiento | **68,85 $** |
| Escala | **907,35 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 5 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 5 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| D1: filas leídas | 200 M filas | dentro de lo incluido (25 000 M filas leídas) | 0,00 $ |
| D1: almacenamiento | 1 GB en total | dentro de lo incluido (5 GB-mes) | 0,00 $ |
| Durable Objects: peticiones | 1 M | dentro de lo incluido (1 M peticiones) | 0,00 $ |
| R2: almacenamiento | 20 GB | (20 − 10) × 0,015 $ / GB-mes | 0,15 $ |
| **Total** | | | **5,15 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 50 M peticiones | (50 − 10) × 0,30 $ / M peticiones | 12,00 $ |
| CPU de Workers | 5 ms de CPU por petición | (250 − 30) × 0,02 $ / M ms de CPU | 4,40 $ |
| D1: filas leídas | 2000 M filas | dentro de lo incluido (25 000 M filas leídas) | 0,00 $ |
| D1: filas escritas | 20 M filas | dentro de lo incluido (50 M filas escritas) | 0,00 $ |
| D1: almacenamiento | 20 GB en total | (20 − 5) × 0,75 $ / GB-mes | 11,25 $ |
| Durable Objects: peticiones | 10 M | (10 − 1) × 0,15 $ / M peticiones | 1,35 $ |
| Durable Objects: duración | 1 M GB-s | (1 − 0,4) × 12,50 $ / M GB-s | 7,50 $ |
| R2: almacenamiento | 500 GB | (500 − 10) × 0,015 $ / GB-mes | 7,35 $ |
| Plan Pro | Plan Pro | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **68,85 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 500 M peticiones | (500 − 10) × 0,30 $ / M peticiones | 147,00 $ |
| CPU de Workers | 5 ms de CPU por petición | (2 500 − 30) × 0,02 $ / M ms de CPU | 49,40 $ |
| D1: filas leídas | 20 000 M filas | dentro de lo incluido (25 000 M filas leídas) | 0,00 $ |
| D1: filas escritas | 200 M filas | (200 − 50) × 1,00 $ / M filas escritas | 150,00 $ |
| D1: almacenamiento | 200 GB en total | (200 − 5) × 0,75 $ / GB-mes | 146,25 $ |
| Durable Objects: peticiones | 100 M | (100 − 1) × 0,15 $ / M peticiones | 14,85 $ |
| Durable Objects: duración | 10 M GB-s | (10 − 0,4) × 12,50 $ / M GB-s | 120,00 $ |
| R2: almacenamiento | 5 TB | (5 000 − 10) × 0,015 $ / GB-mes | 74,85 $ |
| Plan Business | Plan Business | 200,00 $ / zona/mes (anual) | 200,00 $ |
| **Total** | | | **907,35 $** |

Variante con Postgres en PlanetScale vía Hyperdrive: sumar 5 $ (PS-5) en MVP y 15 $ (PS-5 con alta disponibilidad) o más en crecimiento; Hyperdrive no cobra.

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:13 -->

## Código mínimo

```ts
// Resolver el cliente y su cuota antes de tocar datos
export default {
  async fetch(req, env): Promise<Response> {
    const host = new URL(req.url).hostname;
    const cliente = await env.CLIENTES.get(host, { type: "json", cacheTtl: 300 }) as { id: string; plan: string } | null;
    if (!cliente) return new Response("Cliente desconocido", { status: 404 });
    const cuota = env.CUOTA.get(env.CUOTA.idFromName(cliente.id));
    if (!(await cuota.consumir(1))) return new Response("Cuota agotada", { status: 429 }); // RPC al Durable Object
    const db = baseDe(env, cliente.id); // tu función: binding o sesión de la base del cliente
    const { results } = await db.prepare("SELECT id, titulo FROM proyectos LIMIT 50").all();
    return Response.json(results);
  },
} satisfies ExportedHandler<Env>;
```

</details>

## Enlaces oficiales

- [D1: límites](https://developers.cloudflare.com/d1/platform/limits/)
- [Durable Objects](https://developers.cloudflare.com/durable-objects/)
- [Hyperdrive y PlanetScale](https://developers.cloudflare.com/hyperdrive/planetscale/)
- [Reference Architecture: Control and data plane pattern for Durable Objects](https://developers.cloudflare.com/reference-architecture/diagrams/storage/durable-object-control-data-plane-pattern/)
- [Design guide: Leveraging Cloudflare for your SaaS applications](https://developers.cloudflare.com/reference-architecture/design-guides/leveraging-cloudflare-for-your-saas-applications/)
