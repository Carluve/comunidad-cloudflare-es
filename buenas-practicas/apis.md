# APIs en Workers

> **En una frase:** Cómo construir una API en Workers que sea fácil de mantener y difícil de romper.

```mermaid
flowchart LR
    P["Petición"] --> R["Router"]
    R --> V["Validación"]
    V --> A["Autenticación"]
    A --> L["Límite de peticiones"]
    L --> H["Tu lógica"]
    H --> E["Respuesta o error en JSON"]
```

**Qué es y para qué sirve.** Una API en [Workers](../CONCEPTOS.md#worker) es un Worker que responde JSON. Lo que la hace mantenible es validar todo lo que entra, versionar y autenticar bien; lo que la protege son las capas de la zona ([WAF](../CONCEPTOS.md#waf), [rate limiting](../CONCEPTOS.md#rate-limiting)) y, para personas, [Access](../CONCEPTOS.md#access).

**Lo esencial**

1. Un router y validación con esquema en cada ruta.
2. Errores siempre en el mismo formato JSON.
3. Autenticación y límite de peticiones antes de la lógica.
4. Idempotencia en las operaciones que crean o cobran.

Comprobado en la documentación oficial el **07-12-2026**.

<details>
<summary><strong>Detalle</strong>: paso a paso, API, Terraform, excepciones y casos límite</summary>

Cómo montar una API sobre Workers que aguante producción: router, validación, errores, CORS, autenticación, rate limiting, caché, base de datos e idempotencia. La arquitectura completa está en [02. API con Workers y D1](../arquitecturas/02-api-workers-d1/).

## 1. Router

- **[Hono](https://hono.dev/docs/getting-started/cloudflare-workers)**: el más usado. Tipa los bindings con `new Hono<{ Bindings: Env }>()` y accede con `c.env`. Trae middlewares de `cors`, `secureHeaders`, `jwt` y `bearerAuth`. Para que su tipo `Env` no choque con el generado, `wrangler types --env-interface CloudflareBindings`. Si necesitas otros handlers, exporta `{ fetch: app.fetch, scheduled }`.
- **itty-router**: mínimo, para Workers sencillos.

## 2. Validación

- Valida cuerpo, query, parámetros y cabeceras **en el borde** y devuelve 400 antes de tocar la base de datos. Con Hono, `@hono/zod-validator`.
- **Usa zod 4.5.0 o posterior.** La página de límites de Workers lo recomienda porque las versiones anteriores consumen más memoria por esquema, y el isolate tiene 128 MB.
- Limita el tamaño del cuerpo antes de parsearlo.

## 3. Errores

- `try/catch` y respuestas de error en JSON uniformes (código y mensaje, sin trazas internas). Con Hono, centraliza en `app.onError()`.
- Registra con `console.error` en JSON para verlo en Workers Logs.
- **No uses `passThroughOnException()`** como gestión de errores: oculta los fallos enviando la petición al origen.

## 4. CORS

Responde al preflight `OPTIONS` con `Access-Control-Allow-Origin` (mejor una lista de orígenes que `*`, sobre todo con credenciales), `Access-Control-Allow-Methods`, `Access-Control-Allow-Headers` y `Access-Control-Max-Age`. Añade `Vary: Origin` si el origen permitido cambia por petición. Ejemplo en la [checklist, punto 8](worker-en-produccion.md#8-cors-y-cabeceras-de-seguridad). Fuente: [CORS header proxy](https://developers.cloudflare.com/workers/examples/cors-header-proxy/).

## 5. Autenticación

**JWT propios.** Verifica firma, `exp`, `iss` y `aud` (por ejemplo, con `jose`). El secreto, con `wrangler secret put`. Compara secretos en tiempo constante (`crypto.subtle.timingSafeEqual` sobre hashes) y genera tokens con `crypto.randomUUID()` o `crypto.getRandomValues()`, nunca con `Math.random()`.

**Cloudflare Access y service tokens** (personas y máquinas).

- Protege el Worker desde su pestaña **Access** o con una aplicación por hostname. Las políticas a nivel de Worker no admiten WebSockets.
- Dentro del Worker, `ctx.access` da la identidad autenticada; valida además el JWT de `Cf-Access-Jwt-Assertion` contra las claves de tu equipo, con JWKS remoto (las claves rotan).
- Para máquinas, **service tokens**: cabeceras `CF-Access-Client-Id` y `CF-Access-Client-Secret` y una política con la acción *Service Auth*.

**mTLS.** Entrante: activa mTLS en el hostname y crea una regla que bloquee los certificados no verificados o revocados; en el Worker, `request.cf.tlsClientAuth.certVerified` vale `"SUCCESS"` (es texto, no booleano). Saliente: binding `mtls_certificates`.

**API Shield** (parte en todos los planes, parte · *Enterprise*)

- **Schema Validation** (todos los planes, con límites por plan; la acción *Log* es · *Enterprise*): subes un OpenAPI 3.0 y el WAF marca o bloquea las peticiones que no cumplen el esquema. Ver el [anexo](anexo-planes.md#api-shield).
- **JWT Validation** · *Enterprise* (complemento de API Shield): verifica firma y caducidad del JWT antes de que llegue al Worker. Las claves no se refrescan solas desde una URL JWKS.
- Ambas funcionan sobre tráfico de tu zona: Worker en dominio propio.

Fuentes: [Access para Workers](https://developers.cloudflare.com/workers/configuration/cloudflare-access/), [Service tokens](https://developers.cloudflare.com/cloudflare-one/access-controls/service-credentials/service-tokens/), [Validar JWT de Access](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/validating-json/), [Variables de certificado cliente](https://developers.cloudflare.com/ssl/client-certificates/client-certificate-variables/), [mTLS binding](https://developers.cloudflare.com/workers/runtime-apis/bindings/mtls/), [Schema Validation](https://developers.cloudflare.com/api-shield/security/schema-validation/), [JWT Validation](https://developers.cloudflare.com/api-shield/security/jwt-validation/).

## 6. Rate limiting: en el código y en la zona

| | Binding de Rate Limiting (en el Worker) | Reglas de rate limiting del WAF (en la zona) |
| --- | --- | --- |
| Dónde actúa | Dentro del Worker | Antes del Worker |
| Clave | Lo que tú elijas: API key, usuario, tenant | Según plan (ver [anexo](anexo-planes.md)) |
| Precisión | Aproximada, local por ubicación | De la plataforma |
| Coste | Ejecuta el Worker | No gasta CPU ni peticiones del Worker |
| Requisito | Wrangler 4.36.0 o posterior | Worker en tu zona (dominio propio) |

```jsonc
"ratelimits": [
  { "name": "LIMITE_API", "namespace_id": "1001", "simple": { "limit": 100, "period": 60 } }
]
```

```ts
const { success } = await env.LIMITE_API.limit({ key: apiKeyId });
if (!success) return new Response("Demasiadas peticiones", { status: 429 });
```

- El periodo del binding solo puede ser de 10 o 60 segundos.
- **No uses la IP como clave** en el binding: NAT móvil y proxies comparten IP.
- Para límites estrictos y globales, un Durable Object por clave.

Fuentes: [Rate Limiting binding](https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/), [Rate limiting rules](https://developers.cloudflare.com/waf/rate-limiting-rules/).

## 7. Caché

**Workers Cache** **[CAMBIA]**: caché propia delante del Worker. Con `"cache": { "enabled": true }` y `Cache-Control` en tus respuestas, Cloudflare sirve los aciertos **sin ejecutar el Worker**.

- Solo GET y HEAD. `Set-Cookie` o `Authorization` hacen que se salte la caché.
- Por defecto, la versión del Worker forma parte de la clave: cada despliegue empieza en frío (opción `cross_version_cache`).
- Purga con `ctx.cache.purge({ tags: [...] })`.
- **Coste**: con la caché activada, **todas** las peticiones se facturan, también las de Static Assets (que sin caché son gratis); los aciertos no consumen CPU. Ejemplo oficial: 100 M de peticiones con un 80 % de aciertos, 34,20 $/mes.
- La documentación consultada no la marca como beta (07-12-2026).

**Cache API** (`caches.default`): control manual, pero local a cada ubicación, sin caché por niveles ni `stale-while-revalidate`, y no guarda respuestas con `Set-Cookie`. Guarda con `ctx.waitUntil(cache.put(...))`.

Fuentes: [Workers Cache](https://developers.cloudflare.com/workers/cache/), [Configuración](https://developers.cloudflare.com/workers/cache/configuration/), [Cache API](https://developers.cloudflare.com/workers/runtime-apis/cache/), [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/).

## 8. Base de datos

**D1**

- Siempre consultas preparadas con `.bind()`; `batch()` para varias sentencias en una ida.
- Índices para las consultas frecuentes.
- **Replicación de lectura + Sessions API**: `env.DB.withSession(bookmark)` lee de réplicas cercanas con consistencia secuencial; guarda el bookmark (por ejemplo, en una cabecera `x-d1-bookmark`). Sin coste adicional. Se anunció en beta pública en abril de 2025; comprueba su estado actual en la página oficial. La Sessions API solo existe en el binding, no en la API REST.
- D1 ya reintenta las lecturas; reintenta escrituras solo si son idempotentes (ver abajo).

**Hyperdrive** (si ya tienes Postgres o MySQL): pool de conexiones global y caché de consultas. **Crea un cliente por petición**; Hyperdrive mantiene el pool. Necesita `nodejs_compat`.

Fuentes: [D1 best practices](https://developers.cloudflare.com/d1/best-practices/), [Read replication](https://developers.cloudflare.com/d1/best-practices/read-replication/), [Retry queries](https://developers.cloudflare.com/d1/best-practices/retry-queries/), [Hyperdrive](https://developers.cloudflare.com/hyperdrive/).

## 9. OpenAPI

[chanfana](https://github.com/cloudflare/chanfana) (repositorio oficial de Cloudflare) genera OpenAPI a partir de esquemas zod, valida la entrada y funciona con Hono e itty-router. Ese mismo OpenAPI (en versión 3.0) te sirve para Schema Validation · *Enterprise*: una única fuente de verdad para documentación, validación en el código y validación en el borde.

## 10. Versionado

No hay guía oficial específica. Práctica habitual: prefijo `/v1/` con un sub-router por versión; una versión mayor puede ser otro Worker detrás de un Worker de entrada con service bindings. Recuerda que en un despliegue gradual conviven dos versiones del código.

## 11. Idempotencia

Repetir la misma petición (reintento, timeout, red caída) no debe aplicar el efecto dos veces. D1 puede confirmar una escritura aunque tu código expire.

1. El cliente genera una clave una vez por operación y la manda en la cabecera `Idempotency-Key` en cada reintento. (Es un [borrador del IETF](https://www.ietf.org/archive/id/draft-ietf-httpapi-idempotency-key-header-07.html), no un estándar cerrado.)
2. El Worker la guarda en una columna `UNIQUE`: `INSERT ... ON CONFLICT DO NOTHING` y `SELECT` dentro de un `batch()`.
3. Para coordinación estricta por clave, un Durable Object por clave.

Turnstile también acepta `idempotency_key` en `siteverify`. Fuente: [D1: retry queries](https://developers.cloudflare.com/d1/best-practices/retry-queries/).

</details>
