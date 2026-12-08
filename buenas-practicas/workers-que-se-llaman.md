# Workers que se llaman entre sí

> **En una frase:** Cuando un Worker tuyo llama a otro Worker tuyo, hazlo con un service binding, no con fetch() a su URL pública.

```mermaid
flowchart LR
    U[Cliente] -->|HTTPS| WAF[WAF de la zona]
    WAF --> A[Worker A: api.example.com]
    A -->|Service binding RPC| B[Worker B: interno, sin URL pública]
    A -.->|fetch a ruta o workers.dev en la misma zona| X[Error 1042]
    A -.->|fetch a Custom Domain en la misma zona| C[Worker C: Custom Domain]
    C --- N[Sin custom rules ni Managed Rules del destino]
```

Línea continua: lo recomendado. Líneas discontinuas: lo que conviene evitar.

**Qué es y para qué sirve.** Un *service binding* es un [binding](../CONCEPTOS.md#binding) que conecta un Worker con otro Worker de tu cuenta, sin pasar por Internet. Es más rápido, no cobra una petición extra en el Worker llamado y deja el segundo Worker sin URL pública.

**Lo esencial**

1. Usa un service binding con RPC: no sale a Internet.
2. El Worker de destino puede no tener URL pública.
3. fetch() a otro Worker de la misma zona da el error 1042 o se salta el WAF.
4. Pasa la identidad del usuario como argumento.

Comprobado en la documentación oficial el **08-12-2026**. Todo lo de esta página está disponible en todos los planes de Workers.

<details>
<summary><strong>Detalle</strong>: paso a paso, API, Terraform, excepciones y casos límite</summary>

**Qué consigues:** saber cómo debe llamar un Worker tuyo a otro Worker tuyo (service binding con RPC), por qué no hacerlo con `fetch()` a su URL pública, qué significa el error 1042 y qué pasa con el WAF en cada caso.

## Resumen

| Cómo llamas | ¿Funciona en la misma zona? | ¿Pasa por el WAF del destino? | ¿Necesita URL pública? | Recomendado |
| --- | --- | --- | --- | --- |
| **Service binding con RPC** | Sí | No aplica (no sale a Internet) | No | **Sí** |
| Service binding con `fetch()` | Sí | No aplica | No | Para código HTTP heredado |
| `fetch()` a una **ruta** o `workers.dev` de la misma zona | **No: error 1042** | — | Sí | No |
| `fetch()` a un **Custom Domain** de la misma zona | Sí | **No**: las custom rules y Managed Rules del destino no se evalúan | Sí | No |
| `fetch()` a un hostname de **otra zona** | Sí | Sí, el de esa zona | Sí | Solo si de verdad es un tercero |

## 1. Service binding con RPC

Un *service binding* es un binding en el Worker A que apunta al Worker B. La llamada no sale a Internet, normalmente se ejecuta en el mismo hilo y servidor, y el Worker B no necesita URL pública ([service bindings](https://developers.cloudflare.com/workers/runtime-apis/bindings/service-bindings/), página del 12-11-2026).

### Configuración del Worker que llama

```jsonc
// wrangler.jsonc del Worker A
{
  "name": "api",
  "main": "src/index.ts",
  "compatibility_date": "2026-12-08",
  "services": [
    { "binding": "USUARIOS", "service": "usuarios-interno" }
  ]
}
```

Si usas entornos, el nombre del servicio lleva el sufijo del entorno: `"service": "usuarios-interno-staging"`.

### Worker destino, sin URL pública

```jsonc
// wrangler.jsonc del Worker B
{
  "name": "usuarios-interno",
  "main": "src/index.ts",
  "compatibility_date": "2026-12-08",
  "workers_dev": false,
  "preview_urls": false
  // sin "routes": solo se llega por service binding
}
```

```ts
// usuarios-interno/src/index.ts
import { WorkerEntrypoint } from "cloudflare:workers";

export default class Usuarios extends WorkerEntrypoint<Env> {
  async fetch() {
    return new Response("No disponible", { status: 404 });
  }

  async getUsuario(id: string) {
    return this.env.DB.prepare("SELECT id, nombre FROM usuarios WHERE id = ?").bind(id).first();
  }
}
```

### Llamada

```ts
// api/src/index.ts
export default {
  async fetch(request, env): Promise<Response> {
    const id = new URL(request.url).searchParams.get("id") ?? "";
    const usuario = await env.USUARIOS.getUsuario(id); // siempre con await
    return Response.json(usuario ?? { error: "no encontrado" }, { status: usuario ? 200 : 404 });
  },
} satisfies ExportedHandler<Env>;
```

`npx wrangler types` genera el tipo del binding a partir de la configuración.

### Lo que hay que saber

- **Fecha de compatibilidad** igual o posterior a `2024-04-03` para RPC.
- Se pueden pasar datos clonables, funciones y clases `RpcTarget` (como *stubs*), `ReadableStream`, `Request` y `Response`. Tamaño serializado máximo: **32 MiB**; para más, streams ([RPC](https://developers.cloudflare.com/workers/runtime-apis/rpc/)).
- **Siempre con `await`**: si A no espera a B, B puede terminarse antes de tiempo.
- **Límites**: cada llamada cuenta como *subrequest*, y una petición puede tener como máximo **32 invocaciones de Workers** ([service bindings](https://developers.cloudflare.com/workers/runtime-apis/bindings/service-bindings/), 12-11-2026). Un bucle de Workers se corta con el **error 1019**.
- **Coste**: las peticiones por service binding no tienen cargo de petición adicional ([precios de Workers](https://developers.cloudflare.com/workers/platform/pricing/)); se paga la CPU que use cada Worker.
- **Primer despliegue**: despliega antes el Worker destino; si no, el binding no se puede crear.
- **Identidad**: si el Worker A está protegido con Access, `ctx.access` **no se propaga** por el binding. Pasa la identidad como argumento ([Access para Workers](https://developers.cloudflare.com/workers/configuration/cloudflare-access/)).
- **Varias interfaces**: con `"entrypoint": "AdminApi"` en el binding apuntas a una clase `WorkerEntrypoint` con nombre, para dar a cada consumidor solo los métodos que necesita.

## 2. Por qué no `fetch()` a la URL pública de otro Worker tuyo

### Error 1042

Según la [página de errores de Workers](https://developers.cloudflare.com/workers/observability/errors/) (28-11-2026), el 1042 significa que un Worker intentó hacer `fetch()` a otro Worker **de la misma zona**, algo que solo se admite con la *compatibility flag* `global_fetch_strictly_public`. También se devuelve para una URL `workers.dev` sin Worker detrás (por ejemplo, con `workers.dev` desactivado).

La página de [Custom Domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/) (12-11-2026) lo concreta:

- Si el destino está en una **ruta** o en `workers.dev` de la misma zona, la única forma de llamarlo es un **service binding**.
- Si el destino está en un **Custom Domain**, el `fetch()` funciona sin service binding.

### El WAF no se aplica

Que funcione no quiere decir que sea seguro. Un `fetch()` a un hostname de la misma zona es una *subrequest*, y **las custom rules y las Managed Rules del hostname destino no se evalúan** ([Custom Domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/) y [Security features interoperability](https://developers.cloudflare.com/waf/feature-interoperability/), ambas del 12-11-2026). Las subrequests a un hostname de **otra zona** sí pasan por la seguridad de esa zona.

Consecuencia práctica: si proteges `admin.example.com` con una custom rule y otro Worker de `example.com` le hace `fetch()`, esa regla no se aplica. No confíes en el WAF para el tráfico entre tus Workers; usa service bindings y autorización en el código.

### `global_fetch_strictly_public`

Con esta *flag*, `fetch()` enruta como si la petición viniera de Internet: las peticiones a la propia zona vuelven a la «puerta de entrada» de Cloudflare, pueden pasar otra vez por el mismo Worker y crear bucles. Sin la *flag*, esas peticiones van al **origen** de la zona saltándose los Workers del hostname y la seguridad de Cloudflare ([compatibility flags](https://developers.cloudflare.com/workers/configuration/compatibility-flags/), 18-09-2026). No la actives para «arreglar» un 1042: usa un service binding.

### Otros motivos

- Obliga a **exponer** el Worker destino a Internet y a montar autenticación propia.
- Añade **latencia** y consume *subrequests* externas.

## 3. Cuándo no aplica

- **Workers de cuentas distintas**: la documentación de RPC habla de Workers de la misma cuenta. Para llamar a un Worker de otra cuenta, trátalo como un servicio externo (dominio propio, WAF, autenticación). Está en la lista de cosas [sin confirmar](../landing-zone/README.md#sin-confirmar).
- **Código de tus clientes** (plataformas multi-tenant): mira Workers for Platforms y los *dispatch namespaces* ([workers.md, sección 9](workers.md#9-workers-for-platforms-por-encima)).
- **Durable Objects**: se llaman también por RPC, pero desde un *stub* (`env.SALAS.getByName("sala-42")`), no con un service binding ([workers.md, sección 8](workers.md#8-durable-objects-exports-y-rpc)).

## Cómo comprobarlo

1. En el panel, Worker interno › **Settings** › **Domains & Routes**: no debe haber rutas, Custom Domains ni `workers.dev` activos.
2. Desde fuera, una petición a la URL `workers.dev` que tendría el Worker interno debe fallar (no servir contenido).
3. En **Workers & Pages** › el Worker que llama › **Bindings**, aparece el service binding hacia el interno.
4. En los logs del Worker interno (Workers Logs) ves sus invocaciones aunque no tenga URL.

</details>

## Fuentes

- [Service bindings](https://developers.cloudflare.com/workers/runtime-apis/bindings/service-bindings/) y [RPC con service bindings](https://developers.cloudflare.com/workers/runtime-apis/bindings/service-bindings/rpc/)
- [RPC (runtime API)](https://developers.cloudflare.com/workers/runtime-apis/rpc/)
- [Custom Domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/)
- [Errores de Workers](https://developers.cloudflare.com/workers/observability/errors/)
- [Compatibility flags](https://developers.cloudflare.com/workers/configuration/compatibility-flags/)
- [Security features interoperability](https://developers.cloudflare.com/waf/feature-interoperability/)
- [Precios de Workers](https://developers.cloudflare.com/workers/platform/pricing/)
- Independiente: [JavaScript-native RPC](https://blog.cloudflare.com/javascript-native-rpc/), blog de Cloudflare del lanzamiento

Todo comprobado el 08-12-2026.
