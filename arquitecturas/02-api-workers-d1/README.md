[Inicio](../../README.md) › [Arquitecturas](../README.md) › [APIs y backend](../README.md#apis-y-backend) · [← 10](../10-ecommerce-headless/) · [06 →](../06-api-publica-api-shield/)

# 02. API con Workers y D1

<img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers"> <img src="../../img/iconos/naranja/d1.svg" width="24" height="24" alt="D1" title="D1">

> **En una frase:** Una API con base de datos SQL sin servidores que mantener: el Worker tiene la lógica y D1 guarda los datos.

![Diagrama de la arquitectura 02: API con Workers y D1. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Qué es y para qué sirve.** Un [Worker](../../CONCEPTOS.md#worker) recibe las peticiones HTTP y consulta [D1](../../CONCEPTOS.md#d1), una base de datos SQL gestionada, a través de un [binding](../../CONCEPTOS.md#binding). Sirve para la típica API de una app o un SaaS pequeño sin gestionar servidores ni bases de datos.

**Lo esencial**

1. Publica la API en un dominio tuyo, para que la protejan el WAF y el rate limiting.
2. Valida la entrada y usa siempre consultas preparadas.
3. Versiona el esquema con migraciones.
4. Una base de datos para staging y otra para producción.

**Familia:** APIs y backend  
**Nivel:** básico  
**Piezas:** Workers, D1  
**Framework recomendado:** [Hono](../../guias/frameworks.md#hono)  
**Precio orientativo:** de 5 $/mes (5 M de peticiones) a unos 350 $/mes (500 M)  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, cuándo usarla, coste, límites, seguridad y código</summary>

> Una API REST o JSON con base de datos SQL sin servidores que mantener: Workers para la lógica, D1 (SQLite gestionado) para los datos.


## Cómo funciona

1. El cliente llama a `api.example.com`, un Custom Domain de tu zona (así le llegan WAF y rate limiting).
2. El Worker valida la entrada, autentica y consulta D1 con consultas preparadas (`prepare().bind()`).
3. Las escrituras van a la base primaria; con la replicación de lectura activada y la Sessions API, las lecturas pueden servirse desde réplicas cercanas manteniendo la coherencia de la sesión.
4. Las migraciones de esquema se versionan con `wrangler d1 migrations`.

## Cuándo usarla y cuándo no

**Úsala si…**

- Backends de aplicaciones web y móviles con datos relacionales moderados.
- Un modelo de «una base de datos por cliente o tenant» (D1 permite muchas bases de datos baratas).
- MVP y productos que quieren cero operación de base de datos.

**No la uses si… (y qué usar)**

- Una sola base de datos de más de **10 GB** (límite de D1 que no se amplía): reparte por tenant o usa una base de datos externa con Hyperdrive.
- Mucha escritura concurrente sobre la misma base: D1 procesa las consultas de una en una por base de datos.
- Si ya tienes Postgres o MySQL y quieres mantenerlo: Worker + [Hyperdrive](https://developers.cloudflare.com/hyperdrive/).

## Cómo escala y sus límites

- El Worker escala solo; el límite es D1: una base procesa las consultas de una en una.
- Con lecturas pesadas, activa la replicación de lectura y la Sessions API; con escrituras pesadas o más de 10 GB, reparte en varias bases (por cliente o por dominio) o pasa a Postgres con Hyperdrive.

- 10 GB por base de datos, 30 s por consulta, 50 MB de resultado máximo por consulta.
- Rendimiento ≈ 1 / duración media de la consulta: indexa y mantén las consultas cortas.
- Time Travel de 30 días para restaurar (Workers Paid).

Ver [límites](../../buenas-practicas/limites.md#d1).

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | D1 para todo | KV para respuestas que se leen mucho y cambian poco; R2 para ficheros. |
| Base de datos | D1 | Hyperdrive con Postgres o PlanetScale si ya tienes la base, necesitas más de 10 GB en una sola base o mucha escritura concurrente. |
| IA y modelos | Ninguno | Workers AI para clasificar o resumir dentro de la API; AI Gateway si llamas a modelos externos ([20](../20-inferencia-ai-gateway/)). |

Guías: [almacenamiento y base de datos](../../guias/elegir-almacenamiento-y-base-de-datos.md) y [modelos de IA](../../guias/elegir-modelos-de-ia.md).

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| DDoS | Mitigación automática | Todos |
| WAF: reglas gestionadas | Inyecciones y ataques conocidos | Completas desde Pro |
| Rate limiting | Login y endpoints caros | Todos |
| API Shield | Inventario de endpoints y validación de esquema ([06](../06-api-publica-api-shield/)) | Endpoint Management en todos; JWT Validation · *Enterprise* |
| Bots | Exceptúa la API de Bot Fight Mode si la consumen apps o máquinas | Todos |

Más en [application security de punta a punta](../../guias/application-security.md).

## Precio: MVP, crecimiento y escala

<!-- costes:02 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Peticiones/mes | 5 M / 50 M / 500 M |
| CPU media | 5 / 10 / 10 ms |
| D1 | 20 filas leídas y 0,2 escritas por petición; 1 / 8 / 10 GB (escala: varias bases) |

| Escenario | Total al mes |
| --- | --- |
| MVP | **5,00 $** |
| Crecimiento | **28,65 $** |
| Escala | **347,65 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 5 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 5 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| D1: filas leídas | 100 M filas leídas | dentro de lo incluido (25 000 M filas leídas) | 0,00 $ |
| D1: filas escritas | 1 M filas escritas | dentro de lo incluido (50 M filas escritas) | 0,00 $ |
| D1: almacenamiento | 1 GB | dentro de lo incluido (5 GB-mes) | 0,00 $ |
| **Total** | | | **5,00 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 50 M peticiones | (50 − 10) × 0,30 $ / M peticiones | 12,00 $ |
| CPU de Workers | 10 ms de CPU por petición | (500 − 30) × 0,02 $ / M ms de CPU | 9,40 $ |
| D1: filas leídas | 1000 M filas leídas | dentro de lo incluido (25 000 M filas leídas) | 0,00 $ |
| D1: filas escritas | 10 M filas escritas | dentro de lo incluido (50 M filas escritas) | 0,00 $ |
| D1: almacenamiento | 8 GB | (8 − 5) × 0,75 $ / GB-mes | 2,25 $ |
| **Total** | | | **28,65 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 500 M peticiones | (500 − 10) × 0,30 $ / M peticiones | 147,00 $ |
| CPU de Workers | 10 ms de CPU por petición | (5 000 − 30) × 0,02 $ / M ms de CPU | 99,40 $ |
| D1: filas leídas | 10 000 M filas leídas | dentro de lo incluido (25 000 M filas leídas) | 0,00 $ |
| D1: filas escritas | 100 M filas escritas | (100 − 50) × 1,00 $ / M filas escritas | 50,00 $ |
| D1: almacenamiento | 40 GB repartidos en 5 bases | (40 − 5) × 0,75 $ / GB-mes | 26,25 $ |
| Plan Pro | Plan Pro en la zona | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **347,65 $** |

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:02 -->

## Seguridad

- Siempre `prepare(...).bind(...)`: nunca concatenes SQL.
- Valida la entrada con un esquema ([checklist, punto 9](../../buenas-practicas/worker-en-produccion.md#9-validación-de-entrada)).
- Rate limiting en login y endpoints caros.
- Bases de datos separadas para staging y producción.

## Código mínimo

```jsonc
// wrangler.jsonc
{
  "name": "mi-api",
  "main": "src/index.ts",
  "compatibility_date": "2026-12-07",
  "d1_databases": [{ "binding": "DB", "database_name": "mi-api-prod", "database_id": "<DATABASE_ID>" }],
  "routes": [{ "pattern": "api.example.com", "custom_domain": true }],
  "workers_dev": false,
  "observability": { "enabled": true }
}
```

```ts
export default {
  async fetch(request, env): Promise<Response> {
    const url = new URL(request.url);
    const m = url.pathname.match(/^\/productos\/(\d+)$/);
    if (request.method === "GET" && m) {
      const fila = await env.DB.prepare("SELECT id, nombre, precio FROM productos WHERE id = ?")
        .bind(Number(m[1]))
        .first();
      return fila ? Response.json(fila) : new Response("No encontrado", { status: 404 });
    }
    return new Response("No encontrado", { status: 404 });
  },
} satisfies ExportedHandler<Env>;
```

```bash
npx wrangler d1 migrations create mi-api-prod crear-productos
npx wrangler d1 migrations apply mi-api-prod --remote
```

</details>

## Enlaces oficiales

- [D1](https://developers.cloudflare.com/d1/)
- [D1: replicación de lectura](https://developers.cloudflare.com/d1/best-practices/read-replication/)
- [D1: migraciones](https://developers.cloudflare.com/d1/reference/migrations/)
- [D1: límites](https://developers.cloudflare.com/d1/platform/limits/)
- [Hyperdrive](https://developers.cloudflare.com/hyperdrive/) (si tu base de datos está fuera)
