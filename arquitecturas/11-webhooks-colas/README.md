[Inicio](../../README.md) › [Arquitecturas](../README.md) › [APIs y backend](../README.md#apis-y-backend) · [← 06](../06-api-publica-api-shield/) · [12 →](../12-cron-jobs-workflows/)

# 11. Webhooks y colas

<img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers"> <img src="../../img/iconos/naranja/queues.svg" width="24" height="24" alt="Queues" title="Queues"> <img src="../../img/iconos/naranja/d1.svg" width="24" height="24" alt="D1" title="D1">

> **En una frase:** Recibir webhooks de terceros (pagos, Git, mensajería) sin perder ninguno: el Worker verifica la firma, encola y responde en milisegundos; otro Worker procesa con reintentos.

![Diagrama de la arquitectura 11: Webhooks y colas. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. El receptor solo verifica la firma, encola y responde `202`.
2. El consumidor procesa por lotes y confirma cada mensaje.
3. Guarda el ID de cada evento para no procesarlo dos veces (idempotencia).
4. Configura una cola de mensajes fallidos y vigílala.

**Familia:** APIs y backend  
**Nivel:** básico  
**Piezas:** Workers, Queues, D1  
**Framework recomendado:** [Hono](../../guias/frameworks.md#hono) para el receptor y [Workflows](../../guias/frameworks.md#workflows) para lo largo  
**Precio orientativo:** de unos 6 $/mes (1 M de webhooks) a unos 280 $/mes (100 M)  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>

## Cómo funciona

1. El servicio externo llama a `hooks.example.com/proveedor`. La zona aplica WAF y rate limiting.
2. El receptor calcula la firma HMAC con el secreto del proveedor (guardado como *secret*) y la compara en tiempo constante. Si no cuadra, `401`.
3. Si cuadra, envía el cuerpo a la cola con `env.EVENTOS.send()` y responde `202`. El proveedor no espera al procesamiento.
4. El consumidor recibe lotes (10 por defecto, hasta 100), comprueba en D1 si el ID ya se procesó, hace el trabajo y llama a `msg.ack()`.
5. Si algo falla, `msg.retry()` con retraso. Tras `max_retries` (3 por defecto), el mensaje va a la cola de fallidos.
6. Para procesos largos o de varios pasos, el consumidor lanza un Workflow por evento ([12](../12-cron-jobs-workflows/)).

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| Recibes eventos de pagos, repositorios, CRM o mensajería. | El proveedor necesita la respuesta del procesamiento en la misma llamada: procesa síncrono en el receptor y mantenlo corto. |
| Quieres absorber picos sin tirar tu backend. | Necesitas orden estricto por cliente: una cola no garantiza orden; usa un Durable Object por cliente como secuenciador. |

## Cómo escala y sus límites

- El receptor escala solo; el consumidor escala por concurrencia según el atraso de la cola (ajusta `max_concurrency` si tu destino no aguanta).
- Límites de Queues: mensajes de hasta **128 KB**, hasta **100 reintentos**, lotes de hasta **100 mensajes** y **5000 mensajes por segundo** por cola. Si el cuerpo es mayor, guárdalo en R2 y encola solo la referencia.
- Sin cola de fallidos, los mensajes que agotan los reintentos se borran. Los que llegan a una cola de fallidos sin consumidor duran 4 días.
- Cada mensaje cuesta unas 3 operaciones (escritura, lectura y borrado); cada reintento suma una lectura.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | D1 para el registro de eventos procesados | KV con caducidad si solo necesitas deduplicar unos días y no consultas el histórico; R2 para cuerpos grandes. |
| Base de datos | D1 | Hyperdrive si el destino final es tu Postgres. |
| IA y modelos | Ninguno | Workers AI para clasificar o resumir eventos (tickets, correos) en el consumidor. |
| Cola o Workflow | Cola | Workflow si cada evento dispara varios pasos con esperas o aprobaciones. |

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| Firma HMAC en el Worker | Lo más importante: solo entra lo firmado por el proveedor | Código propio |
| WAF: custom rules | Solo `POST` a las rutas de webhooks; bloquea lo demás | Todos |
| Rate limiting | Frena inundaciones de peticiones sin firma | Todos |
| Listas de IP | Si el proveedor publica sus rangos, permite solo esos | Todos (número de listas según plan) |
| mTLS de API Shield | Si el emisor admite certificado de cliente | Todos (certificados emitidos por Cloudflare) |

## Precio: MVP, crecimiento y escala

<!-- costes:11 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Webhooks/mes | 1 M / 10 M / 100 M |
| CPU | 2 ms en el receptor y 10 ms en el consumidor |
| Idempotencia | Una fila escrita en D1 por evento |

| Escenario | Total al mes |
| --- | --- |
| MVP | **5,80 $** |
| Crecimiento | **21,40 $** |
| Escala | **278,75 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 2 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 6 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| Queues (3 operaciones por mensaje) | 1 M mensajes × 3 | (3 − 1) × 0,40 $ / M operaciones | 0,80 $ |
| D1: filas escritas | 1 M filas | dentro de lo incluido (50 M filas escritas) | 0,00 $ |
| **Total** | | | **5,80 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 20 M peticiones | (20 − 10) × 0,30 $ / M peticiones | 3,00 $ |
| CPU de Workers | 6 ms de CPU por petición | (120 − 30) × 0,02 $ / M ms de CPU | 1,80 $ |
| Queues (3 operaciones por mensaje) | 10 M × 3 | (30 − 1) × 0,40 $ / M operaciones | 11,60 $ |
| D1: filas escritas | 10 M filas | dentro de lo incluido (50 M filas escritas) | 0,00 $ |
| D1: almacenamiento | 2 GB | dentro de lo incluido (5 GB-mes) | 0,00 $ |
| **Total** | | | **21,40 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 200 M peticiones | (200 − 10) × 0,30 $ / M peticiones | 57,00 $ |
| CPU de Workers | 6 ms de CPU por petición | (1 200 − 30) × 0,02 $ / M ms de CPU | 23,40 $ |
| Queues (3 operaciones por mensaje) | 100 M × 3 | (300 − 1) × 0,40 $ / M operaciones | 119,60 $ |
| D1: filas escritas | 100 M filas | (100 − 50) × 1,00 $ / M filas escritas | 50,00 $ |
| D1: almacenamiento | 10 GB | (10 − 5) × 0,75 $ / GB-mes | 3,75 $ |
| Plan Pro | Plan Pro | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **278,75 $** |

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:11 -->

## Código mínimo

```ts
export default {
  async fetch(req, env): Promise<Response> {
    if (req.method !== "POST") return new Response(null, { status: 405 });
    const cuerpo = await req.text();
    const firma = req.headers.get("x-signature") ?? "";
    if (!(await firmaValida(cuerpo, firma, env.WEBHOOK_SECRET))) return new Response(null, { status: 401 });
    await env.EVENTOS.send(JSON.parse(cuerpo));
    return new Response(null, { status: 202 });
  },
  async queue(lote, env) {
    for (const msg of lote.messages) {
      const id = (msg.body as { id: string }).id;
      const r = await env.DB.prepare("INSERT OR IGNORE INTO eventos (id) VALUES (?)").bind(id).run();
      if (r.meta.changes === 0) { msg.ack(); continue; } // ya procesado
      try { await procesar(msg.body, env); msg.ack(); }
      catch { msg.retry({ delaySeconds: 60 }); }
    }
  },
} satisfies ExportedHandler<Env>;

async function firmaValida(cuerpo: string, firma: string, secreto: string) {
  const clave = await crypto.subtle.importKey("raw", new TextEncoder().encode(secreto), { name: "HMAC", hash: "SHA-256" }, false, ["verify"]);
  const bytes = Uint8Array.from(firma.match(/../g) ?? [], (h) => parseInt(h, 16));
  return crypto.subtle.verify("HMAC", clave, bytes, new TextEncoder().encode(cuerpo)); // comparación en tiempo constante
}
```

```jsonc
// wrangler.jsonc (extracto)
"queues": {
  "producers": [{ "binding": "EVENTOS", "queue": "webhooks" }],
  "consumers": [{ "queue": "webhooks", "max_batch_size": 25, "max_retries": 5, "dead_letter_queue": "webhooks-fallidos" }]
}
```

</details>

## Enlaces oficiales

- [Queues: límites](https://developers.cloudflare.com/queues/platform/limits/)
- [Queues: lotes y reintentos](https://developers.cloudflare.com/queues/configuration/batching-retries/)
- [Queues: colas de mensajes fallidos](https://developers.cloudflare.com/queues/configuration/dead-letter-queues/)
- [Workflows: lanzar desde un webhook](https://developers.cloudflare.com/workflows/examples/trigger-from-webhook/)
- [Reference Architecture: Event notifications for storage](https://developers.cloudflare.com/reference-architecture/diagrams/storage/event-notifications-for-storage/)
