# Observabilidad

> **En una frase:** Ver qué pasa en tus Workers (logs, trazas y métricas) sin sorpresas en la factura.

```mermaid
flowchart LR
    W["Worker"] --> L["Logs en JSON"]
    W --> T["Trazas"]
    L --> P["Panel de observabilidad"]
    T --> P
    P --> A("Alertas")
```

**Qué es y para qué sirve.** La observabilidad es poder ver qué hace tu [Worker](../CONCEPTOS.md#worker) en producción: sus logs, sus trazas y sus métricas. Desde el 01-12-2026 se cobra por GB ingerido y almacenado, así que conviene activarla con muestreo.

**Lo esencial**

1. Activa la observabilidad antes de lanzar.
2. Escribe logs en JSON con console.log.
3. Ajusta el muestreo al tráfico: desde el 01-12-2026 se cobra.

Comprobado en la documentación oficial el **07-12-2026**.

<details>
<summary><strong>Detalle</strong>: paso a paso, API, Terraform, excepciones y casos límite</summary>

Qué activar para saber qué pasa en producción, y cuánto cuesta.

## Qué activar

| Herramienta | Para qué | Cómo |
| --- | --- | --- |
| Workers Logs | Ver `console.log` y excepciones en el panel | `"observability": { "enabled": true }` |
| Trazas **[BETA]** | Seguir una petición por subrequests y bindings (compatibles con OpenTelemetry) | `"traces": { "enabled": true, "head_sampling_rate": 0.05 }` dentro de `observability` |
| Métricas | Peticiones, errores, CPU, memoria por versión | Pestaña **Metrics** del Worker (siempre activa) |
| Logpush | Enviar logs a tu SIEM o a R2 | Trabajo de Logpush de la cuenta |
| Tail Workers | Procesar logs con tu propio código | `tail_consumers` en la configuración |

Desde septiembre de 2026, las gráficas de **Metrics** marcan cada despliegue y cada despliegue gradual, lo que ayuda a ver si un error empezó con una versión concreta.

## Buenas prácticas

- **Logs estructurados en JSON**, con un identificador de petición (`cf-ray`) para poder correlacionar.
- **Muestreo**: con mucho tráfico, baja `head_sampling_rate` (por ejemplo, `0.1`). Los errores siguen siendo los que más importan: considera loguear siempre los errores y muestrear el resto.
- **Nada sensible en los logs**: ni tokens, ni contraseñas, ni datos personales.
- **Alertas**: configura notificaciones de tasa de errores en **Notifications** y revisa los Security Events de la zona (ver [seguridad](seguridad/README.md)).

## Precio (desde el 01-12-2026)

Desde el 1 de diciembre de 2026, Workers Logs, las trazas, los logs de contenedores, los logs de acceso a datos de R2 y los logs de AI Gateway comparten una misma cuota:

| Concepto | Incluido (Workers Paid) | Por encima |
| --- | --- | --- |
| Ingesta | 50 GB/mes | 0,25 $/GB |
| Almacenamiento | 10 GB-mes | 0,10 $/GB-mes |

En **Workers Free** la cuota es de 0,5 GB de ingesta al día con 7 días de retención; al llegar al límite se deja de ingerir hasta las 00:00 UTC. Con retención de 7 días, el almacenamiento incluido (10 GB-mes) cubre unos 43 GB de ingesta al mes, así que en Paid **lo primero que empieza a cobrarse es el almacenamiento**, no la ingesta.

Logpush: 25 GB incluidos; por encima, 0,03 $/GB a destinos de Cloudflare y 0,10 $/GB a destinos externos.

Retención de Workers Logs: 7 días; máximo 256 KB por línea de log.

Fuentes: [Observability pricing](https://developers.cloudflare.com/observability/pricing/) (página del 11-11-2026), [Workers Logs](https://developers.cloudflare.com/workers/observability/logs/workers-logs/) y [Logpush pricing](https://developers.cloudflare.com/changelog/post/2026-09-30-logpush-usage-based-pricing/) (changelog del 30-09-2026). Comprobado el 08-12-2026. Ojo: a esa fecha, cloudflare.com/plans todavía muestra el precio antiguo de Workers Logs por eventos; manda la página de la documentación.

</details>
