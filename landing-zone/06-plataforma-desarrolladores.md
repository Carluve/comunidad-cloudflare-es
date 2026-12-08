# 06. Plataforma de desarrolladores

> **En una frase:** Las reglas comunes para que todos los equipos publiquen Workers de la misma forma segura.

```mermaid
flowchart LR
    D["Persona desarrolladora"] --> G["Repositorio"]
    G --> CI["CI con token de cuenta"]
    CI --> S["Worker de staging"]
    CI --> P["Worker de producción"]
    P --> DOM["Dominio propio"]
```

**Qué es y para qué sirve.** Cuando varios equipos publican [Workers](../CONCEPTOS.md#worker) en la misma cuenta, hacen falta reglas comunes: nombres, entornos, secretos, quién despliega y cómo se protegen las URL de vista previa. Así cualquiera puede revisar o heredar un Worker de otro equipo.

**Lo esencial**

1. Una plantilla de configuración común, con workers.dev y previews apagados.
2. Un Worker por entorno, siempre en dominio propio.
3. Secretos con wrangler secret, nunca en el código.
4. Despliegues solo desde CI.

Fase: **día 2**. Comprobado en la documentación oficial el **08-12-2026**. Este bloque resume; el detalle está en [`buenas-practicas/`](../buenas-practicas/), con su propia fecha de comprobación.

<details>
<summary><strong>Detalle</strong>: cómo hacerlo, cuándo no aplica y cómo comprobarlo</summary>

**Qué consigues:** que cada Worker nuevo nazca con las mismas reglas: un Worker por entorno, siempre en dominio propio, sin URLs públicas que nadie vigila, con secretos guardados como secretos y con registros que no disparan la factura.

## Las reglas de la plataforma

| Regla | Por qué | Detalle |
| --- | --- | --- |
| **Un Worker por entorno** (`api-prod`, `api-staging`), cada uno en su cuenta si separas cuentas | Cada entorno de Wrangler despliega un Worker distinto; bindings, variables, rutas y secretos no se heredan | [Workers §4](../buenas-practicas/workers.md#4-entornos) |
| **Siempre en dominio propio** (Custom Domain o ruta) | Solo así pasa por el WAF, el rate limiting y los bots de tu zona ([04](04-linea-base-por-zona.md)) | [Checklist §1](../buenas-practicas/worker-en-produccion.md#1-dominio-propio-en-lugar-de-workersdev) |
| **`workers_dev: false` y `preview_urls: false`, explícitos** | `*.workers.dev` y las URLs de versión son públicas y quedan fuera de tu zona | [Workers §1](../buenas-practicas/workers.md#1-configuración-base) |
| **Secretos con `wrangler secret`**, nunca en `vars` | `vars` va en claro en la configuración y en el panel | [Checklist §3](../buenas-practicas/worker-en-produccion.md#3-secretos-con-wrangler-secret-nunca-en-vars) |
| **Service bindings** (RPC) entre Workers, no `fetch()` a la URL pública | Sin salir a internet, sin el error 1042 y sin exponer el Worker | [Workers que se llaman](../buenas-practicas/workers-que-se-llaman.md) |
| **Observabilidad con muestreo** | Desde el 01-12-2026 los logs y las trazas se pagan por ingesta y almacenamiento por encima de lo incluido | [Observabilidad](../buenas-practicas/observabilidad.md) |
| **Herramientas internas detrás de Access** | Las *previews* y los paneles son públicos si no los proteges | [05](05-zero-trust.md#3-paneles-internos-detrás-de-access) |
| **Despliegue desde CI con token de cuenta**, no desde portátiles | Trazabilidad y mínimo privilegio | [02 §5](02-identidad-y-acceso.md#5-cuentas-de-servicio-para-ci-tokens-de-cuenta) |

## Configuración de partida

Plantilla de `wrangler.jsonc` que recomendamos copiar a cada proyecto nuevo (adaptada de [Workers §1](../buenas-practicas/workers.md#1-configuración-base)):

```jsonc
{
  "$schema": "./node_modules/wrangler/config-schema.json",
  "name": "api-pedidos",
  "main": "src/index.ts",
  "compatibility_date": "2026-12-08",
  "compatibility_flags": ["nodejs_compat"],
  "workers_dev": false,
  "preview_urls": false,
  "upload_source_maps": true,
  "observability": {
    "enabled": true,
    "head_sampling_rate": 0.1          // baja el muestreo cuando crezca el tráfico
  },
  "secrets": { "required": ["PAGOS_API_KEY"] },
  "env": {
    "staging": {
      "routes": [{ "pattern": "api-staging.example.com", "custom_domain": true }]
    },
    "production": {
      "routes": [{ "pattern": "api.example.com", "custom_domain": true }]
    }
  }
}
```

- Los secretos se cargan con `npx wrangler secret put PAGOS_API_KEY --env production` (y otra vez con `--env staging`); `secrets.required` hace que el despliegue falle si falta alguno.
- Recuerda: cada entorno necesita **sus** bindings; no se heredan del nivel superior.

## Workers y Terraform: quién manda

Decide **una sola** fuente de verdad por recurso (opinión):

- **Código y versiones del Worker:** Wrangler (o la CLI `cf`) desde CI. Es lo que mejor gestiona el empaquetado, las versiones y los despliegues graduales.
- **Todo lo que rodea al Worker** (zona, DNS, reglas del WAF, Access, tokens, buckets, notificaciones): Terraform ([07](07-infraestructura-como-codigo.md)).

Si gestionas el mismo recurso con las dos herramientas, cada una deshará los cambios de la otra.

## Cuándo no aplica

- **Prototipos de un día**: `workers.dev` es cómodo para probar, siempre que no tenga datos reales y lo apagues después.
- **Un solo entorno** para un proyecto personal: aceptable si tienes rollback y no hay usuarios que dependan de él.

## Cómo comprobarlo

- `grep -L '"workers_dev": false' */wrangler.jsonc` no devuelve nada en tu monorepo.
- Ningún Worker de producción responde en `*.workers.dev`.
- `npx wrangler secret list --env production` muestra los nombres de `secrets.required`.

</details>

## Fuentes

- [Wrangler configuration](https://developers.cloudflare.com/workers/wrangler/configuration/), [Environments](https://developers.cloudflare.com/workers/wrangler/environments/), [workers.dev](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/), [Custom Domains](https://developers.cloudflare.com/workers/configuration/routing/custom-domains/), [Secrets](https://developers.cloudflare.com/workers/configuration/secrets/), [Service bindings](https://developers.cloudflare.com/workers/runtime-apis/bindings/service-bindings/), [Workers Logs](https://developers.cloudflare.com/workers/observability/logs/workers-logs/)

Todo comprobado el 08-12-2026, salvo lo enlazado en `buenas-practicas/`, comprobado el 07-12-2026.
