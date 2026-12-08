# Límites que importan en producción

> **En una frase:** Los límites de la plataforma que suelen sorprender en producción.

```mermaid
flowchart LR
    P["Una petición"] --> C["CPU por petición"]
    P --> S["Subrequests por petición"]
    P --> T["Tamaño de petición y respuesta"]
    P --> D["Límites de D1, R2 y colas"]
```

**Qué es y para qué sirve.** Cada producto tiene límites técnicos (CPU, memoria, tamaño, número de recursos) y muchos dependen de si tu cuenta está en Workers Free o Paid. Conocerlos antes de lanzar evita errores en producción que no salen en desarrollo.

**Lo esencial**

1. Conoce el límite de CPU y de subrequests de tu plan.
2. D1: 10 GB por base de datos.
3. Para ficheros grandes, R2 con URL firmada.
4. Mira los límites antes de elegir la arquitectura.

Comprobado en la documentación oficial el **07-12-2026**. Las columnas Free y Paid se refieren a los planes de Workers (Workers Free y Workers Paid), no a los planes de la zona.

<details>
<summary><strong>Detalle</strong>: paso a paso, API, Terraform, excepciones y casos límite</summary>

Los límites que más se encuentran al pasar a producción. No es la lista completa: la referencia es siempre la página oficial de cada producto.

## Workers

| Límite | Workers Free | Workers Paid |
| --- | --- | --- |
| Peticiones | 100 000/día | Sin límite (se pagan por encima de lo incluido) |
| CPU por invocación | 10 ms | 30 s por defecto, configurable hasta 5 min (15 min en crons con intervalo de 1 h o más) |
| `waitUntil()` tras la respuesta | 30 s | 30 s |
| Subrequests por invocación | 50 | 10 000 por defecto (configurable con `limits.subrequests`) |
| Memoria por isolate | 128 MB | 128 MB |
| Tamaño del Worker (sin comprimir) | 64 MiB | 64 MiB |
| Tiempo de arranque | 1 s | 1 s |
| Workers por cuenta | 100 | 500 |
| Crons por cuenta | 5 | 1000 |
| Ficheros de Static Assets por versión | 20 000 | 100 000 |
| Tamaño por fichero de Static Assets | 25 MiB | 25 MiB |

Puedes fijar `limits.cpu_ms` para cortar invocaciones que se alarguen y acotar el coste. El **tamaño máximo del cuerpo de la petición** no depende del plan de Workers sino del de la zona: 100 MB en Free y Pro, 200 MB en Business, hasta 5 GB en Enterprise. Fuente: [Workers limits](https://developers.cloudflare.com/workers/platform/limits/), página del 25-11-2026.

## D1

| Límite | Valor (Paid) |
| --- | --- |
| Tamaño por base de datos | 10 GB (no se puede ampliar); 500 MB en Workers Free |
| Almacenamiento por cuenta | 1 TB |
| Resultado máximo de una consulta | 50 MB (desde el 04-11-2026) |
| Duración máxima de una consulta | 30 s |
| Time Travel (restaurar a un punto) | 30 días (7 en Workers Free) |
| Consultas por invocación del Worker | 1000 (50 en Workers Free) |

**Importante:** cada base de datos D1 procesa las consultas de una en una. El rendimiento máximo es aproximadamente 1 / (duración media de la consulta): con consultas de 1 ms, unas 1000 por segundo. Si necesitas más, reparte por base de datos (una por cliente o por tenant). Fuente: [D1 limits](https://developers.cloudflare.com/d1/platform/limits/), página del 30-11-2026.

## Durable Objects

| Límite | Valor |
| --- | --- |
| Almacenamiento por objeto (SQLite) | 10 GB |
| Peticiones por objeto | Límite blando de unas 1000/s |
| Tamaño de mensaje WebSocket recibido | 32 MiB |
| CPU por petición | 30 s por defecto, configurable hasta 5 min; cada petición o mensaje reinicia el contador |
| Clases por cuenta | 500 (Paid), 100 (Free) |

Un Durable Object es un único hilo en una única ubicación: si una sala o un tenant concentra mucho tráfico, divide en varios objetos. Fuente: [Durable Objects limits](https://developers.cloudflare.com/durable-objects/platform/limits/), página del 13-11-2026.

## R2

- 100 000 buckets incluidos por cuenta (por encima, 0,10 $ por bucket al mes).
- Hasta 5 TiB por objeto; 5 GiB en una subida de una sola parte (para más, multipart).
- Hasta 100 reglas de notificación de eventos por bucket.

Fuentes: [R2 limits](https://developers.cloudflare.com/r2/platform/limits/) (01-12-2026) y [notificaciones de eventos](https://developers.cloudflare.com/r2/buckets/event-notifications/) (las 100 reglas no salen en la página de límites).

## Queues

| Límite | Valor |
| --- | --- |
| Tamaño de mensaje | 128 KB |
| Reintentos | 100 |
| Tamaño de lote del consumidor | hasta 100 mensajes |
| Espera máxima del lote | 60 s |
| Retención | 4 días por defecto, hasta 14 (Paid); 24 h en Free |
| Rendimiento por cola | 5000 mensajes/s |

Fuente: [Queues limits](https://developers.cloudflare.com/queues/platform/limits/), página del 30-10-2026.

</details>
