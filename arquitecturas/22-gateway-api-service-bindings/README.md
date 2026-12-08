[Inicio](../../README.md) › [Arquitecturas](../README.md) › [APIs y backend](../README.md#apis-y-backend) · [← 12](../12-cron-jobs-workflows/) · [13 →](../13-saas-multiinquilino/)

# 22. Gateway de API con service bindings

<img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers"> <img src="../../img/iconos/naranja/d1.svg" width="24" height="24" alt="D1" title="D1">

> **En una frase:** Un único Worker público hace de puerta de entrada de la API y llama a los demás Workers por service binding (RPC); los Workers internos no tienen ruta ni `workers.dev`, así que desde Internet no se puede llegar a ellos.

![Diagrama de la arquitectura 22: gateway de API con service bindings. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. Solo el gateway tiene dominio propio, y por tanto WAF, bots, TLS y rate limiting de la zona.
2. Los servicios internos llevan `workers_dev: false` y `preview_urls: false`, y no tienen `routes`.
3. El gateway autentica una vez y pasa la identidad como argumento en la llamada RPC.
4. Las llamadas por service binding no salen a Internet ni cobran una petición extra.

**Familia:** APIs y backend  
**Nivel:** intermedio  
**Piezas:** Workers, service bindings (RPC con `WorkerEntrypoint`), D1, binding de Rate Limiting  
**Framework recomendado:** [Hono](../../guias/frameworks.md#hono) en el gateway y [RPC](../../guias/frameworks.md#rpc-entre-workers) en los servicios  
**Precio orientativo:** de unos 5 $/mes (5 M de peticiones) a unos 320 $/mes (500 M)  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, configuración, escala, decisiones, seguridad y precio</summary>

## Cómo funciona

1. El cliente llama a `api.example.com`, un Custom Domain del gateway. La zona aplica WAF, rate limiting y bots antes de ejecutar nada.
2. El gateway valida el token, aplica la cuota por cliente con el binding de Rate Limiting y decide qué servicio atiende la ruta.
3. Llama al servicio por su service binding: `await env.PEDIDOS.crear(usuario, datos)`. La llamada no pasa por Internet.
4. El servicio interno hace su trabajo con sus propios bindings (D1, KV, colas) y devuelve el resultado.
5. Nadie puede llamar al servicio interno desde fuera: no tiene ruta, ni Custom Domain, ni `workers.dev`, ni URLs de versión.

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| Varios equipos o dominios de negocio (pedidos, usuarios, pagos) con despliegues independientes. | La API es pequeña y la mantiene una persona: un solo Worker ([02](../02-api-workers-d1/)). |
| Quieres un único punto con autenticación, límites y registros. | Necesitas un portal de API con claves y esquema para terceros: añade [06](../06-api-publica-api-shield/) delante del gateway. |
| Quieres que lo sensible no tenga URL pública. | |

## Configuración

Gateway (`wrangler.jsonc`), el único Worker con dominio:

```jsonc
{
  "name": "api-gateway",
  "main": "src/index.ts",
  "compatibility_date": "2026-12-01",
  "routes": [{ "pattern": "api.example.com", "custom_domain": true }],
  "workers_dev": false,
  "preview_urls": false,
  "services": [
    { "binding": "PEDIDOS", "service": "svc-pedidos" },
    { "binding": "USUARIOS", "service": "svc-usuarios" }
  ],
  "ratelimits": [
    { "name": "LIMITE", "namespace_id": "1001", "simple": { "limit": 100, "period": 60 } }
  ]
}
```

Servicio interno (`wrangler.jsonc`), sin ninguna forma de entrar desde fuera:

```jsonc
{
  "name": "svc-pedidos",
  "main": "src/index.ts",
  "compatibility_date": "2026-12-01",
  "workers_dev": false,
  "preview_urls": false,
  "d1_databases": [{ "binding": "DB", "database_name": "pedidos", "database_id": "<ID>" }]
}
```

```ts
// svc-pedidos/src/index.ts
import { WorkerEntrypoint } from "cloudflare:workers";

export default class Pedidos extends WorkerEntrypoint<Env> {
  async crear(usuario: { id: string }, datos: { producto: string }) {
    await this.env.DB.prepare("INSERT INTO pedidos (usuario, producto) VALUES (?, ?)")
      .bind(usuario.id, datos.producto).run();
    return { ok: true };
  }
}
```

```ts
// api-gateway/src/index.ts (con Hono)
import { Hono } from "hono";
const app = new Hono<{ Bindings: Env }>();

app.post("/pedidos", async (c) => {
  const usuario = await autenticar(c.req.raw);            // tu validación de token
  if (!usuario) return c.text("No autorizado", 401);
  const { success } = await c.env.LIMITE.limit({ key: usuario.id });
  if (!success) return c.text("Demasiadas peticiones", 429);
  return c.json(await c.env.PEDIDOS.crear(usuario, await c.req.json()));
});

export default app;
```

Despliega primero los servicios internos y luego el gateway: el service binding apunta a un Worker que debe existir. En local, `wrangler dev -c gateway/wrangler.jsonc -c svc-pedidos/wrangler.jsonc` levanta los dos.

## Cómo escala y sus límites

- Cada Worker escala solo. Separar en servicios no añade latencia de red: la llamada suele ejecutarse en el mismo servidor.
- Una petición puede encadenar como máximo 32 invocaciones de Workers; un bucle se corta con el error 1019.
- Cada servicio tiene sus propios límites de CPU y memoria, y sus versiones se despliegan por separado.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | Cada servicio con su D1 | KV para lecturas masivas; R2 para ficheros. |
| Base de datos | D1 por servicio | Hyperdrive si los servicios comparten tu Postgres. |
| IA y modelos | Ninguno | Un servicio de IA interno que pase por AI Gateway ([20](../20-inferencia-ai-gateway/)). |

Guías: [almacenamiento y base de datos](../../guias/elegir-almacenamiento-y-base-de-datos.md) y [modelos de IA](../../guias/elegir-modelos-de-ia.md).

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| Custom Domain en el gateway | Hace que se apliquen WAF, bots, TLS y rate limiting de la zona; en `workers.dev` no se aplican tus reglas de zona | Todos |
| `workers_dev: false` y `preview_urls: false` en todo | Cierra las URLs alternativas; si las necesitas, protégelas con Access | Todos |
| Autorización en el servicio | El WAF no evalúa las llamadas entre tus Workers: valida los permisos en el código | Código propio |
| Rate limiting por cliente | Binding de Rate Limiting en el gateway | Todos |

Más en [application security de punta a punta](../../guias/application-security.md) y en [Workers que se llaman](../../buenas-practicas/workers-que-se-llaman.md).

## Precio: MVP, crecimiento y escala

<!-- costes:22 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Peticiones/mes | 5 M / 50 M / 500 M |
| CPU | 2 ms en el gateway + 5 ms en el servicio interno por petición |
| Service bindings | Sin cargo de petición adicional en los Workers internos; se paga su CPU |
| D1 | Como la arquitectura 02 |

| Escenario | Total al mes |
| --- | --- |
| MVP | **5,10 $** |
| Crecimiento | **25,65 $** |
| Escala | **317,65 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 5 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 7 ms de CPU por petición | (35 − 30) × 0,02 $ / M ms de CPU | 0,10 $ |
| D1: filas leídas | 100 M filas leídas | dentro de lo incluido (25 000 M filas leídas) | 0,00 $ |
| D1: filas escritas | 1 M filas escritas | dentro de lo incluido (50 M filas escritas) | 0,00 $ |
| D1: almacenamiento | 1 GB | dentro de lo incluido (5 GB-mes) | 0,00 $ |
| **Total** | | | **5,10 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 50 M peticiones | (50 − 10) × 0,30 $ / M peticiones | 12,00 $ |
| CPU de Workers | 7 ms de CPU por petición | (350 − 30) × 0,02 $ / M ms de CPU | 6,40 $ |
| D1: filas leídas | 1000 M filas leídas | dentro de lo incluido (25 000 M filas leídas) | 0,00 $ |
| D1: filas escritas | 10 M filas escritas | dentro de lo incluido (50 M filas escritas) | 0,00 $ |
| D1: almacenamiento | 8 GB | (8 − 5) × 0,75 $ / GB-mes | 2,25 $ |
| **Total** | | | **25,65 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 500 M peticiones | (500 − 10) × 0,30 $ / M peticiones | 147,00 $ |
| CPU de Workers | 7 ms de CPU por petición | (3 500 − 30) × 0,02 $ / M ms de CPU | 69,40 $ |
| D1: filas leídas | 10 000 M filas leídas | dentro de lo incluido (25 000 M filas leídas) | 0,00 $ |
| D1: filas escritas | 100 M filas escritas | (100 − 50) × 1,00 $ / M filas escritas | 50,00 $ |
| D1: almacenamiento | 40 GB repartidos en 5 bases | (40 − 5) × 0,75 $ / GB-mes | 26,25 $ |
| Plan Pro | Plan Pro en la zona | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **317,65 $** |

Partir en varios Workers no multiplica las peticiones facturadas: las llamadas por service binding no cobran petición. Sí suma la CPU de cada Worker.

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:22 -->

## Seguridad

- No pongas `fetch()` a la URL pública de otro Worker tuyo: en rutas y `workers.dev` de la misma zona da el error 1042, y el WAF no se aplica a esas subpeticiones.
- Pasa la identidad del usuario como argumento de la llamada RPC; no la reconstruyas en cada servicio.

## Enlaces oficiales

- [Service bindings](https://developers.cloudflare.com/workers/runtime-apis/bindings/service-bindings/) (página del 12-11-2026)
- [RPC](https://developers.cloudflare.com/workers/runtime-apis/rpc/) (12-10-2026)
- [workers.dev](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/) y [Version URLs](https://developers.cloudflare.com/workers/versions-and-deployments/version-urls/)
- [Custom Domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/) (12-11-2026)
- [Rate Limiting binding](https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/)

</details>
