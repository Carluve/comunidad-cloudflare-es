[Inicio](../../README.md) › [Arquitecturas](../README.md) › [IA](../README.md#ia) · [← 04](../04-agente-ia-agents-sdk/) · [07 →](../07-panel-interno-access/)

# 20. Inferencia con Workers AI y AI Gateway

<img src="../../img/iconos/naranja/ai-gateway.svg" width="24" height="24" alt="AI Gateway" title="AI Gateway"> <img src="../../img/iconos/naranja/workers-ai.svg" width="24" height="24" alt="Workers AI" title="Workers AI">

> **En una frase:** Una sola puerta para todos los modelos de tu producto, de Workers AI o de otros proveedores, con caché, límites de gasto, reintentos con modelo de respaldo, registros y filtros de seguridad, sin cambiar el código cada vez que cambias de modelo.

![Diagrama de la arquitectura 20: Inferencia con Workers AI y AI Gateway. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. Todas las llamadas a modelos pasan por un gateway: ves coste, latencia y errores en un sitio.
2. Las tareas sencillas van a un modelo pequeño de Workers AI; las difíciles, al modelo que haga falta.
3. Las claves de los proveedores se guardan en el gateway (BYOK) o pagas con Unified Billing.
4. Pon límites de gasto y un modelo de respaldo para que un fallo o un abuso no te sorprendan.

**Familia:** IA  
**Nivel:** intermedio  
**Piezas:** AI Gateway, Workers AI, Workers, Secrets Store (BYOK), Workers Logs  
**Framework recomendado:** [Agents SDK](../../guias/frameworks.md#agents-sdk) (`createAI` con modelos de respaldo)  
**Precio orientativo:** el gateway no cuesta en sus funciones básicas; pagas los modelos. En el ejemplo, de unos 26 $/mes a unos 8560 $/mes, casi todo en el proveedor externo  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>

## Cómo funciona

1. Creas un gateway con autenticación y, si usas proveedores externos, guardas sus claves (BYOK) o compras créditos de Unified Billing.
2. Desde un Worker, llamas a los modelos por el binding `AI` indicando el gateway (o con `createAI` del paquete `agents`, que acepta una lista de modelos de respaldo).
3. El gateway aplica caché (respuestas idénticas se sirven sin llamar al proveedor), límites de peticiones y de gasto, y registra cada llamada.
4. Con rutas dinámicas defines reglas: por plan del cliente, por porcentaje (pruebas A/B) o por presupuesto, con un modelo de respaldo si se supera.
5. Guardrails y DLP revisan preguntas y respuestas.

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| Usas más de un modelo o más de un proveedor. | Solo haces una llamada esporádica a un modelo de Workers AI: el binding `env.AI.run()` sin gateway basta (aunque el gateway no cuesta y te da registros). |
| Quieres repartir y limitar el gasto en IA por cliente o por equipo. | Necesitas tu propio modelo afinado en tus GPU: llámalo desde AI Gateway como proveedor personalizado y mantén el resto igual. |
| Tus agentes de programación o internos llaman a modelos externos y quieres verlo todo. | |

## Cómo escala y sus límites

- **Gateways:** 10 por cuenta en Free y 20 en Paid; hasta 20 reglas de límite de gasto por gateway.
- **Caché:** peticiones de hasta 25 MB y TTL de hasta un mes; las respuestas en streaming no se cachean por defecto.
- **Unified Billing:** 200 peticiones por 60 s por gateway con credenciales gestionadas por Cloudflare (no aplica con tus propias claves) y comisión del 5 % sobre los créditos.
- **Registros:** los gateways creados desde el 24-09-2026 usan Workers Logs y su precio (50 GB incluidos al mes en Paid).
- **Modelos de Workers AI:** algunos exigen Workers Paid o créditos de AI Gateway, con límites de peticiones por minuto distintos.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Modelo | Workers AI pequeño (llama-3.1-8b fp8-fast, glm-4.7-flash) para clasificar, extraer y resumir | Modelos mayores de Workers AI (gpt-oss-120b, kimi) o externos para razonamiento, código o máxima calidad. |
| Pago de modelos externos | Tus claves (BYOK), sin comisión | Unified Billing si quieres una sola factura y no gestionar cuentas con cada proveedor. |
| Almacenamiento | Registros en Workers Logs | Logpush a R2 para guardarlos más tiempo o analizarlos ([18](../18-analitica-logs/)). |
| Base de datos | — | D1 o KV para guardar preferencias de modelo por cliente si no usas metadatos del gateway. |

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| Autenticación del gateway | Solo tus Workers usan el gateway | Todos |
| BYOK con Secrets Store | Las claves de los proveedores no viajan en el código | Todos |
| Límites de peticiones y de gasto | Frenan abusos y facturas sorpresa | Todos |
| Guardrails | Bloquean contenido dañino en preguntas y respuestas (se cobran como inferencia de Workers AI) | Todos |
| DLP | Detecta datos financieros e identificadores en el tráfico | Dos perfiles en todos; todos los perfiles con DLP de Zero Trust |
| Firewall for AI | Si expones el chat al público, en la zona | Ver [AI Security for Apps](https://developers.cloudflare.com/reference-architecture/architectures/ai-security-for-apps/) |

## Precio: MVP, crecimiento y escala

<!-- costes:20 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Peticiones a modelos/mes | 50 000 / 1 M / 20 M |
| Mezcla | 70 % a un modelo pequeño de Workers AI (llama-3.1-8b), 30 % a un modelo externo |
| Tokens | 1000 de entrada y 300 de salida por petición |
| Gasto en el proveedor externo | 15 / 300 / 6000 $ al mes, con Unified Billing |

| Escenario | Total al mes |
| --- | --- |
| MVP | **26,36 $** |
| Crecimiento | **432,14 $** |
| Escala | **8 563,90 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 0,05 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 3 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| llama-3.1-8b fp8-fast: entrada | 35 M | 35 × 0,045 $ / M tokens de entrada | 1,57 $ |
| llama-3.1-8b fp8-fast: salida | 10,5 M | 10,5 × 0,384 $ / M tokens de salida | 4,03 $ |
| Modelo externo (precio del proveedor) | modelo externo | 15 × 1,00 $ / $ al proveedor | 15,00 $ |
| AI Gateway: comisión de Unified Billing (5 %) | 5 % sobre 15 $ | 15 × 0,05 $ / $ de crédito | 0,75 $ |
| **Total** | | | **26,36 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 1 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 3 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| llama-3.1-8b fp8-fast: entrada | 700 M | 700 × 0,045 $ / M tokens de entrada | 31,50 $ |
| llama-3.1-8b fp8-fast: salida | 210 M | 210 × 0,384 $ / M tokens de salida | 80,64 $ |
| Modelo externo (precio del proveedor) | modelo externo | 300 × 1,00 $ / $ al proveedor | 300,00 $ |
| AI Gateway: comisión de Unified Billing (5 %) | 5 % sobre 300 $ | 300 × 0,05 $ / $ de crédito | 15,00 $ |
| **Total** | | | **432,14 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 20 M peticiones | (20 − 10) × 0,30 $ / M peticiones | 3,00 $ |
| CPU de Workers | 3 ms de CPU por petición | (60 − 30) × 0,02 $ / M ms de CPU | 0,60 $ |
| llama-3.1-8b fp8-fast: entrada | 14 000 M | 14 000 × 0,045 $ / M tokens de entrada | 630,00 $ |
| llama-3.1-8b fp8-fast: salida | 4200 M | 4 200 × 0,384 $ / M tokens de salida | 1 612,80 $ |
| Modelo externo (precio del proveedor) | modelo externo | 6 000 × 1,00 $ / $ al proveedor | 6 000,00 $ |
| AI Gateway: comisión de Unified Billing (5 %) | 5 % sobre 6000 $ | 6 000 × 0,05 $ / $ de crédito | 300,00 $ |
| Workers Logs (Observability) | 100 GB de logs del gateway | (100 − 50) × 0,25 $ / GB ingerido | 12,50 $ |
| **Total** | | | **8 563,90 $** |

Con caché en AI Gateway, las respuestas repetidas no llegan al proveedor: el ahorro depende de tu tasa de aciertos. Si pagas al proveedor con tu propia clave, no hay comisión del 5 %.

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:20 -->

## Código mínimo

```ts
import { createAI } from "agents/models/ai-sdk";
import { generateText } from "ai";

export default {
  async fetch(req, env): Promise<Response> {
    const ai = createAI({ binding: env.AI, id: "produccion" }); // nombre del gateway
    const { text } = await generateText({
      model: ai("@cf/meta/llama-3.1-8b-instruct-fp8-fast", { fallback: ["@cf/zai-org/glm-4.7-flash"] }),
      prompt: "Clasifica este ticket en facturación, técnico u otro: «No me llega la factura de noviembre»",
    });
    return Response.json({ categoria: text.trim() });
  },
} satisfies ExportedHandler<Env>;
```

</details>

## Enlaces oficiales

- [AI Gateway](https://developers.cloudflare.com/ai-gateway/) y [funciones](https://developers.cloudflare.com/ai-gateway/features/)
- [AI Gateway: precios](https://developers.cloudflare.com/ai-gateway/reference/pricing/) y [límites](https://developers.cloudflare.com/ai-gateway/reference/limits/)
- [Workers AI: precios por modelo](https://developers.cloudflare.com/workers-ai/platform/pricing/)
- [Agents: modelos con `createAI`](https://developers.cloudflare.com/agents/models/)
- [Reference Architecture: Multi-vendor AI observability and control](https://developers.cloudflare.com/reference-architecture/diagrams/ai/ai-multivendor-observability-control/)
- [Reference Architecture: Composable AI architecture](https://developers.cloudflare.com/reference-architecture/diagrams/ai/ai-composable/)
