# Workers: configuración inicial y buenas prácticas

> **En una frase:** Cómo configurar un proyecto de Workers desde el principio: configuración, tipos, tests, entornos y despliegues.

```mermaid
flowchart LR
    C["Configuración"] --> T["Tipos y tests"]
    T --> E["Entornos"]
    E --> CI["CI/CD"]
    CI --> V["Despliegue gradual"]
    V --> R["Vuelta atrás si falla"]
```

**Qué es y para qué sirve.** Un [Worker](../CONCEPTOS.md#worker) es tu código ejecutándose en la red de Cloudflare. El proyecto se describe en `wrangler.jsonc`: nombre, fecha de compatibilidad, [bindings](../CONCEPTOS.md#binding) a datos y entornos. Configurarlo bien desde el principio ahorra sustos al llegar a producción.

**Lo esencial**

1. Fecha de compatibilidad actual y nodejs_compat.
2. Tipos con wrangler types y tests en el runtime de Workers.
3. Staging y producción separados.
4. Despliegue gradual y vuelta atrás en un minuto.

Comprobado en la documentación oficial el **07-12-2026**. **[CAMBIA]** marca lo que ha cambiado hace poco o está cambiando; **[BETA]**, lo que la documentación marca como beta.

<details>
<summary><strong>Detalle</strong>: paso a paso, API, Terraform, excepciones y casos límite</summary>

Cómo dejar un Worker ordenado desde el primer día. Para el paso a producción, usa la checklist de [Worker en producción](worker-en-produccion.md); para APIs, [APIs en Workers](apis.md); para lo que conviene evitar, [antipatrones](antipatrones.md).

## 1. Configuración base

Partimos de `wrangler.jsonc` porque es lo que usa hoy casi todo el ecosistema.

```jsonc
{
  "$schema": "./node_modules/wrangler/config-schema.json",
  "name": "mi-api",
  "main": "src/index.ts",
  "compatibility_date": "2026-12-07",          // la fecha del día en que empiezas
  "compatibility_flags": ["nodejs_compat"],
  "workers_dev": false,                          // explícito
  "preview_urls": false,                         // explícito
  "upload_source_maps": true,
  "observability": { "enabled": true, "head_sampling_rate": 1 },
  "routes": [{ "pattern": "api.example.com", "custom_domain": true }]
}
```

- **`compatibility_date`**: fija qué cambios del runtime se aplican. Ponla al día al crear el proyecto y súbela a propósito, probando. La documentación describe sobre todo el comportamiento actual.
- **`nodejs_compat`**: actívalo salvo que tengas un motivo; lo necesitan muchas librerías, SDK y Hyperdrive.
- **`workers_dev` y `preview_urls` en `false`, siempre explícitos.** Ver el [punto 1 de la checklist](worker-en-produccion.md#1-dominio-propio-en-lugar-de-workersdev).
- **Source maps**: **[CAMBIA]** desde el 20-10-2026 Wrangler los sube por defecto. No publiques los mapas del servidor como Static Assets.

> **Alternativa: CLI `cf` y `cloudflare.config.ts`** **[BETA] [CAMBIA]**
> Desde el 28-09-2026 existe una CLI nueva, `cf`, con configuración tipada en TypeScript (`cloudflare.config.ts`). El 17-11-2026 salió la 1.0.0-rc.1, y Cloudflare indica que el formato y los comandos `init`, `dev`, `build` y `deploy` serán estables en la 1.0. Parte de la documentación ya sugiere `cf` para proyectos nuevos.
> - `wrangler.jsonc` sigue siendo totalmente válido. `cf migrate` convierte un proyecto.
> - No mezcles: si existe `cloudflare.config.ts`, `cf` ignora `wrangler.jsonc`. No lances `cf deploy` en un proyecto Wrangler sin migrarlo.
> - Fuentes: [CLI beta](https://developers.cloudflare.com/changelog/post/2026-09-28-cloudflare-cli-beta/), [release candidate](https://developers.cloudflare.com/changelog/post/2026-11-17-release-candidate/), [migrar desde Wrangler](https://developers.cloudflare.com/cf/wrangler/migrate/).

## 2. Tipos con `wrangler types`

- `npx wrangler types` genera `worker-configuration.d.ts` con la interfaz `Env` de tus bindings **y** los tipos del runtime según tu fecha y flags. No escribas `Env` a mano.
- Regenera tras cada cambio de configuración: `"type-check": "wrangler types && tsc"`.
- En CI, o lo generas en cada ejecución, o lo commiteas y ejecutas `wrangler types --check`, que falla si está desactualizado.
- No edites el fichero generado. Para tipar un service binding con RPC, pasa a `wrangler types` las configuraciones de los dos Workers (`-c ./wrangler.jsonc -c ../otro/wrangler.jsonc`).

Fuente: [TypeScript](https://developers.cloudflare.com/workers/languages/typescript/).

## 3. Tests y calidad

- **Tests** con `@cloudflare/vitest-plugin`: ejecutan las pruebas dentro del runtime de Workers con bindings reales en local.
- **Promesas flotantes**: activa la regla [`@typescript-eslint/no-floating-promises`](https://typescript-eslint.io/rules/no-floating-promises/). Una promesa sin `await` ni `ctx.waitUntil()` puede no ejecutarse (ver [antipatrones](antipatrones.md#2-promesas-flotantes)).

## 4. Entornos

- Cada `env.<nombre>` despliega **un Worker distinto** (`mi-api-staging`, `mi-api-production`).
- Bindings, `vars`, rutas y secretos **no se heredan**: decláralos en cada entorno.
- Despliega siempre con `--env` (o `CLOUDFLARE_ENV`): el Worker de nivel superior es otro despliegue aparte.
- Un service binding hacia un Worker con entornos lleva el sufijo: `"service": "worker-b-staging"`.
- El nombre del entorno puede acabar en certificados públicos: no uses nombres que revelen nada.
- Para una URL por rama o PR, mira **Previews** en lugar de crear entornos: [comparativa oficial](https://developers.cloudflare.com/workers/previews/compare-workflows/). Las Previews son públicas por defecto: protégelas con Access.

Ejemplo completo en la [checklist, punto 6](worker-en-produccion.md#6-entornos-staging-y-producción). Fuente: [Environments](https://developers.cloudflare.com/workers/wrangler/environments/).

## 5. CI/CD

**Opción A: Workers Builds** (integrado en Cloudflare). Conecta el repositorio desde **Settings › Builds**. La rama de producción crea y despliega una versión; las demás ramas crean o actualizan una Preview y pueden comentar la URL en el PR. Para subir versiones sin desplegar, cambia el comando a `npx wrangler versions upload`. El `name` del panel tiene que coincidir con el de `wrangler.jsonc`. Fuente: [Workers Builds](https://developers.cloudflare.com/workers/ci-cd/builds/).

**Opción B: GitHub Actions** con la acción oficial `cloudflare/wrangler-action@v4` y un token con la plantilla *Edit Cloudflare Workers*, limitado a la cuenta y las zonas necesarias.

```yaml
name: Deploy
on:
  push:
    branches: [main]
jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - run: npm ci && npm run type-check && npm test
      - uses: cloudflare/wrangler-action@v4
        with:
          apiToken: ${{ secrets.CLOUDFLARE_API_TOKEN }}
          accountId: ${{ secrets.CLOUDFLARE_ACCOUNT_ID }}
          command: deploy --env production
```

Fuente: [GitHub Actions](https://developers.cloudflare.com/workers/ci-cd/external-cicd/github-actions/).

## 6. Versiones, despliegue gradual y rollback

- `wrangler versions upload` → `wrangler versions deploy` con porcentajes (1 %, 10 %, 50 %, 100 %).
- **Version affinity**: con la cabecera `Cloudflare-Workers-Version-Key` (por ejemplo, puesta por una Transform Rule a partir de la cookie de sesión) un usuario no salta entre versiones. Las Transform Rules no funcionan en `workers.dev`: otra razón para el dominio propio.
- **Version skew**: durante un despliegue gradual, el Worker A nuevo puede llamar al B viejo. Mantén los contratos RPC compatibles hacia atrás.
- **Rollback**: `wrangler rollback [version-id]` o **Deployments** en el panel. Puedes volver a cualquiera de las **100 últimas versiones** (las de más de 30 días pueden haberse borrado).
- **Límites del rollback**: no toca los datos (un cambio de esquema de D1 puede romper el código viejo); no se permite si cambió el ciclo de vida de una clase de Durable Objects, ni si un bucket, namespace o cola de la versión destino ya no existe.

Fuentes: [Rollbacks](https://developers.cloudflare.com/workers/versions-and-deployments/rollbacks/), [Gradual deployments](https://developers.cloudflare.com/workers/versions-and-deployments/gradual-deployments/), [Version affinity](https://developers.cloudflare.com/workers/versions-and-deployments/gradual-deployments/version-affinity/).

## 7. Workers que llaman a otros Workers

Guía completa, con el error 1042 y el comportamiento del WAF: [Workers que se llaman entre sí](workers-que-se-llaman.md).

### Service bindings con RPC

La forma recomendada de que un Worker llame a otro: sin salir a Internet, sin latencia añadida apreciable y sin que el Worker destino necesite URL pública.

```jsonc
// wrangler.jsonc del Worker A (el que llama)
"services": [
  { "binding": "USUARIOS", "service": "usuarios-worker" },
  { "binding": "ADMIN", "service": "usuarios-worker", "entrypoint": "AdminApi" }
]
```

```ts
// usuarios-worker (Worker B)
import { WorkerEntrypoint } from "cloudflare:workers";

export default class extends WorkerEntrypoint<Env> {
  async getUsuario(id: string) {
    return this.env.DB.prepare("SELECT id, nombre FROM usuarios WHERE id = ?").bind(id).first();
  }
}

// En el Worker A
const u = await env.USUARIOS.getUsuario("42");   // siempre con await
```

- `entrypoint` apunta a una clase `WorkerEntrypoint` con nombre; sin él, se usa la exportación por defecto.
- Se pueden pasar datos clonables, funciones, `RpcTarget`, `ReadableStream`, `Request` y `Response`; el tamaño serializado máximo es 32 MiB (para más, streams).
- Cada llamada cuenta como subrequest; como máximo 32 invocaciones de Workers por petición.
- En el primer despliegue, despliega antes el Worker destino.

### No hagas `fetch()` a la URL pública de otro Worker tuyo

1. **Falla** en la misma zona si el destino está en una ruta o en `workers.dev` (**error 1042**). Solo funciona si el destino es un Custom Domain.
2. **Se salta tu seguridad**: las subrequests a un hostname de la misma zona no pasan por las custom rules ni las Managed Rules del destino.
3. Obliga a exponer el Worker a Internet y a montar autenticación propia.

### Workers internos sin ruta pública

Un Worker al que solo se llega por service binding, cola o cron: sin `routes`, con `"workers_dev": false` y `"preview_urls": false`. Superficie de ataque desde Internet: cero.

Fuentes: [Service bindings](https://developers.cloudflare.com/workers/runtime-apis/bindings/service-bindings/), [RPC](https://developers.cloudflare.com/workers/runtime-apis/bindings/service-bindings/rpc/), [Custom Domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/), [Limits](https://developers.cloudflare.com/workers/platform/limits/), [Feature interoperability](https://developers.cloudflare.com/waf/feature-interoperability/).

## 8. Durable Objects: `exports` y RPC

**[CAMBIA]** Para Workers nuevos, las clases de Durable Objects se declaran con el campo **`exports`** (declarativo) en lugar del array `migrations`. No se pueden mezclar en el mismo Worker y, una vez desplegado con `exports`, no se puede volver a `migrations`.

```jsonc
"durable_objects": { "bindings": [{ "name": "SALAS", "class_name": "Sala" }] },
"exports": { "Sala": { "type": "durable-object", "storage": "sqlite" } }
```

Llama a los métodos del objeto por RPC, con un stub por nombre:

```ts
const sala = env.SALAS.getByName("sala-42");
await sala.unir("ana");
```

- Para renombrar o borrar una clase, cambia su entrada a `"state": "renamed"` o `"state": "deleted"`. **Borrar elimina todos sus datos.**
- Despliega los cambios de ciclo de vida de clases por separado del resto: no admiten despliegue gradual y bloquean el rollback a versiones anteriores.
- Si ya tienes un Worker con `migrations`, sigue funcionando; la documentación explica cómo pasar a `exports` sin migrar datos.

Fuentes: [Durable Object class exports](https://developers.cloudflare.com/durable-objects/reference/durable-objects-migrations/), [Stubs y RPC](https://developers.cloudflare.com/durable-objects/best-practices/create-durable-object-stubs-and-send-requests/).

## 9. Workers for Platforms (por encima)

Si tu producto ejecuta **código de tus clientes o generado por IA**, mira [Workers for Platforms](https://developers.cloudflare.com/cloudflare-for-platforms/workers-for-platforms/): cada cliente en su Worker dentro de un *dispatch namespace*, un Worker que reparte y, opcionalmente, un Worker que controla las salidas. Si todo el código es tuyo, bastan los service bindings.

</details>

## Fuentes

Además de las enlazadas en cada sección: [Workers Best Practices](https://developers.cloudflare.com/workers/best-practices/workers-best-practices/) y [Wrangler configuration](https://developers.cloudflare.com/workers/wrangler/configuration/). Todo comprobado el 07-12-2026.
