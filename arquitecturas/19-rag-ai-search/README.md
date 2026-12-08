[Inicio](../../README.md) › [Arquitecturas](../README.md) › [IA](../README.md#ia) · [← 03](../03-sala-tiempo-real-durable-objects/) · [04 →](../04-agente-ia-agents-sdk/)

# 19. Asistente sobre tus documentos con AI Search

<img src="../../img/iconos/naranja/ai-search.svg" width="24" height="24" alt="AI Search" title="AI Search"> <img src="../../img/iconos/naranja/workers-ai.svg" width="24" height="24" alt="Workers AI" title="Workers AI"> <img src="../../img/iconos/naranja/ai-gateway.svg" width="24" height="24" alt="AI Gateway" title="AI Gateway">

> **En una frase:** Un buscador y asistente que responde con tus propios documentos (ayuda, contratos, base de conocimiento) y cita las fuentes, sin montar tú los embeddings, el índice vectorial ni la indexación.

![Diagrama de la arquitectura 19: Asistente sobre tus documentos con AI Search. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. Creas una instancia de AI Search y le das contenido: una web, un bucket R2, una D1 o subidas directas.
2. AI Search trocea, calcula embeddings, indexa y mantiene el índice al día.
3. El Worker busca los fragmentos relevantes y pide la respuesta al modelo con ese contexto.
4. Devuelve la respuesta con las fuentes, para que el usuario pueda comprobarla.

**Familia:** IA  
**Nivel:** intermedio  
**Piezas:** AI Search, Workers, Workers AI, AI Gateway (opcional), R2 o D1 como fuente  
**Framework recomendado:** [Hono](../../guias/frameworks.md#hono) o [Agents SDK](../../guias/frameworks.md#agents-sdk) si el asistente conversa  
**Precio orientativo:** de unos 15 $/mes (10 000 preguntas) a unos 2350 $/mes (2 M de preguntas)  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>


## Cómo funciona

1. **Indexación.** AI Search lee la fuente (rastrea tu web, sincroniza un bucket R2 o una consulta a D1, o recibe ficheros por la Items API), trocea, calcula embeddings y guarda el índice. Las instancias nuevas traen almacenamiento e índice propios.
2. **Búsqueda.** El Worker llama a `search()` con la pregunta; AI Search devuelve los fragmentos más relevantes con su fuente (búsqueda semántica, de texto o híbrida).
3. **Respuesta.** Con `chatCompletions()` AI Search busca y genera en una sola llamada con el modelo que indiques; o generas tú con Workers AI o con un modelo externo por AI Gateway.
4. **Citas.** La respuesta incluye los fragmentos usados; muéstralos al usuario.
5. **Varias bases.** Con el binding de espacio de nombres puedes buscar en varias instancias a la vez (por ejemplo, una por cliente).

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| Centro de ayuda, documentación interna, asistentes de soporte, búsqueda en tu web. | Necesitas control total del troceado, los embeddings y el índice: Workers AI + Vectorize + tu propio pipeline. |
| No quieres operar un pipeline de embeddings. | La «pregunta» es una consulta exacta sobre datos estructurados (pedidos, saldos): consulta la base de datos o dale al agente una herramienta ([04](../04-agente-ia-agents-sdk/)). |

## Cómo escala y sus límites

- **Instancias:** 5000 incluidas en Workers Paid (luego 0,10 $ por instancia al mes); hasta 1 M de ficheros por instancia (500 000 con búsqueda híbrida).
- **Ficheros:** hasta 10 MiB para PDF con OCR y texto; 4 MiB para PDF sin OCR y otros formatos.
- **Rastreo de webs:** hasta 100 000 páginas por rastreo; sin límite diario en Workers Paid.
- **Coste:** la parte que crece es la generación (tokens del modelo) y las consultas semánticas (0,75 $ por 1000 por encima de 1000 al mes). Las consultas de texto completo cuestan 0,10 $ por 1000.
- **Caché:** usa la caché de similitud de AI Search; **no** actives la caché de AI Gateway en el gateway que usa AI Search (la documentación lo desaconseja porque degrada los embeddings).

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | Almacenamiento propio de la instancia o R2 como fuente | D1 como fuente si el conocimiento está en tablas (fichas, FAQ en base de datos). |
| Base vectorial | La de AI Search | Vectorize si construyes tu propio pipeline (5000 M de dimensiones guardadas cuestan unos 2,50 $ al mes). |
| IA y modelos | Workers AI con un modelo pequeño (glm-4.7-flash, llama-3.1-8b) | Un modelo mayor de Workers AI si las respuestas fallan en razonamiento; un modelo externo por AI Gateway si lo exige la calidad. Ver la [guía de modelos](../../guias/elegir-modelos-de-ia.md). |

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| Turnstile | El chat público no queda abierto a bots que gastan tokens | Todos, sin coste |
| Rate limiting | Por usuario o IP en el endpoint de preguntas | Todos |
| Firewall for AI | Detecta *prompt injection* y datos personales en las preguntas | Ver [AI Security for Apps](https://developers.cloudflare.com/reference-architecture/architectures/ai-security-for-apps/) (comprobar disponibilidad por plan) |
| Guardrails y DLP de AI Gateway | Filtra contenido dañino y datos sensibles en preguntas y respuestas | Todos; DLP completo con Zero Trust |
| Permisos por documento | Filtra por metadatos (cliente, rol) en la búsqueda para no mezclar datos | Código propio |

## Precio: MVP, crecimiento y escala

<!-- costes:19 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Documentos | 500 / 10 000 / 100 000 (≈ 2000 tokens cada uno) |
| Preguntas/mes | 10 000 / 200 000 / 2 M |
| Respuesta | glm-4.7-flash, 3000 tokens de contexto y 300 de salida por pregunta |

| Escenario | Total al mes |
| --- | --- |
| MVP | **14,75 $** |
| Crecimiento | **225,50 $** |
| Escala | **2 351,10 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 0,03 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 10 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| AI Search: indexación | 1 M tokens | dentro de lo incluido (5 M tokens indexados) | 0,00 $ |
| AI Search: almacenamiento | 1 GB | dentro de lo incluido (10 GB-mes) | 0,00 $ |
| AI Search: consultas semánticas | 10 000 consultas | (10 − 1) × 0,75 $ / 1000 consultas semánticas | 6,75 $ |
| glm-4.7-flash: entrada | 30 M | 30 × 0,06 $ / M tokens de entrada | 1,80 $ |
| glm-4.7-flash: salida | 3 M | 3 × 0,40 $ / M tokens de salida | 1,20 $ |
| **Total** | | | **14,75 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 0,6 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 10 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| AI Search: indexación | 20 M tokens | (20 − 5) × 0,75 $ / M tokens indexados | 11,25 $ |
| AI Search: almacenamiento | 5 GB | dentro de lo incluido (10 GB-mes) | 0,00 $ |
| AI Search: consultas semánticas | 200 000 consultas | (200 − 1) × 0,75 $ / 1000 consultas semánticas | 149,25 $ |
| glm-4.7-flash: entrada | 600 M | 600 × 0,06 $ / M tokens de entrada | 36,00 $ |
| glm-4.7-flash: salida | 60 M | 60 × 0,40 $ / M tokens de salida | 24,00 $ |
| **Total** | | | **225,50 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 6 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 10 ms de CPU por petición | (60 − 30) × 0,02 $ / M ms de CPU | 0,60 $ |
| AI Search: indexación | 200 M tokens (reindexación incluida) | (200 − 5) × 0,75 $ / M tokens indexados | 146,25 $ |
| AI Search: almacenamiento | 50 GB | (50 − 10) × 2,00 $ / GB-mes | 80,00 $ |
| AI Search: consultas semánticas | 2 M consultas | (2 000 − 1) × 0,75 $ / 1000 consultas semánticas | 1 499,25 $ |
| glm-4.7-flash: entrada | 6000 M | 6 000 × 0,06 $ / M tokens de entrada | 360,00 $ |
| glm-4.7-flash: salida | 600 M | 600 × 0,40 $ / M tokens de salida | 240,00 $ |
| Plan Pro | Plan Pro | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **2 351,10 $** |

Los embeddings y el reranking de AI Search van incluidos en su precio; la generación se paga aparte (aquí, Workers AI).

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:19 -->

## Código mínimo

```ts
export default {
  async fetch(req, env): Promise<Response> {
    const { pregunta } = await req.json<{ pregunta: string }>();
    const base = env.AI_SEARCH.get("ayuda");
    const respuesta = await base.chatCompletions({
      messages: [{ role: "user", content: pregunta }],
      model: "@cf/zai-org/glm-4.7-flash",
      ai_search_options: { retrieval: { max_num_results: 5 } },
    });
    return Response.json(respuesta); // incluye los fragmentos usados como fuente
  },
} satisfies ExportedHandler<Env>;
```

```jsonc
// wrangler.jsonc (extracto)
"ai_search_namespaces": [{ "binding": "AI_SEARCH", "namespace": "default" }]
```

</details>

## Enlaces oficiales

- [AI Search](https://developers.cloudflare.com/ai-search/) y [precios y límites](https://developers.cloudflare.com/ai-search/platform/limits-pricing/)
- [AI Search: binding de Workers](https://developers.cloudflare.com/ai-search/api/search/workers-binding/)
- [AI Search con AI Gateway](https://developers.cloudflare.com/ai-search/configuration/models/ai-gateway/)
- [Reference Architecture: Retrieval Augmented Generation (RAG)](https://developers.cloudflare.com/reference-architecture/diagrams/ai/ai-rag/)
