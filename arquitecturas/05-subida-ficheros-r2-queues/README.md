[Inicio](../../README.md) › [Arquitecturas](../README.md) › [Datos y almacenamiento](../README.md#datos-y-almacenamiento) · [← 16](../16-backend-app-movil/) · [17 →](../17-imagenes-video/)

# 05. Subida de ficheros con R2 y Queues

<img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers"> <img src="../../img/iconos/naranja/r2.svg" width="24" height="24" alt="R2" title="R2"> <img src="../../img/iconos/naranja/queues.svg" width="24" height="24" alt="Queues" title="Queues"> <img src="../../img/iconos/naranja/d1.svg" width="24" height="24" alt="D1" title="D1">

> **En una frase:** Los usuarios suben ficheros directamente a R2 y una cola los procesa después, sin bloquear a nadie.

![Diagrama de la arquitectura 05: Subida de ficheros con R2 y Queues. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Qué es y para qué sirve.** El navegador sube el fichero directamente a [R2](../../CONCEPTOS.md#r2) con una URL firmada, sin pasar por tu código; R2 avisa a una cola ([Queues](../../CONCEPTOS.md#queues)) y un Worker lo procesa después (miniaturas, antivirus, metadatos). Así nadie espera y no pagas salida de datos.

**Lo esencial**

1. El Worker da una URL firmada; el fichero no pasa por el Worker.
2. R2 avisa a una cola cuando llega un fichero.
3. Un Worker consumidor lo procesa y guarda los datos en D1.
4. Los fallos repetidos van a una cola de errores para revisarlos.

**Familia:** datos y almacenamiento  
**Nivel:** intermedio  
**Piezas:** Workers, R2, notificaciones de eventos de R2, Queues, D1  
**Framework recomendado:** [Hono](../../guias/frameworks.md#hono)  
**Precio orientativo:** de unos 6 $/mes (100 GB) a unos 350 $/mes (20 TB)  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, cuándo usarla, coste, límites, seguridad y código</summary>

> Usuarios que suben fotos, documentos o vídeos: el fichero va directo del navegador a R2 con una URL prefirmada, y el procesado (miniaturas, antivirus, extracción de texto, metadatos) ocurre después, en segundo plano, con una cola.


## Cómo funciona

1. El cliente pide permiso para subir (`POST /subidas` con nombre, tipo y tamaño). El Worker autentica, valida tipo y tamaño y crea un registro «pendiente» en D1.
2. El Worker firma una URL de `PUT` válida unos minutos para una clave concreta (`usuarios/123/uuid.jpg`), con `aws4fetch` y la API compatible con S3 de R2.
3. El navegador sube el fichero **directamente a R2**: el Worker no toca los bytes, así que no hay problemas de memoria ni de tamaño de petición.
4. R2 emite un evento `object-create` a una cola (regla de notificación del bucket, con filtro de prefijo o sufijo si quieres).
5. Un Worker consumidor recibe los eventos en lotes.
6. Procesa cada fichero (miniatura, validación real del tipo, etc.).
7. Marca el registro como «listo» en D1. Si un mensaje falla repetidamente, acaba en la *dead letter queue* para revisarlo.

Sigue el mismo patrón que la arquitectura de referencia oficial de Cloudflare sobre contenido subido por usuarios («Storing user generated content»).

## Cuándo usarla y cuándo no

**Úsala si…**

- Subida de ficheros de usuarios de cualquier tamaño (R2 admite multipart).
- Cuando el procesado es lento o puede fallar y no quieres que el usuario espere.
- Cuando el coste de salida importa: R2 no cobra la descarga a Internet.

**No la uses si… (y qué usar)**

- Ficheros pequeños (unos KB) donde basta subirlos por el Worker y procesarlos en la misma petición.
- Vídeo que necesitas transcodificar y servir en streaming: mira [Stream](https://developers.cloudflare.com/stream/).
- Imágenes que solo necesitas redimensionar al servirlas: mira [Images](https://developers.cloudflare.com/images/).

## Cómo escala y sus límites

- Las subidas van directas a R2 con URL firmada: el Worker no toca los bytes.
- La cola absorbe picos de subidas; el consumidor escala por concurrencia.
- R2 no cobra la salida: el coste crece con lo guardado y las operaciones, no con las descargas.

- Mensajes de cola de hasta 128 KB (el evento de R2 lleva la clave, no el fichero).
- Hasta 100 reglas de notificación por bucket.
- Entrega **al menos una vez**: el consumidor tiene que ser idempotente.

Ver [límites](../../buenas-practicas/limites.md).

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | R2 Standard | R2 Infrequent Access para archivos que casi no se leen (más barato guardar, más caro leer). |
| Base de datos | D1 para metadatos | Hyperdrive si los metadatos viven en tu Postgres. |
| IA y modelos | Ninguno | Workers AI en el consumidor para moderar, extraer texto o resumir; AI Search si los ficheros son documentos a consultar ([19](../19-rag-ai-search/)). |

Guías: [almacenamiento y base de datos](../../guias/elegir-almacenamiento-y-base-de-datos.md) y [modelos de IA](../../guias/elegir-modelos-de-ia.md).

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| URLs firmadas | Caducidad corta y tamaño o tipo acotados | Todos |
| Rate limiting | Creación de URLs de subida por usuario | Todos |
| WAF | Protege la API que firma | Completas desde Pro |
| Moderación | Revisa antes de publicar | Código propio + Workers AI |

Más en [application security de punta a punta](../../guias/application-security.md).

## Precio: MVP, crecimiento y escala

<!-- costes:05 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Ficheros | 10 000 / 200 000 / 2 M subidas al mes |
| Almacenamiento | 100 GB / 2 TB / 20 TB en R2 Standard |
| Descargas | 10 / 10 / 10 por fichero subido; la salida de R2 no se cobra |

| Escenario | Total al mes |
| --- | --- |
| MVP | **6,35 $** |
| Crecimiento | **34,85 $** |
| Escala | **348,35 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 0,1 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 5 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| R2: almacenamiento | 100 GB | (100 − 10) × 0,015 $ / GB-mes | 1,35 $ |
| R2: escrituras (clase A) | subidas y metadatos | dentro de lo incluido (1 M operaciones clase A) | 0,00 $ |
| R2: lecturas (clase B) | 100 000 lecturas | dentro de lo incluido (10 M operaciones clase B) | 0,00 $ |
| Queues (3 operaciones por mensaje) | 10 000 mensajes × 3 | dentro de lo incluido (1 M operaciones) | 0,00 $ |
| **Total** | | | **6,35 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 2 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 5 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| R2: almacenamiento | 2 TB | (2 000 − 10) × 0,015 $ / GB-mes | 29,85 $ |
| R2: escrituras (clase A) | 400 000 escrituras | dentro de lo incluido (1 M operaciones clase A) | 0,00 $ |
| R2: lecturas (clase B) | 2 M lecturas | dentro de lo incluido (10 M operaciones clase B) | 0,00 $ |
| Queues (3 operaciones por mensaje) | 200 000 mensajes × 3 | dentro de lo incluido (1 M operaciones) | 0,00 $ |
| D1: filas escritas | metadatos | dentro de lo incluido (50 M filas escritas) | 0,00 $ |
| **Total** | | | **34,85 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 20 M peticiones | (20 − 10) × 0,30 $ / M peticiones | 3,00 $ |
| CPU de Workers | 5 ms de CPU por petición | (100 − 30) × 0,02 $ / M ms de CPU | 1,40 $ |
| R2: almacenamiento | 20 TB | (20 000 − 10) × 0,015 $ / GB-mes | 299,85 $ |
| R2: escrituras (clase A) | 4 M escrituras | (4 − 1) × 4,50 $ / M operaciones clase A | 13,50 $ |
| R2: lecturas (clase B) | 20 M lecturas | (20 − 10) × 0,36 $ / M operaciones clase B | 3,60 $ |
| Queues (3 operaciones por mensaje) | 2 M mensajes × 3 | (6 − 1) × 0,40 $ / M operaciones | 2,00 $ |
| D1: filas escritas | metadatos | dentro de lo incluido (50 M filas escritas) | 0,00 $ |
| Plan Pro | Plan Pro | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **348,35 $** |

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:05 -->

## Seguridad

- Firma URLs de **poca duración** (minutos) y para **una clave concreta** generada por el servidor, nunca elegida por el cliente.
- Valida el tipo real del fichero en el consumidor (no te fíes de la extensión ni del `Content-Type`).
- Bucket **privado**; sirve las descargas a través del Worker o con URLs prefirmadas de lectura.
- Las credenciales S3 de R2, como secretos (`wrangler secret put`), con permiso solo sobre ese bucket.
- Consumidor idempotente: comprueba en D1 si la clave ya está procesada ([checklist, punto 10](../../buenas-practicas/worker-en-produccion.md#10-crons-y-colas-idempotentes)).
- Configura CORS del bucket solo para tu origen.

## Código mínimo

```jsonc
// wrangler.jsonc
{
  "name": "subidas",
  "main": "src/index.ts",
  "compatibility_date": "2026-12-07",
  "r2_buckets": [{ "binding": "SUBIDAS", "bucket_name": "subidas-prod" }],
  "d1_databases": [{ "binding": "DB", "database_name": "subidas-prod", "database_id": "<DATABASE_ID>" }],
  "queues": {
    "consumers": [{
      "queue": "procesar-subidas",
      "max_batch_size": 10,
      "max_retries": 5,
      "dead_letter_queue": "procesar-subidas-dlq"
    }]
  },
  "vars": { "R2_ACCOUNT_HOST": "<ACCOUNT_ID>.r2.cloudflarestorage.com", "BUCKET": "subidas-prod" },
  "secrets": { "required": ["R2_ACCESS_KEY_ID", "R2_SECRET_ACCESS_KEY"] },
  "routes": [{ "pattern": "api.example.com", "custom_domain": true }],
  "workers_dev": false
}
```

```bash
# Notificación de eventos del bucket a la cola
npx wrangler r2 bucket notification create subidas-prod --event-type object-create --queue procesar-subidas
```

```ts
import { AwsClient } from "aws4fetch";

export default {
  // 1-2. Pedir una URL de subida
  async fetch(request, env): Promise<Response> {
    if (request.method !== "POST" || new URL(request.url).pathname !== "/subidas") {
      return new Response("No encontrado", { status: 404 });
    }
    // Autentica y valida tipo y tamaño aquí
    const clave = `usuarios/123/${crypto.randomUUID()}`;
    await env.DB.prepare("INSERT INTO ficheros (clave, estado) VALUES (?, 'pendiente')").bind(clave).run();

    const r2 = new AwsClient({ accessKeyId: env.R2_ACCESS_KEY_ID, secretAccessKey: env.R2_SECRET_ACCESS_KEY });
    const url = new URL(`https://${env.R2_ACCOUNT_HOST}/${env.BUCKET}/${clave}`);
    url.searchParams.set("X-Amz-Expires", "300");     // 5 minutos
    const firmada = await r2.sign(new Request(url, { method: "PUT" }), { aws: { signQuery: true } });
    return Response.json({ clave, url: firmada.url });
  },

  // 5-7. Procesar los eventos de R2
  async queue(lote, env): Promise<void> {
    for (const msg of lote.messages) {
      const clave = (msg.body as { object: { key: string } }).object.key;
      const hecho = await env.DB.prepare(
        "UPDATE ficheros SET estado = 'listo' WHERE clave = ? AND estado = 'pendiente'"
      ).bind(clave).run();
      if (hecho.meta.changes === 0) { msg.ack(); continue; }   // ya procesado: idempotente
      // ... leer con env.SUBIDAS.get(clave) y procesar
      msg.ack();
    }
  },
} satisfies ExportedHandler<Env>;
```

El ejemplo marca «listo» antes de procesar para ser breve. En producción, usa un estado intermedio («procesando») y márcalo «listo» al terminar, para que un fallo a mitad se reintente.

</details>

## Enlaces oficiales

- [Reference Architecture: Storing user generated content](https://developers.cloudflare.com/reference-architecture/diagrams/storage/storing-user-generated-content/)
- [R2: URLs prefirmadas](https://developers.cloudflare.com/r2/api/s3/presigned-urls/)
- [R2: notificaciones de eventos](https://developers.cloudflare.com/r2/buckets/event-notifications/)
- [Queues](https://developers.cloudflare.com/queues/)
- [Queues: dead letter queues](https://developers.cloudflare.com/queues/configuration/dead-letter-queues/)
