[Inicio](../../README.md) › [Arquitecturas](../README.md) › [IA](../README.md#ia) · [← 19](../19-rag-ai-search/) · [20 →](../20-inferencia-ai-gateway/)

# 04. Agente de IA con Agents SDK

<img src="../../img/iconos/naranja/agents.svg" width="24" height="24" alt="Agents" title="Agents"> <img src="../../img/iconos/naranja/durable-objects.svg" width="24" height="24" alt="Durable Objects" title="Durable Objects"> <img src="../../img/iconos/naranja/workers-ai.svg" width="24" height="24" alt="Workers AI" title="Workers AI">

> **En una frase:** Un asistente de IA que recuerda cada conversación y puede hacer tareas, con una instancia de agente por usuario.

![Diagrama de la arquitectura 04: Agente de IA con Agents SDK. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Qué es y para qué sirve.** El Agents SDK monta cada agente sobre un [Durable Object](../../CONCEPTOS.md#durable-object), así que cada usuario tiene su instancia con memoria propia. El modelo de IA corre en Workers AI y se paga por tokens. Sirve para asistentes que recuerdan y ejecutan tareas.

**Lo esencial**

1. Cada usuario tiene su agente, con su memoria.
2. El agente llama al modelo y a tus herramientas.
3. Puede programar tareas para más tarde.
4. Controla el coste del modelo: es la parte cara.

**Familia:** IA  
**Nivel:** intermedio  
**Piezas:** Agents SDK (`agents`), Durable Objects con SQLite, Workers AI  
**Framework recomendado:** [Agents SDK](../../guias/frameworks.md#agents-sdk) con `useAgent` en React  
**Precio orientativo:** de unos 26 $/mes (10 000 conversaciones) a unos 2400 $/mes (1 M), casi todo en el modelo  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, cuándo usarla, coste, límites, seguridad y código</summary>

> Un agente con memoria propia, estado sincronizado con la interfaz y tareas programadas: cada usuario (o conversación) tiene su instancia, que vive en un Durable Object y llama a un modelo de Workers AI.


## Cómo funciona

1. La clase `Agent` del paquete `agents` **es** un Durable Object: cada nombre de instancia (`usuario-123`) tiene su estado, su SQLite y su planificador.
2. `routeAgentRequest()` enruta `/agents/{binding-en-kebab-case}/{nombre}` a la instancia correcta.
3. El cliente usa `useAgent` (`agents/react`): recibe el estado (`agent.state`) en tiempo real y llama a métodos marcados con `@callable()` como si fueran locales (`agent.stub.metodo()`).
4. El agente guarda memoria en `this.sql`, actualiza la interfaz con `this.setState()` y programa trabajo con `this.schedule()` o `this.scheduleEvery()`.
5. Las conexiones inactivas hibernan, como en la [arquitectura 03](../03-sala-tiempo-real-durable-objects/).
6. Para un chat con streaming, el SDK ofrece `AIChatAgent` (paquete `@cloudflare/ai-chat`).

## Cuándo usarla y cuándo no

**Úsala si…**

- Asistentes con memoria por usuario o por conversación.
- Agentes que hacen tareas en segundo plano o programadas (resúmenes diarios, seguimiento).
- Interfaces donde el estado del agente se ve en tiempo real (copilotos, paneles).

**No la uses si… (y qué usar)**

- Una llamada puntual a un modelo sin estado (clasificar un texto, resumir un documento): basta un Worker con `env.AI.run()`.
- Procesos largos de muchos pasos con reintentos garantizados: combina el agente con [Workflows](https://developers.cloudflare.com/workflows/).
- Si el modelo que necesitas no está en Workers AI: usa el proveedor externo a través de [AI Gateway](https://developers.cloudflare.com/ai-gateway/) desde el propio agente.

## Cómo escala y sus límites

- Cada usuario o conversación es su propia instancia: escala con el número de usuarios sin coordinarse entre ellos.
- Lo que crece de verdad es el coste del modelo: mide tokens por conversación y limita el historial que envías.

- Los de Durable Objects (ver [límites](../../buenas-practicas/limites.md#durable-objects)).
- Ventana de contexto y límites por modelo (página de cada modelo en Workers AI).
- Los modelos se retiran: revisa la fecha de retirada en el catálogo antes de elegir uno.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | SQLite del agente (memoria e historial) | R2 para ficheros que maneja el agente; KV para configuración común. |
| Base de datos | SQLite del agente | D1 o Hyperdrive para los datos de negocio que el agente consulta como herramienta. |
| IA y modelos | Workers AI (glm-4.7-flash) | Un modelo mayor o externo vía AI Gateway para tareas difíciles, con un modelo de respaldo ([20](../20-inferencia-ai-gateway/)); AI Search como herramienta de conocimiento ([19](../19-rag-ai-search/)). |

Guías: [almacenamiento y base de datos](../../guias/elegir-almacenamiento-y-base-de-datos.md) y [modelos de IA](../../guias/elegir-modelos-de-ia.md).

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| Autenticación | Cada usuario solo puede abrir su propia instancia | Código propio |
| Turnstile | Antes de abrir un chat público | Todos, sin coste |
| Rate limiting | Mensajes por usuario y por IP | Todos |
| Guardrails y límites de gasto de AI Gateway | Contenido dañino y facturas sorpresa | Todos |
| Firewall for AI | *Prompt injection* y datos personales en las preguntas | Ver [AI Security for Apps](https://developers.cloudflare.com/reference-architecture/architectures/ai-security-for-apps/) |

Más en [application security de punta a punta](../../guias/application-security.md).

## Precio: MVP, crecimiento y escala

<!-- costes:04 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Conversaciones/mes | 10 000 / 100 000 / 1 M |
| Por conversación | 10 turnos, 1500 tokens de entrada y 300 de salida por turno |
| Modelo | glm-4.7-flash en Workers AI |

| Escenario | Total al mes |
| --- | --- |
| MVP | **26,00 $** |
| Crecimiento | **222,65 $** |
| Escala | **2 384,45 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 0,2 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 3 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| Durable Objects: peticiones | 200 000 peticiones al agente | dentro de lo incluido (1 M peticiones) | 0,00 $ |
| Durable Objects: duración | 100 000 GB-s | dentro de lo incluido (0,4 M GB-s) | 0,00 $ |
| glm-4.7-flash: entrada | 150 M tokens de entrada | 150 × 0,06 $ / M tokens de entrada | 9,00 $ |
| glm-4.7-flash: salida | 30 M tokens de salida | 30 × 0,40 $ / M tokens de salida | 12,00 $ |
| **Total** | | | **26,00 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 2 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 3 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| Durable Objects: peticiones | 2 M | (2 − 1) × 0,15 $ / M peticiones | 0,15 $ |
| Durable Objects: duración | 1 M GB-s | (1 − 0,4) × 12,50 $ / M GB-s | 7,50 $ |
| Durable Objects: filas escritas | 20 M filas | dentro de lo incluido (50 M filas escritas) | 0,00 $ |
| glm-4.7-flash: entrada | 1500 M tokens | 1 500 × 0,06 $ / M tokens de entrada | 90,00 $ |
| glm-4.7-flash: salida | 300 M tokens | 300 × 0,40 $ / M tokens de salida | 120,00 $ |
| **Total** | | | **222,65 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 20 M peticiones | (20 − 10) × 0,30 $ / M peticiones | 3,00 $ |
| CPU de Workers | 3 ms de CPU por petición | (60 − 30) × 0,02 $ / M ms de CPU | 0,60 $ |
| Durable Objects: peticiones | 20 M | (20 − 1) × 0,15 $ / M peticiones | 2,85 $ |
| Durable Objects: duración | 10 M GB-s | (10 − 0,4) × 12,50 $ / M GB-s | 120,00 $ |
| Durable Objects: filas escritas | 200 M filas | (200 − 50) × 1,00 $ / M filas escritas | 150,00 $ |
| Durable Objects: almacenamiento | 20 GB de memoria | (20 − 5) × 0,20 $ / GB-mes | 3,00 $ |
| glm-4.7-flash: entrada | 15 000 M tokens | 15 000 × 0,06 $ / M tokens de entrada | 900,00 $ |
| glm-4.7-flash: salida | 3000 M tokens | 3 000 × 0,40 $ / M tokens de salida | 1 200,00 $ |
| **Total** | | | **2 384,45 $** |

El modelo es casi todo el coste: con un modelo mayor (gpt-oss-120b) la entrada cuesta casi 6 veces más. No incluye la capa gratuita diaria de neuronas.

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:04 -->

## Seguridad

- Autentica antes de `routeAgentRequest` y no dejes que el cliente elija el nombre de instancia de otro usuario: derívalo de la identidad.
- Las herramientas del agente, con permisos mínimos (solo lectura salvo que haga falta escribir).
- Trata lo que devuelven las herramientas y las webs como datos, no como instrucciones (inyección de prompts).
- Rate limiting por usuario en las llamadas al modelo: son las caras.
- Fija `limits.cpu_ms` y vigila el gasto de Workers AI.

## Código mínimo

```jsonc
// wrangler.jsonc
{
  "name": "asistente",
  "main": "src/index.ts",
  "compatibility_date": "2026-12-07",
  "compatibility_flags": ["nodejs_compat"],
  "ai": { "binding": "AI" },
  "durable_objects": { "bindings": [{ "name": "Asistente", "class_name": "Asistente" }] },
  "exports": { "Asistente": { "type": "durable-object", "storage": "sqlite" } },
  "routes": [{ "pattern": "app.example.com", "custom_domain": true }],
  "workers_dev": false
}
```

```ts
import { Agent, routeAgentRequest, callable } from "agents";

type Estado = { ultimaRespuesta: string | null };

export class Asistente extends Agent<Env, Estado> {
  initialState: Estado = { ultimaRespuesta: null };

  @callable()
  async preguntar(pregunta: string) {
    this.sql`CREATE TABLE IF NOT EXISTS historial (rol TEXT, texto TEXT, ts INTEGER)`;
    this.sql`INSERT INTO historial VALUES ('usuario', ${pregunta}, ${Date.now()})`;

    const r = await this.env.AI.run("@cf/zai-org/glm-4.7-flash", {
      messages: [
        { role: "system", content: "Eres un asistente breve y útil. Responde en español." },
        { role: "user", content: pregunta },
      ],
    });
    const texto = (r as { response?: string }).response ?? "";
    this.sql`INSERT INTO historial VALUES ('agente', ${texto}, ${Date.now()})`;
    this.setState({ ultimaRespuesta: texto });          // llega a la UI en tiempo real
    return texto;
  }
}

export default {
  async fetch(request, env): Promise<Response> {
    // Autentica aquí y comprueba que el nombre de instancia es el del usuario
    return (await routeAgentRequest(request, env)) ?? new Response("No encontrado", { status: 404 });
  },
} satisfies ExportedHandler<Env>;
```

```tsx
// Cliente React
import { useAgent } from "agents/react";

const agent = useAgent({ agent: "asistente", name: "usuario-123" });
const respuesta = await agent.stub.preguntar("¿Qué tengo pendiente hoy?");
```

Comprueba el formato de respuesta del modelo en su página del catálogo: varía entre modelos.

</details>

## Enlaces oficiales

- [Agents SDK](https://developers.cloudflare.com/agents/)
- [API de Agent](https://developers.cloudflare.com/agents/api-reference/agents-api/)
- [Workers AI: modelos](https://developers.cloudflare.com/workers-ai/models/)
- [Workers AI pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/)
- [AI Gateway](https://developers.cloudflare.com/ai-gateway/)
