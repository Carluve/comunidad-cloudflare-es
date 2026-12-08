[Inicio](../../README.md) › [Arquitecturas](../README.md) › [Datos y almacenamiento](../README.md#datos-y-almacenamiento) · [← 05](../05-subida-ficheros-r2-queues/) · [18 →](../18-analitica-logs/)

# 17. Imágenes y vídeo

<img src="../../img/iconos/naranja/r2.svg" width="24" height="24" alt="R2" title="R2"> <img src="../../img/iconos/naranja/images.svg" width="24" height="24" alt="Images" title="Images"> <img src="../../img/iconos/naranja/stream.svg" width="24" height="24" alt="Stream" title="Stream">

> **En una frase:** Guardar los originales una vez y servir cada imagen al tamaño y formato justos para cada pantalla, y el vídeo con streaming adaptativo, sin pagar por la salida de datos.

![Diagrama de la arquitectura 17: Imágenes y vídeo. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. Los originales de las imágenes van a R2; Images genera las variantes al vuelo y se cachean.
2. El vídeo sube directo a Stream, que codifica y sirve en streaming adaptativo.
3. Las subidas no pasan por tu Worker: URLs firmadas de subida directa.
4. Lo que pagas es lo que se ve: transformaciones únicas y minutos de vídeo vistos.

**Familia:** datos y almacenamiento  
**Nivel:** intermedio  
**Piezas:** R2, Images, Stream, Workers, Queues, Workers AI (moderación, opcional)  
**Framework recomendado:** [Hono](../../guias/frameworks.md#hono)  
**Precio orientativo:** de unos 33 $/mes (MVP con vídeo) a unos 6900 $/mes (5 M de minutos vistos); sin vídeo, desde 5 $/mes  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>

## Cómo funciona

1. **Imágenes.** La app pide al Worker una URL firmada y sube el original a R2 ([05](../05-subida-ficheros-r2-queues/)). Un evento de R2 encola el procesado (moderación, metadatos en D1).
2. Las páginas piden la imagen con parámetros de tamaño y formato (`/cdn-cgi/image/width=640,format=auto/...` o el binding de Images desde un Worker). Images transforma el original de R2 y la caché guarda el resultado.
3. **Vídeo.** El Worker pide a Stream una URL de subida directa y la app sube el fichero. Stream lo codifica (la entrada y la codificación no se cobran) y avisa por webhook cuando está listo.
4. El reproductor usa HLS o DASH con calidad adaptativa; para contenido privado, tokens firmados con caducidad.
5. **Directo.** Stream acepta RTMP, SRT y WebRTC; la grabación de un directo cuenta como minutos guardados.

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| Marketplaces, redes sociales, portales con fotos de usuarios, cursos en vídeo. | Solo tienes unas pocas imágenes fijas de la web: optimízalas al compilar y sírvelas como Static Assets. |
| Quieres pagar por imagen vista y no por servidores de transcodificación. | Necesitas edición de vídeo compleja (cortes, efectos, subtítulos quemados): Containers con ffmpeg y R2. |
| Directos con grabación. | Videollamadas en grupo con baja latencia: Realtime (SFU). |

## Cómo escala y sus límites

- **R2:** sin coste de salida; objetos de hasta 5 TiB y subidas simples de hasta 5 GiB (multiparte para más).
- **Images:** 5000 transformaciones únicas incluidas al mes; una transformación única es una combinación de imagen y parámetros en el mes, así que conviene limitar los tamaños permitidos a unos pocos (por ejemplo 320, 640, 1280).
- **Stream:** el almacenamiento es prepago por bloques de 1000 minutos; la entrega se cobra por minuto visto e incluye el ancho de banda. Un directo sin espectadores no cobra entrega.
- **Moderación:** Workers AI en el consumidor de la cola; mide el coste por imagen con el modelo que elijas.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento de imágenes | Originales en R2 + transformaciones de Images | Guardar en Images (5 $ por 100 000 imágenes al mes) si quieres variantes con nombre y URLs firmadas sin gestionar R2. |
| Almacenamiento de vídeo | Stream | R2 + reproductor propio si son descargas de fichero, no streaming. |
| Base de datos | D1 para metadatos (autor, estado, moderación) | Hyperdrive si los metadatos viven en tu Postgres. |
| IA y modelos | Workers AI para moderación y textos alternativos | Whisper para subtítulos (0,0005 $ por minuto de audio); modelo externo vía AI Gateway si necesitas más precisión. |

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| URLs firmadas de R2 y tokens de Stream | Solo sube y ve quien tiene permiso, con caducidad | Todos |
| Hotlink Protection | Evita que otras webs incrusten tus imágenes | Todos |
| Rate limiting | Limita la creación de URLs de subida por usuario | Todos |
| WAF | Protege la API de subida | Conjunto completo desde Pro |
| Moderación | Bloquea contenido no permitido antes de publicarlo | Código propio + Workers AI |

## Precio: MVP, crecimiento y escala

<!-- costes:17 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Imágenes | Originales en R2: 50 GB / 1 TB / 10 TB; transformaciones únicas 10 000 / 200 000 / 2 M |
| Vídeo | Stream: 1000 / 10 000 / 100 000 minutos guardados; 20 000 / 500 000 / 5 M minutos vistos |

| Escenario | Total al mes |
| --- | --- |
| MVP | **33,10 $** |
| Crecimiento | **687,75 $** |
| Escala | **6 929,25 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 1 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 5 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| R2: almacenamiento | 50 GB | (50 − 10) × 0,015 $ / GB-mes | 0,60 $ |
| Images: transformaciones | 10 000 | (10 − 5) × 0,50 $ / 1000 transformaciones únicas | 2,50 $ |
| Stream: minutos guardados | 1000 min | 1 × 5,00 $ / 1000 minutos guardados | 5,00 $ |
| Stream: minutos servidos | 20 000 min | 20 × 1,00 $ / 1000 minutos servidos | 20,00 $ |
| **Total** | | | **33,10 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 10 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 5 ms de CPU por petición | (50 − 30) × 0,02 $ / M ms de CPU | 0,40 $ |
| R2: almacenamiento | 1 TB | (1 000 − 10) × 0,015 $ / GB-mes | 14,85 $ |
| R2: escrituras (clase A) | escrituras | dentro de lo incluido (1 M operaciones clase A) | 0,00 $ |
| Images: transformaciones | 200 000 | (200 − 5) × 0,50 $ / 1000 transformaciones únicas | 97,50 $ |
| Stream: minutos guardados | 10 000 min | 10 × 5,00 $ / 1000 minutos guardados | 50,00 $ |
| Stream: minutos servidos | 500 000 min | 500 × 1,00 $ / 1000 minutos servidos | 500,00 $ |
| Plan Pro | Plan Pro | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **687,75 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 100 M peticiones | (100 − 10) × 0,30 $ / M peticiones | 27,00 $ |
| CPU de Workers | 5 ms de CPU por petición | (500 − 30) × 0,02 $ / M ms de CPU | 9,40 $ |
| R2: almacenamiento | 10 TB | (10 000 − 10) × 0,015 $ / GB-mes | 149,85 $ |
| R2: escrituras (clase A) | escrituras | (10 − 1) × 4,50 $ / M operaciones clase A | 40,50 $ |
| Images: transformaciones | 2 M | (2 000 − 5) × 0,50 $ / 1000 transformaciones únicas | 997,50 $ |
| Stream: minutos guardados | 100 000 min | 100 × 5,00 $ / 1000 minutos guardados | 500,00 $ |
| Stream: minutos servidos | 5 M min | 5 000 × 1,00 $ / 1000 minutos servidos | 5 000,00 $ |
| Plan Business | Plan Business | 200,00 $ / zona/mes (anual) | 200,00 $ |
| **Total** | | | **6 929,25 $** |

Moderación con Workers AI no incluida. El vídeo es la parte cara: lo que pagas son minutos vistos.

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:17 -->

## Código mínimo

```ts
// Servir una variante de una imagen guardada en R2 con el binding de Images
export default {
  async fetch(req, env): Promise<Response> {
    const url = new URL(req.url);
    const ancho = Number(url.searchParams.get("w") ?? 640);
    if (![320, 640, 1280].includes(ancho)) return new Response("Tamaño no permitido", { status: 400 });
    const original = await env.FOTOS.get(url.pathname.slice(1));
    if (!original) return new Response(null, { status: 404 });
    const res = await env.IMAGES.input(original.body).transform({ width: ancho }).output({ format: "image/avif" });
    return res.response();
  },
} satisfies ExportedHandler<Env>;
```

</details>

## Enlaces oficiales

- [Images](https://developers.cloudflare.com/images/) y [precios](https://developers.cloudflare.com/images/pricing/)
- [Stream](https://developers.cloudflare.com/stream/) y [precios](https://developers.cloudflare.com/stream/pricing/)
- [Reference Architecture: Optimizing image delivery with image resizing and R2](https://developers.cloudflare.com/reference-architecture/diagrams/content-delivery/optimizing-image-delivery-with-cloudflare-image-resizing-and-r2/)
- [Reference Architecture: Storing user generated content](https://developers.cloudflare.com/reference-architecture/diagrams/storage/storing-user-generated-content/)
- [Reference Architecture: Automatic captioning for video uploads](https://developers.cloudflare.com/reference-architecture/diagrams/ai/ai-video-caption/)
