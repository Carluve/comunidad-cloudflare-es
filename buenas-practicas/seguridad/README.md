# Seguridad: guías «cómo hacer»

> **En una frase:** Guías paso a paso para proteger lo que publicas en Cloudflare, y en qué orden actúa cada protección.

```mermaid
flowchart LR
    U[Visitante] --> DDoS[Protección DDoS]
    DDoS --> CR[Custom rules]
    CR --> RL[Rate limiting]
    RL --> MR[Managed Rules]
    MR --> SBFM[Super Bot Fight Mode]
    SBFM --> W[Worker u origen]
```

**Qué es y para qué sirve.** Cuando el tráfico pasa por Cloudflare ([proxy naranja](../../CONCEPTOS.md#proxy-naranja)), cada petición atraviesa varias capas antes de tu código: [WAF](../../CONCEPTOS.md#waf), [managed rules](../../CONCEPTOS.md#managed-rules), [rate limiting](../../CONCEPTOS.md#rate-limiting) y bots. Estas guías explican cada capa, en qué plan está y en qué orden activarla.

**Lo esencial**

1. Cada petición pasa por las protecciones en el orden del diagrama.
2. Si una regla bloquea, las siguientes ya no se evalúan.
3. Empieza por [Managed Rules](activar-managed-rules.md) y [rate limiting](rate-limiting.md).

Guías paso a paso para proteger lo que publicas en Cloudflare. Todas siguen el mismo formato ([plantilla](../../plantillas/guia-como-hacer.md)): qué consigues, requisitos, pasos en el panel, pasos por API o Terraform, cómo probar en modo seguro, excepciones y cómo comprobarlo.

**Requisito común:** casi todo lo de aquí se aplica a hostnames **de tu zona**. Si tu Worker sigue en `*.workers.dev`, empieza por el [punto 1 de la checklist de producción](../worker-en-produccion.md#1-dominio-propio-en-lugar-de-workersdev).

## Orden en que la petición atraviesa las protecciones

Simplificado, para la fase de petición:

Las fases son `ddos_l7` → `http_request_firewall_custom` → `http_ratelimit` → `http_request_firewall_managed` → `http_request_sbfm` (comprobado el 07-12-2026 en [Security features interoperability](https://developers.cloudflare.com/waf/feature-interoperability/)). Si una regla de una fase aplica una acción terminal (*Block*, *Managed Challenge*), las fases siguientes no se evalúan. Bot Fight Mode (el gratuito) va fuera de este sistema de fases y no se puede saltar con reglas.

Por eso una excepción en una custom rule (acción *Skip*) puede saltar fases posteriores, y por eso el rate limiting ve el tráfico que las custom rules han dejado pasar.

## Guías

| Guía | Estado |
| --- | --- |
| [Activar las WAF Managed Rules](activar-managed-rules.md) | Completa |
| [Bot Fight Mode](bot-fight-mode.md) | Completa |
| [Rate limiting](rate-limiting.md) | Completa |
| [Access para un panel de administración](access-panel-admin.md) | Completa |
| [Turnstile en un formulario](turnstile-formulario.md) | Completa |

¿Echas en falta una guía? Abre un issue con la plantilla «Nueva guía».

## Fuentes

- [WAF](https://developers.cloudflare.com/waf/)
- [Phases del Ruleset Engine](https://developers.cloudflare.com/ruleset-engine/about/phases/)
- Artículos relacionados (opinión del autor, no oficiales): «Managed Rules y Zero Wire» y «WAF en piloto automático, capa a capa», de Carlos Luengo, en [carlosluengo.com/blog](https://carlosluengo.com/blog/).
