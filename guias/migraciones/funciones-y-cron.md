[Inicio](../../README.md) › [Guías](../README.md) › [Migraciones](README.md) › Funciones y cron

# De funciones serverless y cron a Workers, Workflows y Cron Triggers

> **En una frase:** Cada función HTTP pasa a ser una ruta de un Worker; cada tarea programada, un Cron Trigger; y cada proceso largo con pasos, un Workflow que se reintenta solo.

## Cuándo tiene sentido

- Funciones cortas que responden a HTTP, webhooks o colas.
- Tareas programadas que hoy viven en un servidor con `crontab` o en un programador de otra nube.
- Procesos de varios pasos que deben sobrevivir a fallos (cobros, sincronizaciones, informes).
- **No encaja** si la función necesita binarios nativos, mucha memoria o un sistema operativo completo: para eso, [Containers](../containers-y-kubernetes.md).

## Requisitos

- Inventario de funciones: disparador, tiempo de ejecución, memoria, dependencias y secretos.
- Workers Paid si alguna función pasa de 10 ms de CPU.

## Equivalencias

| Hoy | En Cloudflare |
| --- | --- |
| Función HTTP | Ruta de un Worker (con [Hono](../frameworks.md#hono) si son muchas) |
| Función que consume una cola | Consumidor de Queues |
| `crontab` o programador | Cron Trigger (`triggers.crons`, en UTC) |
| Orquestación de pasos | Workflows (`step.do()`, `step.sleep()`) |
| Varias funciones que se llaman | Service bindings con RPC ([arquitectura 22](../../arquitecturas/22-gateway-api-service-bindings/)) |

## Pasos

1. Crea el proyecto: `npm create cloudflare@latest -- mis-tareas` o, para Workflows, `npm create cloudflare@latest -- mis-trabajos --template "cloudflare/workflows-starter"`.
2. Mueve la lógica a los *handlers*: `fetch()` para HTTP, `queue()` para colas, `scheduled()` para cron.
3. Declara los horarios:

   ```jsonc
   { "triggers": { "crons": ["0 6 * * *", "*/15 * * * *"] } }
   ```

4. Convierte variables de entorno en `vars` y secretos con `npx wrangler secret put`.
5. Para trabajos largos, haz que `scheduled()` cree instancias del Workflow en lugar de hacer el trabajo él mismo.

## Probar sin cortar el servicio

- En local: `npx wrangler dev --test-scheduled` y `curl "http://localhost:8787/cdn-cgi/local/scheduled?cron=0+6+*+*+*"`. Desde Wrangler 4.139.0 también puedes lanzarlo desde Local Explorer (`/cdn-cgi/local/explorer`).
- En producción, ejecuta la tarea nueva en modo «solo registrar» (sin escribir) durante unos días en paralelo con la antigua y compara resultados.
- Haz las tareas idempotentes: si las dos versiones coinciden un día, no debe pasar nada.

## Marcha atrás

Desactiva el Cron Trigger (quítalo de `triggers.crons` y despliega) y vuelve a activar la tarea antigua. Para funciones HTTP, devuelve el tráfico al *endpoint* anterior.

## Coste y riesgos

- **Coste:** Workers se cobra por peticiones y tiempo de CPU; Workflows, además, por el estado que guarda. Referencia: el bloque de coste de la [arquitectura 12](../../arquitecturas/12-cron-jobs-workflows/).
- **Riesgos:** los horarios van en UTC (cuidado con los cambios de hora); las dependencias de Node.js no compatibles; ejecuciones dobles durante la convivencia si la tarea no es idempotente.

**Arquitecturas relacionadas:** [11. Webhooks y colas](../../arquitecturas/11-webhooks-colas/), [12. Tareas programadas y trabajos largos](../../arquitecturas/12-cron-jobs-workflows/).

Fuentes: [Cron Triggers](https://developers.cloudflare.com/workers/configuration/cron-triggers/), [changelog del 17-10-2026 (Local Explorer)](https://developers.cloudflare.com/changelog/post/2026-10-17-local-explorer-cron-triggers/), [Workflows](https://developers.cloudflare.com/workflows/).
