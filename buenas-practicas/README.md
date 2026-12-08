# Buenas prácticas

> **En una frase:** Lo que conviene saber antes y después de poner algo en producción en Cloudflare.

```mermaid
flowchart LR
    I["Empiezo"] --> C["Checklist de producción"]
    C --> W["Workers y APIs"]
    W --> S["Seguridad"]
    S --> O["Observabilidad, costes y límites"]
```

**Qué es y para qué sirve.** Guías cortas sobre cómo configurar, proteger, vigilar y pagar lo que publicas en Cloudflare. Si un término no te suena (zona, binding, WAF…), está en [Conceptos](../CONCEPTOS.md).

**Lo esencial**

1. Empieza por la [checklist de producción](worker-en-produccion.md).
2. Después, [Workers](workers.md) y [APIs](apis.md).
3. Antes de lanzar, [seguridad](seguridad/README.md), [costes](costes.md) y [límites](limites.md).

Lo que conviene saber antes y después de poner algo en producción sobre Cloudflare.

| Página | Para qué |
| --- | --- |
| [Lo que tiene que tener un Worker en producción](worker-en-produccion.md) | Checklist de lanzamiento, punto por punto, con casillas |
| [Workers](workers.md) | Configuración inicial, tipos, CI/CD, entornos, versiones, Worker a Worker y Durable Objects |
| [Workers que se llaman entre sí](workers-que-se-llaman.md) | Service bindings con RPC, error 1042, Custom Domains y por qué el WAF no se aplica entre tus Workers |
| [APIs en Workers](apis.md) | Router, validación, errores, CORS, autenticación, rate limiting, caché, D1 e idempotencia |
| [Antipatrones](antipatrones.md) | Errores habituales y qué hacer en su lugar |
| [Seguridad](seguridad/README.md) | Guías «cómo hacer»: Managed Rules, Bot Fight Mode, rate limiting, Access, Turnstile |
| [Observabilidad](observabilidad.md) | Logs, trazas y métricas sin sorpresas en la factura |
| [Costes](costes.md) | Precios de referencia y cómo estimar |
| [Límites](limites.md) | Los límites que suelen morder en producción |
| [Anexo de planes](anexo-planes.md) | Comparativa Free / Pro / Business / Enterprise de lo que se cita en las guías |

Todas las cifras llevan fecha de comprobación y enlace a la fuente oficial. Si ves una desactualizada, abre un PR con el enlace nuevo.
