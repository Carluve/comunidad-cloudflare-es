[Inicio](../../README.md) › [Arquitecturas](../README.md) › [Tiempo real](../README.md#tiempo-real) · [← 18](../18-analitica-logs/) · [19 →](../19-rag-ai-search/)

# 03. Chat y colaboración en tiempo real con Durable Objects

<img src="../../img/iconos/naranja/durable-objects.svg" width="24" height="24" alt="Durable Objects" title="Durable Objects"> <img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers">

> **En una frase:** Una sala donde varias personas comparten estado en tiempo real (chat, pizarra, juego). Cada sala es un Durable Object con su propia base de datos.

![Diagrama de la arquitectura 03: Chat y colaboración en tiempo real con Durable Objects. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Qué es y para qué sirve.** Un [Durable Object](../../CONCEPTOS.md#durable-object) es un objeto único en el mundo que atiende las peticiones de una en una: perfecto para que todos los de una sala vean lo mismo. Con WebSockets e hibernación, la sala solo cobra cuando hay mensajes, no mientras espera.

**Lo esencial**

1. El Worker envía a cada persona al Durable Object de su sala.
2. El Durable Object acepta los WebSockets y reenvía los mensajes.
3. Usa la API de hibernación: sin mensajes no se cobra duración.
4. Guarda el estado en la base de datos del propio objeto.

**Familia:** tiempo real  
**Nivel:** intermedio  
**Piezas:** Workers, Durable Objects (con SQLite, declarados con `exports`), API de hibernación de WebSockets  
**Framework recomendado:** [Hono](../../guias/frameworks.md#hono) para el Worker; la sala es un Durable Object  
**Precio orientativo:** de unos 5 $/mes (100 salas) a unos 780 $/mes (20 000 salas activas)  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, cuándo usarla, coste, límites, seguridad y código</summary>

> Chats, pizarras colaborativas, juegos multijugador, presencia o documentos compartidos: varias personas conectadas a la misma «sala» que comparte estado, con un Durable Object por sala.


```mermaid
sequenceDiagram
    participant A as Cliente A
    participant W as Worker
    participant S as DO sala 42
    participant B as Cliente B
    A->>W: Upgrade: websocket
    W->>S: stub.fetch(request)
    S-->>A: 101 Switching Protocols (acceptWebSocket)
    Note over S: Sin mensajes, el objeto hiberna y no factura duración
    A->>S: mensaje
    S->>S: guarda en SQLite
    S-->>B: difunde a los sockets de la sala
```

## Cómo funciona

1. El Worker recibe la petición de upgrade y la envía al Durable Object de la sala con `idFromName(sala)`: todas las personas de la misma sala llegan **al mismo objeto**, en una única ubicación.
2. El objeto acepta el WebSocket con `this.ctx.acceptWebSocket(ws)` (API de hibernación), no con `ws.accept()`.
3. Cuando llega un mensaje, se ejecuta `webSocketMessage()`; el objeto guarda lo necesario en su SQLite y lo difunde con `this.ctx.getWebSockets()`.
4. Si no hay mensajes, el objeto **hiberna**: las conexiones siguen abiertas, pero no se factura la duración. Con `setWebSocketAutoResponse` el ping/pong se responde sin despertar el objeto.
5. Para sobrevivir a la hibernación, el estado por conexión va en `ws.serializeAttachment()` y el estado de la sala en SQLite, no en variables.

## Cuándo usarla y cuándo no

**Úsala si…**

- Coordinación entre varios clientes con un único punto de verdad por sala, documento o partida.
- Muchas salas pequeñas o medianas (el patrón escala por número de salas).
- Cuando necesitas consistencia fuerte dentro de la sala sin montar Redis ni servidores de sockets.

**No la uses si… (y qué usar)**

- Una única sala con decenas de miles de personas escribiendo a la vez: un objeto es un único hilo (límite blando de unas 1000 peticiones/s). Divide en sub-salas o usa difusión jerárquica.
- Notificaciones unidireccionales a muchas personas sin estado compartido: plantéate Server-Sent Events desde un Worker o un servicio de pub/sub.
- Audio y vídeo en tiempo real: mira [Realtime](https://developers.cloudflare.com/realtime/).

## Cómo escala y sus límites

- Cada sala es un Durable Object: escalar es crear más salas, no más servidores.
- Una sola sala tiene un límite blando de unas 1000 peticiones por segundo: para eventos con miles de personas en la misma sala, reparte en subsalas y agrega.
- La hibernación de WebSockets hace que las salas inactivas no cobren duración.

- 10 GB de almacenamiento por objeto.
- Límite blando de unas 1000 peticiones por segundo por objeto.
- Mensaje WebSocket recibido de hasta 32 MiB.
- Cada mensaje reinicia el presupuesto de 30 s de CPU.

Ver [límites](../../buenas-practicas/limites.md#durable-objects).

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | SQLite del Durable Object (historial de la sala) | R2 para ficheros compartidos en la sala; KV para datos públicos de solo lectura. |
| Base de datos | SQLite del Durable Object | D1 para datos que cruzan salas (usuarios, facturación). |
| IA y modelos | Ninguno | Un agente en la sala ([04](../04-agente-ia-agents-sdk/)) o Workers AI para moderar mensajes. |

Guías: [almacenamiento y base de datos](../../guias/elegir-almacenamiento-y-base-de-datos.md) y [modelos de IA](../../guias/elegir-modelos-de-ia.md).

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| DDoS | Mitigación automática, también de WebSockets | Todos |
| Autenticación antes del *upgrade* | Valida el token antes de aceptar el WebSocket | Código propio |
| Rate limiting | Conexiones por IP y mensajes por usuario (en el objeto) | Todos |
| Turnstile | Al entrar en una sala pública | Todos, sin coste |
| WAF | Protege las rutas HTTP de la app | Completas desde Pro |

Más en [application security de punta a punta](../../guias/application-security.md).

## Precio: MVP, crecimiento y escala

<!-- costes:03 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Salas | 100 / 2000 / 20 000 salas activas |
| Mensajes | Entrantes por WebSocket, facturados 20:1 |
| Hibernación | Activada: el objeto no cobra duración mientras espera |

| Escenario | Total al mes |
| --- | --- |
| MVP | **5,15 $** |
| Crecimiento | **27,85 $** |
| Escala | **783,25 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 1 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 2 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| Durable Objects: peticiones | 20 M mensajes entrantes / 20 + conexiones | (2 − 1) × 0,15 $ / M peticiones | 0,15 $ |
| Durable Objects: duración | 200 000 GB-s | dentro de lo incluido (0,4 M GB-s) | 0,00 $ |
| Durable Objects: filas escritas | 5 M filas escritas | dentro de lo incluido (50 M filas escritas) | 0,00 $ |
| **Total** | | | **5,15 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 10 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 2 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| Durable Objects: peticiones | 400 M mensajes / 20 | (20 − 1) × 0,15 $ / M peticiones | 2,85 $ |
| Durable Objects: duración | 2 M GB-s | (2 − 0,4) × 12,50 $ / M GB-s | 20,00 $ |
| Durable Objects: filas escritas | 50 M filas | dentro de lo incluido (50 M filas escritas) | 0,00 $ |
| Durable Objects: almacenamiento | 2 GB | dentro de lo incluido (5 GB-mes) | 0,00 $ |
| **Total** | | | **27,85 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 100 M peticiones | (100 − 10) × 0,30 $ / M peticiones | 27,00 $ |
| CPU de Workers | 2 ms de CPU por petición | (200 − 30) × 0,02 $ / M ms de CPU | 3,40 $ |
| Durable Objects: peticiones | 4000 M mensajes / 20 | (200 − 1) × 0,15 $ / M peticiones | 29,85 $ |
| Durable Objects: duración | 20 M GB-s | (20 − 0,4) × 12,50 $ / M GB-s | 245,00 $ |
| Durable Objects: filas escritas | 500 M filas | (500 − 50) × 1,00 $ / M filas escritas | 450,00 $ |
| Durable Objects: almacenamiento | 20 GB | (20 − 5) × 0,20 $ / GB-mes | 3,00 $ |
| Plan Pro | Plan Pro | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **783,25 $** |

La duración depende de cuánto tiempo están despiertos los objetos: con hibernación baja mucho. Mide en staging antes de fiarte del supuesto.

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:03 -->

## Seguridad

- Autentica **antes** del upgrade, en el Worker (token en la query o cookie), y pasa la identidad al objeto en una cabecera interna.
- Valida cada mensaje entrante con un esquema y limita su tamaño.
- Si proteges con Access, hazlo **por hostname**: las políticas de Access a nivel de Worker no admiten WebSockets.
- Aplica rate limiting por usuario dentro del objeto (contador en memoria o en SQLite) para evitar que una persona sature la sala.

## Código mínimo

```jsonc
// wrangler.jsonc
{
  "name": "salas",
  "main": "src/index.ts",
  "compatibility_date": "2026-12-07",
  "durable_objects": { "bindings": [{ "name": "SALA", "class_name": "Sala" }] },
  "exports": { "Sala": { "type": "durable-object", "storage": "sqlite" } },
  "routes": [{ "pattern": "app.example.com", "custom_domain": true }],
  "workers_dev": false
}
```

```ts
import { DurableObject } from "cloudflare:workers";

export class Sala extends DurableObject<Env> {
  constructor(ctx: DurableObjectState, env: Env) {
    super(ctx, env);
    // El ping/pong se responde sin despertar al objeto
    this.ctx.setWebSocketAutoResponse(new WebSocketRequestResponsePair("ping", "pong"));
    this.ctx.storage.sql.exec(
      "CREATE TABLE IF NOT EXISTS mensajes (id INTEGER PRIMARY KEY, autor TEXT, texto TEXT, ts INTEGER)"
    );
  }

  async fetch(request: Request): Promise<Response> {
    const { 0: cliente, 1: servidor } = new WebSocketPair();
    this.ctx.acceptWebSocket(servidor);                 // API de hibernación
    servidor.serializeAttachment({ autor: request.headers.get("x-usuario") ?? "anónimo" });
    return new Response(null, { status: 101, webSocket: cliente });
  }

  async webSocketMessage(ws: WebSocket, msg: string | ArrayBuffer) {
    if (typeof msg !== "string" || msg.length > 2000) return;
    const { autor } = ws.deserializeAttachment() as { autor: string };
    this.ctx.storage.sql.exec("INSERT INTO mensajes (autor, texto, ts) VALUES (?, ?, ?)", autor, msg, Date.now());
    for (const otro of this.ctx.getWebSockets()) otro.send(JSON.stringify({ autor, texto: msg }));
  }

  async webSocketClose(ws: WebSocket, code: number) {
    ws.close(code, "adiós");
  }
}

export default {
  async fetch(request, env): Promise<Response> {
    const url = new URL(request.url);
    const m = url.pathname.match(/^\/sala\/([\w-]{1,64})$/);
    if (!m || request.headers.get("Upgrade") !== "websocket") return new Response("No encontrado", { status: 404 });
    const usuario = await autenticar(request, env);     // tu lógica: token, cookie de sesión...
    if (!usuario) return new Response("No autorizado", { status: 401 });
    const peticion = new Request(request);
    peticion.headers.set("x-usuario", usuario);         // sobrescribe lo que mande el cliente
    const stub = env.SALA.get(env.SALA.idFromName(m[1]));
    return stub.fetch(peticion);
  },
} satisfies ExportedHandler<Env>;

declare function autenticar(request: Request, env: Env): Promise<string | null>;
```

</details>

## Enlaces oficiales

- [Durable Objects](https://developers.cloudflare.com/durable-objects/)
- [WebSockets con hibernación](https://developers.cloudflare.com/durable-objects/best-practices/websockets/)
- [Durable Objects pricing (ejemplos)](https://developers.cloudflare.com/durable-objects/platform/pricing/)
- [Tutorial: chat en tiempo real](https://developers.cloudflare.com/workers/tutorials/deploy-a-realtime-chat-app/)
- [Durable Objects: límites](https://developers.cloudflare.com/durable-objects/platform/limits/)
- [Durable Object class exports](https://developers.cloudflare.com/durable-objects/reference/durable-objects-migrations/) (sustituye a `migrations` en Workers nuevos)
