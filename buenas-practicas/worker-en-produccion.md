# Lo que tiene que tener un Worker en producción

> **En una frase:** La lista para pasar un Worker de «funciona» a «está listo para producción».

```mermaid
flowchart LR
    D["Dominio propio"] --> S["Secretos y entornos"]
    S --> P["Protección: Access y WAF"]
    P --> O["Logs y alertas"]
    O --> V["Versiones y vuelta atrás"]
    V --> L["Lanzamiento"]
```

**Qué es y para qué sirve.** Un [Worker](../CONCEPTOS.md#worker) que funciona en `workers.dev` aún no está listo para clientes: le falta un dominio propio, secretos bien guardados, protección y una forma de volver atrás. Esta lista recoge lo mínimo, con un enlace a la guía de cada punto.

Comprobado en la documentación oficial el **07-12-2026**.

## Lista de lanzamiento

Marca cada casilla antes de anunciar el lanzamiento.

- [ ] **1. Dominio propio**: el Worker sirve en un Custom Domain o en una ruta de tu zona, no en `*.workers.dev`.
- [ ] **1b.** `workers_dev = false` y `preview_urls = false` (o protegidas con Access) en la configuración de producción.
- [ ] **2. Paneles protegidos**: todo `/admin`, panel interno o herramienta de backoffice está detrás de Cloudflare Access y el Worker valida el JWT.
- [ ] **3. Secretos**: ningún secreto en `vars`, en el repositorio ni en `.dev.vars` commiteado; todos con `wrangler secret` y declarados en `secrets.required`.
- [ ] **4. Observabilidad**: logs activados con muestreo razonable, alertas de errores y un sitio donde mirar cuando algo falla.
- [ ] **5. Límites y costes**: conoces el límite de CPU, subrequests y tamaño que te afecta; tienes una estimación de coste y, si aplica, un límite de gasto.
- [ ] **6. Entornos**: staging y producción separados, con sus propios bindings, secretos y dominios.
- [ ] **7. Versiones y rollback**: sabes desplegar gradualmente y volver atrás en un minuto.
- [ ] **8. CORS y cabeceras de seguridad**: CORS con lista de orígenes, cabeceras de seguridad en todas las respuestas.
- [ ] **9. Validación de entrada**: todo lo que llega (cuerpo, query, cabeceras, mensajes de WebSocket) se valida con un esquema.
- [ ] **10. Crons y colas idempotentes**: un cron o un mensaje procesado dos veces no rompe nada.
- [ ] **11. Seguridad de la zona**: Managed Rules, rate limiting y protección de bots revisados para el hostname del Worker (ver [seguridad](seguridad/README.md)).
- [ ] **12. Worker a Worker por service binding**: ningún `fetch()` a la URL pública de otro Worker tuyo; los Workers internos, sin rutas ni URLs públicas.
- [ ] **13. CI con tipos y tests**: `wrangler types --check`, `tsc` y tests en el runtime de Workers antes de cada despliegue.

<details>
<summary><strong>Detalle de cada punto</strong>: por qué, cómo y cómo comprobarlo</summary>

Checklist para pasar un Worker de «funciona en mi `workers.dev`» a «puedo dormir tranquilo». Cada punto explica **por qué**, **cómo** y **cómo comprobarlo**, con enlace a la documentación oficial.

> Esta lista está hecha para crecer. Para añadir un punto, copia el [bloque de plantilla](#plantilla-para-añadir-un-punto) del final, dale el siguiente número y añade su casilla a la [lista de lanzamiento](#lista-de-lanzamiento).

## 1. Dominio propio en lugar de `*.workers.dev`

**Por qué.** La documentación oficial recomienda servir los Workers de producción en una ruta o un Custom Domain y no en `workers.dev`: ese subdominio «se trata como un sitio web Free» y está pensado para proyectos personales o que no son críticos para el negocio. Toda la seguridad que configuras en tu zona (WAF y sus Managed Rules, reglas personalizadas, rate limiting, gestión de bots, Configuration Rules, Transform Rules, caché) se aplica a los hostnames **de tu zona**. `workers.dev` no es tu zona, así que nada de eso le llega y no lo puedes configurar ahí.

Un ejemplo documentado: en `workers.dev` se aplica Browser Integrity Check y no puedes desactivarlo ni saltarlo; esos bloqueos ni siquiera aparecen en tus Security Events. La solución que da la documentación es servir el Worker en un Custom Domain o una ruta de tu zona y ajustar allí la regla.

**Cómo.** Dos opciones:

| | Custom Domain | Ruta (route) |
| --- | --- | --- |
| Cuándo | El Worker **es** el origen | El Worker va **delante** de un origen que ya existe |
| DNS y certificado | Los crea Cloudflare | Necesitas un registro DNS proxied (nube naranja) para el hostname |
| Rutas cubiertas | Todas las rutas del hostname | Solo el patrón (`example.com/api/*`) |
| `fetch()` desde otro Worker de la misma zona | Sí | No |

```jsonc
// wrangler.jsonc
{
  "name": "mi-api",
  "main": "src/index.ts",
  "compatibility_date": "2026-12-07",
  // Opción A: Custom Domain (el Worker es el origen)
  "routes": [{ "pattern": "api.example.com", "custom_domain": true }],
  // Opción B: ruta delante de un origen existente
  // "routes": [{ "pattern": "example.com/api/*", "zone_name": "example.com" }],

  "workers_dev": false,
  "preview_urls": false
}
```

Requisitos: la zona tiene que estar activa en tu cuenta de Cloudflare. No se puede crear un Custom Domain sobre un hostname que ya tenga un registro CNAME.

**Apagar `workers.dev` y las URLs de vista previa.**

- Panel: **Workers & Pages** › tu Worker › **Settings** › **Domains & Routes** › en `workers.dev`, **Disable**. En la misma pantalla, desactiva **Version URLs / Preview URLs**.
- Wrangler: `"workers_dev": false` y `"preview_urls": false`, y despliega.

Tres trampas documentadas:

1. Si lo desactivas en el panel pero no pones `workers_dev = false` en el fichero, el siguiente `wrangler deploy` **lo vuelve a activar**.
2. Desactivar `workers.dev` **no** desactiva las Version URLs, Preview URLs ni Deployment URLs. Ponlas a `false` explícitamente.
3. Si no indicas `preview_urls`, Wrangler no cambia el valor existente; en un Worker nuevo, su valor inicial sigue al de `workers_dev`. Mejor explícito.

Si necesitas las vistas previas (para revisar PRs), protégelas con Cloudflare Access: el panel lo permite con un clic en **Domains & Routes** › **Enable Cloudflare Access**.

**Cómo comprobarlo.**

```bash
curl -sI https://mi-api.<tu-subdominio>.workers.dev   # debería fallar o no resolver
curl -sI https://api.example.com/health               # 200 y cabecera server: cloudflare
```

Y en **Security** › **Analytics** › **Events** filtrando por el hostname `api.example.com`, deberías ver los eventos del WAF para ese hostname.

Fuentes: [Routes and domains](https://developers.cloudflare.com/workers/configuration/routing/), [workers.dev](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/), [Custom Domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/), [Version URLs](https://developers.cloudflare.com/workers/versions-and-deployments/version-urls/), [Workers Best Practices](https://developers.cloudflare.com/workers/best-practices/workers-best-practices/), [Error 1010](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-1xxx-errors/error-1010/). Comprobado el 07-12-2026.

## 2. Paneles y herramientas internas detrás de Access

**Por qué.** Un `/admin` «secreto» no es un control de acceso. Cloudflare Access pide identidad antes de que la petición llegue al Worker.

**Cómo.**

- Para un Worker entero (todas sus rutas, dominios, `workers.dev` y previews): **Workers & Pages** › tu Worker › **Access** › proteger el Worker. Ojo: según la documentación, las políticas de Access **a nivel de Worker no admiten WebSockets** (la petición de upgrade devuelve 403). Si usas WebSockets, protege por hostname.
- Para solo una parte (`app.example.com/admin/*`): una aplicación de Access por hostname y ruta.
- En el Worker, **valida el JWT** de la cabecera `Cf-Access-Jwt-Assertion` contra las claves públicas de tu equipo (`https://<equipo>.cloudflareaccess.com/cdn-cgi/access/certs`) y el `aud` de la aplicación. La cabecera es más fiable que la cookie.

Guía paso a paso: [Access para un panel de administración](seguridad/access-panel-admin.md).

**Cómo comprobarlo.** En una ventana privada, `https://app.example.com/admin` debe llevar a la pantalla de login de Access. `curl` sin cookie no debe devolver contenido del panel.

Fuentes: [Cloudflare Access para Workers](https://developers.cloudflare.com/workers/configuration/cloudflare-access/), [Validate JWTs](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/validating-json/). Comprobado el 07-12-2026.

## 3. Secretos con `wrangler secret`, nunca en `vars`

**Por qué.** Lo que pones en `vars` va en claro en el fichero de configuración y se ve en el panel. Los secretos no se pueden leer una vez guardados. La documentación lo dice tal cual: no uses `vars` para información sensible.

**Cómo.**

```bash
npx wrangler secret put STRIPE_KEY                  # producción
npx wrangler secret put STRIPE_KEY --env staging    # cada entorno tiene los suyos
```

```jsonc
// Declara qué secretos necesita el Worker: el deploy falla si falta alguno
{ "secrets": { "required": ["STRIPE_KEY", "DB_PASSWORD"] } }
```

- En local: `.dev.vars` o `.env` (uno de los dos, no ambos), y en `.gitignore` (`.dev.vars*`, `.env*`).
- Los secretos **no se heredan** entre entornos: hay que definirlos en cada uno.
- Para secretos compartidos entre varios Workers, mira [Secrets Store](https://developers.cloudflare.com/secrets-store/).
- Si usas despliegues graduales, usa `wrangler versions secret put`: `wrangler secret put` crea una versión y la despliega al momento.
- Publica un `.dev.vars.example` sin valores para que el equipo sepa qué secretos hacen falta.
- Compara secretos en tiempo constante y genera tokens con `crypto.randomUUID()`, nunca con `Math.random()`.

**Cómo comprobarlo.** `npx wrangler secret list` muestra nombres, no valores. `git grep -n -i -E "(api[_-]?key|secret|token)\s*[:=]"` no debería encontrar valores reales.

Fuentes: [Secrets](https://developers.cloudflare.com/workers/configuration/secrets/), [Environments](https://developers.cloudflare.com/workers/wrangler/environments/), [Configuration: secrets](https://developers.cloudflare.com/workers/wrangler/configuration/#secrets). Comprobado el 07-12-2026.

## 4. Observabilidad y logs

**Por qué.** Sin logs, el primer fallo en producción se diagnostica a ciegas.

**Cómo.**

```jsonc
{
  "observability": {
    "enabled": true,
    "head_sampling_rate": 1,
    "traces": { "enabled": true, "head_sampling_rate": 0.05 }
  },
  "upload_source_maps": true
}
```

- **[CAMBIA]** Desde el **01-12-2026**, logs y trazas se facturan con el precio de Cloudflare Observability (ingesta y almacenamiento por cuenta). El muestreo es tu control de coste.
- Las trazas automáticas siguen en beta y `observability.enabled` por sí solo activa solo los logs.

- Baja `head_sampling_rate` (por ejemplo, `0.1`) cuando el tráfico crezca: los logs consumen cuota y, por encima, se pagan (ver [Observabilidad](observabilidad.md)).
- Loguea en JSON estructurado (`console.log({ evento, id, ms })`) para poder filtrar.
- Nunca loguees secretos, tokens ni datos personales.
- Configura notificaciones de errores en **Notifications**.

**Cómo comprobarlo.** Provoca un error controlado en staging y encuéntralo en **Workers & Pages** › tu Worker › **Logs** en menos de un minuto.

Detalle y precios: [Observabilidad](observabilidad.md).

## 5. Límites y costes

**Por qué.** Los límites de CPU, subrequests o tamaño se notan en producción, no en local.

**Cómo.**

- Revisa la tabla de [límites](limites.md): por defecto, 30 s de CPU por invocación en Paid (hasta 5 min), 128 MB de memoria y 10 000 subrequests en Paid.
- Si quieres acotar el gasto de un Worker que se puede descontrolar, fija `limits.cpu_ms`.
- Estima el coste con la [guía de costes](costes.md) y revisa la opción de límite de gasto de Workers ([spend management](https://developers.cloudflare.com/workers/platform/spend-management/)).

**Cómo comprobarlo.** En **Metrics** del Worker, mira CPU por petición (p50 y p99) tras una prueba de carga y multiplícalo por tu tráfico previsto.

## 6. Entornos staging y producción

**Por qué.** Probar contra la base de datos de producción no es probar.

**Cómo.**

```jsonc
{
  "name": "mi-api",
  "env": {
    "staging": {
      "routes": [{ "pattern": "api-staging.example.com", "custom_domain": true }],
      "d1_databases": [{ "binding": "DB", "database_name": "mi-api-staging", "database_id": "<ID_STAGING>" }]
    },
    "production": {
      "routes": [{ "pattern": "api.example.com", "custom_domain": true }],
      "d1_databases": [{ "binding": "DB", "database_name": "mi-api-prod", "database_id": "<ID_PROD>" }]
    }
  }
}
```

- Cada entorno es un Worker distinto (`mi-api-staging`, `mi-api-production`).
- Rutas, bindings, `vars` y secretos **no se heredan**: decláralos en cada entorno.
- Protege staging con Access.
- Para vistas previas por rama o PR, mira [Previews](https://developers.cloudflare.com/workers/previews/), que aíslan recursos por rama.

**Cómo comprobarlo.** `npx wrangler deploy --env staging` publica `mi-api-staging` en su dominio y no toca producción.

Fuentes: [Environments](https://developers.cloudflare.com/workers/wrangler/environments/), [Previews](https://developers.cloudflare.com/workers/previews/). Comprobado el 07-12-2026.

## 7. Versiones, despliegue gradual y rollback

**Por qué.** El rollback es tu red de seguridad.

**Cómo.**

- Sube una versión sin desplegarla con `wrangler versions upload`. Repártela, por ejemplo al 10 %, con `wrangler versions deploy`, mira las métricas y sube al 100 %.
- Para volver atrás, `wrangler rollback [VERSION_ID]` o, en el panel, **Deployments** › los tres puntos › **Rollback**. Se puede volver a cualquiera de las **100 últimas versiones** (las de más de 30 días pueden haberse borrado).
- Qué **no** se puede revertir:
  - Un rollback no cambia los recursos conectados: tablas de D1, objetos de R2, datos de KV.
  - No puedes volver a una versión anterior a un cambio de ciclo de vida de una clase de Durable Objects (migraciones).
  - Tampoco puedes volver si la versión usa un bucket, namespace o cola que ya no existe.
- Diseña las migraciones de esquema para que sean compatibles hacia atrás (primero añadir, luego usar, al final borrar).
- Despliega las migraciones de Durable Objects por separado del resto de cambios.

**Cómo comprobarlo.** Ensaya un rollback en staging antes del lanzamiento y cronométralo.

Fuentes: [Rollbacks](https://developers.cloudflare.com/workers/versions-and-deployments/rollbacks/), [Gradual deployments](https://developers.cloudflare.com/workers/versions-and-deployments/gradual-deployments/), [Gradual deployments con Durable Objects](https://developers.cloudflare.com/workers/versions-and-deployments/gradual-deployments/with-durable-objects/). Comprobado el 07-12-2026.

## 8. CORS y cabeceras de seguridad

**Por qué.** `Access-Control-Allow-Origin: *` en una API con cookies o tokens es una invitación. Y las cabeceras de seguridad cuestan una línea.

**Cómo.**

```ts
const ORIGENES = new Set(["https://app.example.com"]);

function cabeceras(origin: string | null): HeadersInit {
  const h: Record<string, string> = {
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Content-Security-Policy": "default-src 'self'; frame-ancestors 'none'",
  };
  if (origin && ORIGENES.has(origin)) {
    h["Access-Control-Allow-Origin"] = origin;
    h["Vary"] = "Origin";
    h["Access-Control-Allow-Methods"] = "GET,POST,OPTIONS";
    h["Access-Control-Allow-Headers"] = "Content-Type,Authorization";
  }
  return h;
}
```

- Responde a `OPTIONS` (preflight) con 204 y las mismas cabeceras.
- Para Static Assets, usa un fichero `_headers`.
- Ajusta la CSP a tu aplicación: la de arriba es un punto de partida estricto.

**Cómo comprobarlo.** `curl -sI -H "Origin: https://malo.example" https://api.example.com/` no debe devolver `Access-Control-Allow-Origin`.

Fuente: [Static Assets: headers](https://developers.cloudflare.com/workers/static-assets/headers/).

## 9. Validación de entrada

**Por qué.** El WAF reduce ruido, pero no conoce tus reglas de negocio. Toda entrada se valida en el Worker.

**Cómo.**

```ts
import { z } from "zod";

const Pedido = z.object({
  productoId: z.string().uuid(),
  cantidad: z.number().int().min(1).max(100),
});

const datos = Pedido.safeParse(await request.json().catch(() => null));
if (!datos.success) return new Response("Entrada no válida", { status: 400 });
```

- Usa **zod 4.5.0 o posterior**: la página de límites lo recomienda porque las versiones anteriores gastan más memoria por esquema.
- Limita el tamaño del cuerpo antes de parsearlo (mira `Content-Length` y corta).
- En D1, siempre consultas preparadas con `.bind()`, nunca concatenando cadenas.
- Valida también los mensajes de WebSocket y los mensajes de cola: también son entrada.

## 10. Crons y colas idempotentes

**Por qué.** Queues entrega **al menos una vez** y reintenta hasta 100 veces. Un cron puede solaparse con el anterior o reintentarse. Si procesar dos veces cobra dos veces, tienes un problema.

**Cómo.**

- Da a cada trabajo una clave de idempotencia (ID del mensaje, `fecha + tarea` en un cron) y guárdala: `INSERT ... ON CONFLICT DO NOTHING` en D1 y, si no se insertó, no repitas el efecto.
- Confirma (`ack`) mensaje a mensaje cuando el lote es parcial y configura una **dead letter queue** para lo que falle siempre.
- Para crons largos o de varios pasos, usa [Workflows](https://developers.cloudflare.com/workflows/), con pasos reintentables y estado.
- Recuerda el límite de crons por cuenta (ver [límites](limites.md)).

**Cómo comprobarlo.** En staging, envía el mismo mensaje dos veces y verifica que el efecto ocurre una vez.

Fuentes: [Queues: delivery guarantees](https://developers.cloudflare.com/queues/reference/delivery-guarantees/), [Queues: limits](https://developers.cloudflare.com/queues/platform/limits/). Comprobado el 07-12-2026.

## 11. Seguridad de la zona para el hostname del Worker

**Por qué.** Con el dominio propio (punto 1) ya puedes usar el WAF. Hay que encenderlo y ajustarlo.

**Cómo.** Sigue las guías de [seguridad](seguridad/README.md), por orden:

1. [Activar las WAF Managed Rules](seguridad/activar-managed-rules.md).
2. [Rate limiting](seguridad/rate-limiting.md) en login, registro y endpoints caros.
3. [Bot Fight Mode](seguridad/bot-fight-mode.md), con cuidado si tienes API o app móvil.
4. [Turnstile](seguridad/turnstile-formulario.md) en formularios públicos.

## 12. Worker a Worker por service binding

**Por qué.** Un `fetch()` a la URL pública de otro Worker tuyo falla en la misma zona si el destino está en una ruta o en `workers.dev` (error 1042) y, además, esas subrequests no pasan por el WAF del destino.

**Cómo.** Service binding con RPC (`WorkerEntrypoint`) y los Workers internos sin `routes`, con `workers_dev` y `preview_urls` a `false`. Detalle y código en [Workers, sección 7](workers.md#7-workers-que-llaman-a-otros-workers).

**Cómo comprobarlo.** `git grep -n "fetch(\"https://"` en el código no debe apuntar a tus propios dominios; los Workers internos no responden desde Internet.

Fuentes: [Service bindings](https://developers.cloudflare.com/workers/runtime-apis/bindings/service-bindings/), [Custom Domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/). Comprobado el 07-12-2026.

## 13. CI con tipos y tests

**Por qué.** Un binding renombrado o un tipo desactualizado se descubre en producción si nadie lo comprueba antes.

**Cómo.** En el pipeline: `npx wrangler types --check`, `tsc`, tests con `@cloudflare/vitest-plugin` y la regla `no-floating-promises`. Despliegue desde CI (Workers Builds o GitHub Actions), con token de permisos mínimos. Ver [Workers, secciones 2, 3 y 5](workers.md).

**Cómo comprobarlo.** Cambia el nombre de un binding en una rama: el pipeline debe fallar.

Fuentes: [TypeScript](https://developers.cloudflare.com/workers/languages/typescript/), [Workers Builds](https://developers.cloudflare.com/workers/ci-cd/builds/), [GitHub Actions](https://developers.cloudflare.com/workers/ci-cd/external-cicd/github-actions/). Comprobado el 07-12-2026.

## Plantilla para añadir un punto

```markdown
## NN. Título corto

**Por qué.** Una o dos frases: qué pasa si no lo haces.

**Cómo.** Pasos o configuración mínima. Marca solo lo que sea exclusivo de Enterprise.

**Cómo comprobarlo.** Un comando o una pantalla del panel.

Fuentes: [enlace oficial](https://developers.cloudflare.com/...). Comprobado el DD-MM-AAAA.
```

Añade también su casilla en la [lista de lanzamiento](#lista-de-lanzamiento).

</details>
