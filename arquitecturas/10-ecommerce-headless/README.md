[Inicio](../../README.md) › [Arquitecturas](../README.md) › [Web y contenidos](../README.md#web-y-contenidos) · [← 09](../09-wordpress-apo/) · [02 →](../02-api-workers-d1/)

# 10. Tienda online headless

<img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers"> <img src="../../img/iconos/naranja/kv.svg" width="24" height="24" alt="KV" title="KV"> <img src="../../img/iconos/naranja/d1.svg" width="24" height="24" alt="D1" title="D1"> <img src="../../img/iconos/naranja/workflows.svg" width="24" height="24" alt="Workflows" title="Workflows">

> **En una frase:** El escaparate y la API de la tienda en Workers, el catálogo cerca del usuario y los pedidos procesados paso a paso sin perder ninguno, con el motor de comercio y la pasarela de pago que elijas.

![Diagrama de la arquitectura 10: Tienda online headless. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. El front (Astro, Next.js u otro) y la API corren en Workers.
2. El catálogo vive en D1 y se lee desde KV, que es barato y rápido en lectura.
3. El pago lo hace la pasarela; su webhook confirma el pedido ([11](../11-webhooks-colas/)).
4. Cada pedido es un Workflow: cobro, stock, factura y correo, con reintentos por paso.

**Familia:** web y contenidos  
**Nivel:** intermedio  
**Piezas:** Workers, Static Assets, KV, D1, R2, Images, Workflows, Queues, Turnstile  
**Framework recomendado:** [React Router](../../guias/frameworks.md#react-router) o [Next.js](../../guias/frameworks.md#nextjs), con [Workflows](../../guias/frameworks.md#workflows) para los pedidos  
**Precio orientativo:** de 25 $/mes (MVP con Pro) a unos 780 $/mes (500 M de peticiones), más Bot Management · *Enterprise* a medida  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>


## Cómo funciona

1. El Worker sirve las páginas y la API; los estáticos salen de Static Assets sin coste.
2. Las fichas de producto se leen de KV (copia del catálogo de D1 que un proceso actualiza al cambiar precios o stock).
3. El carrito se guarda en D1 por sesión (o en un Durable Object por carrito si necesitas reservar stock en tiempo real).
4. En el checkout, Turnstile valida que es una persona y el Worker crea la sesión de pago en la pasarela.
5. La pasarela avisa por webhook; el receptor verifica la firma, encola el evento y responde rápido.
6. Un Workflow por pedido ejecuta los pasos (confirmar pago, descontar stock, factura, correo) con reintentos independientes.

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| Quieres un front rápido y propio sobre un motor de comercio con API (o tu propio backend). | Te basta una tienda alojada llave en mano: ponle delante la zona con WAF y caché, sin Workers. |
| Tienes picos (rebajas, lanzamientos) y bots que acaparan stock. | Tu catálogo cambia cada segundo y necesitas lectura siempre al día: lee de D1 o de un Durable Object, no de KV. |

## Cómo escala y sus límites

- **Catálogo en KV:** lecturas ilimitadas en Workers Paid; los cambios tardan hasta unos **60 s** en verse en todas partes y solo admite **1 escritura por segundo en la misma clave**. Para precios que cambian a menudo, lee de D1.
- **Pedidos:** Workflows admite hasta **50 000 instancias concurrentes** por cuenta en Workers Paid y encola el resto; limita la concurrencia por Workflow si tu ERP no aguanta.
- **Base de datos:** D1 hasta 10 GB por base. Si el catálogo y los pedidos crecen más, reparte (pedidos por año o por país) o usa Postgres con Hyperdrive.
- **Imágenes:** 5000 transformaciones únicas incluidas al mes; luego se pagan por cada 1000.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | KV para lectura del catálogo, R2 para imágenes | Durable Object por producto si reservas stock con precisión. |
| Base de datos | D1 | Hyperdrive con Postgres o PlanetScale si ya tienes el comercio en Postgres o pasas de 10 GB. |
| IA y modelos | Ninguno | Workers AI para búsqueda semántica del catálogo (Vectorize o [19](../19-rag-ai-search/)) o descripciones; AI Gateway si usas un modelo externo. |
| Motor de comercio | Externo con API | Propio en D1 si el catálogo es pequeño y el flujo sencillo. |

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| DDoS | Aguanta picos de rebajas y ataques | Todos |
| WAF: reglas gestionadas | Inyecciones en búsqueda y formularios | Conjunto completo desde Pro |
| Bots | Contra acaparadores de stock y *credential stuffing* | Super Bot Fight Mode desde Pro; Bot Management · *Enterprise* |
| Turnstile | Checkout, registro y login | Todos, sin coste |
| Rate limiting | Login, cupones y búsqueda | Todos; Advanced Rate Limiting · *Enterprise* |
| Client-side security | Detecta scripts alterados en la página de pago (ataques tipo Magecart) | Monitor en todos; detección de maliciosos · *Enterprise* |

## Precio: MVP, crecimiento y escala

<!-- costes:10 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Peticiones/mes | 5 M / 50 M / 500 M (tienda y API) |
| CPU media | 8 ms |
| Catálogo | D1 con lecturas cacheadas en KV; imágenes con Images sobre R2 |
| Pedidos | 5000 / 50 000 / 500 000 al mes, cada uno con un Workflow de 6 pasos |

| Escenario | Total al mes |
| --- | --- |
| MVP | **25,20 $** |
| Crecimiento | **268,25 $** |
| Escala | **782,50 $ + a medida** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 5 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 8 ms de CPU por petición | (40 − 30) × 0,02 $ / M ms de CPU | 0,20 $ |
| KV: lecturas | 5 M lecturas de catálogo | dentro de lo incluido (10 M lecturas) | 0,00 $ |
| Images: transformaciones | 5000 transformaciones | dentro de lo incluido (5 000 transformaciones únicas) | 0,00 $ |
| Pasos de Workflows | 30 000 pasos | dentro de lo incluido (500 000 pasos) | 0,00 $ |
| Plan Pro | Plan Pro | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **25,20 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 50 M peticiones | (50 − 10) × 0,30 $ / M peticiones | 12,00 $ |
| CPU de Workers | 8 ms de CPU por petición | (400 − 30) × 0,02 $ / M ms de CPU | 7,40 $ |
| KV: lecturas | 50 M lecturas | (50 − 10) × 0,50 $ / M lecturas | 20,00 $ |
| KV: escrituras | 500 000 escrituras | dentro de lo incluido (1 M escrituras) | 0,00 $ |
| Images: transformaciones | 50 000 transformaciones | (50 − 5) × 0,50 $ / 1000 transformaciones únicas | 22,50 $ |
| Pasos de Workflows | 300 000 pasos | dentro de lo incluido (500 000 pasos) | 0,00 $ |
| R2: almacenamiento | 100 GB de imágenes | (100 − 10) × 0,015 $ / GB-mes | 1,35 $ |
| Plan Business | Plan Business | 200,00 $ / zona/mes (anual) | 200,00 $ |
| **Total** | | | **268,25 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 500 M peticiones | (500 − 10) × 0,30 $ / M peticiones | 147,00 $ |
| CPU de Workers | 8 ms de CPU por petición | (4 000 − 30) × 0,02 $ / M ms de CPU | 79,40 $ |
| KV: lecturas | 500 M lecturas | (500 − 10) × 0,50 $ / M lecturas | 245,00 $ |
| KV: escrituras | 5 M escrituras | (5 − 1) × 5,00 $ / M escrituras | 20,00 $ |
| Images: transformaciones | 500 000 transformaciones | (500 − 5) × 0,50 $ / 1000 transformaciones únicas | 247,50 $ |
| Pasos de Workflows | 3 M pasos | (30 − 5) × 0,80 $ / 100 000 pasos | 20,00 $ |
| R2: almacenamiento | 1 TB de imágenes | (1 000 − 10) × 0,015 $ / GB-mes | 14,85 $ |
| D1: almacenamiento | 10 GB | (10 − 5) × 0,75 $ / GB-mes | 3,75 $ |
| Plan Enterprise con Bot Management y Advanced Rate Limiting | | | a medida |
| **Total** | | | **782,50 $ + a medida** |

No incluye el motor de comercio ni la pasarela de pago si son de terceros.

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:10 -->

## Código mínimo

```ts
// Ficha de producto: KV primero, D1 si no está
export async function producto(env: Env, id: string) {
  const enCache = await env.CATALOGO.get(`p:${id}`, { type: "json", cacheTtl: 300 });
  if (enCache) return enCache;
  const fila = await env.DB.prepare("SELECT id, nombre, precio, stock FROM productos WHERE id = ?").bind(id).first();
  if (fila) await env.CATALOGO.put(`p:${id}`, JSON.stringify(fila), { expirationTtl: 3600 });
  return fila;
}
```

</details>

## Enlaces oficiales

- [Workers KV: cómo funciona](https://developers.cloudflare.com/kv/concepts/how-kv-works/)
- [Workflows: límites](https://developers.cloudflare.com/workflows/reference/limits/)
- [Images](https://developers.cloudflare.com/images/)
- [Turnstile](https://developers.cloudflare.com/turnstile/)
- [Reference Architecture: Bot management](https://developers.cloudflare.com/reference-architecture/diagrams/bots/bot-management/)
