[Inicio](../../README.md) › [Arquitecturas](../README.md) › [SaaS](../README.md#saas) · [← 15](../15-workers-for-platforms/) · [05 →](../05-subida-ficheros-r2-queues/)

# 16. Backend de app móvil

<img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers"> <img src="../../img/iconos/naranja/d1.svg" width="24" height="24" alt="D1" title="D1"> <img src="../../img/iconos/naranja/kv.svg" width="24" height="24" alt="KV" title="KV"> <img src="../../img/iconos/naranja/r2.svg" width="24" height="24" alt="R2" title="R2"> <img src="../../img/iconos/naranja/queues.svg" width="24" height="24" alt="Queues" title="Queues">

> **En una frase:** La API, los datos, las fotos y la configuración remota de una app iOS o Android, cerca del usuario y sin servidores que escalar en un pico.

![Diagrama de la arquitectura 16: Backend de app móvil. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. La app habla con una API versionada (`/v1/...`) en un dominio tuyo.
2. El Worker valida el token de sesión en cada petición.
3. Las fotos suben directas a R2 con URL firmada, sin pasar por el Worker.
4. La configuración remota y los *feature flags* se leen de KV.
5. Las notificaciones push salen de una cola, no de la petición del usuario.

**Familia:** SaaS  
**Nivel:** intermedio  
**Piezas:** Workers, D1, KV, R2, Queues, Rate Limiting  
**Framework recomendado:** [Hono](../../guias/frameworks.md#hono)  
**Precio orientativo:** de unos 5 $/mes (20 000 usuarios activos) a unos 1600 $/mes (2 M), más JWT Validation y Bot Management · *Enterprise* a medida  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>

## Cómo funciona

1. La app inicia sesión contra tu proveedor de identidad (o tu propio login) y recibe un token firmado.
2. Cada llamada a `api.example.com/v1/...` lleva el token; el Worker lo verifica con la clave pública del proveedor y aplica límites con el binding de Rate Limiting.
3. Datos de usuario en D1; configuración remota (versión mínima, flags, textos) en KV, que se lee rapidísimo y cambia pocas veces.
4. Para subir una foto, el Worker devuelve una URL firmada de R2 y la app sube directa ([05](../05-subida-ficheros-r2-queues/)).
5. Los eventos que generan notificación van a una cola; el consumidor llama al servicio de push de Apple o Google.

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| App de consumo con picos (campañas, notificaciones masivas). | Necesitas sincronización sin conexión y en tiempo real entre dispositivos: añade un Durable Object por usuario o por documento ([03](../03-sala-tiempo-real-durable-objects/)). |
| Quieres una API pequeña y rápida en todo el mundo sin regiones que elegir. | Ya tienes el backend en otra parte: pon delante solo la zona con WAF y API Shield ([06](../06-api-publica-api-shield/)). |

## Cómo escala y sus límites

- **API:** el Worker escala solo; lo que hay que diseñar es la base de datos.
- **D1:** 10 GB por base. Con millones de usuarios, reparte (por región o por rango de usuarios) o pasa a Postgres con Hyperdrive.
- **KV:** perfecto para la configuración remota (lecturas ilimitadas en Paid); un cambio tarda hasta unos 60 s en llegar a todas partes.
- **Versiones antiguas de la app:** mantén `/v1` mientras haya usuarios; mide el uso por versión con Workers Analytics Engine.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | KV para configuración, R2 para fotos | Images si sirves las fotos redimensionadas a muchos tamaños ([17](../17-imagenes-video/)). |
| Base de datos | D1 | Hyperdrive con Postgres o PlanetScale si necesitas una base central grande y consultas entre usuarios. |
| IA y modelos | Ninguno | Workers AI para moderar fotos o resumir; AI Gateway si llamas a un modelo externo desde la API (nunca desde la app con la clave dentro). |
| Autenticación | Proveedor externo con JWT | Tu propio login con sesiones en D1 si es una app sencilla. |

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| Verificar el token en el Worker | Nadie sin sesión toca la API | Código propio |
| Rate limiting | Por IP en la zona y por usuario con el binding de Workers | Todos |
| WAF | Ataques comunes contra la API | Conjunto completo desde Pro |
| API Shield | Inventario de endpoints y validación de esquema | Endpoint Management en todos; JWT Validation · *Enterprise* |
| Bots | Bot Fight Mode y Super Bot Fight Mode pueden desafiar el tráfico de la app, que no resuelve desafíos de navegador: exceptúa la API o no los actives | Bot Management, con reglas por puntuación y por huella JA3/JA4 de tu app · *Enterprise* |
| mTLS | Certificado de cliente en la app si controlas los dispositivos (flotas, apps corporativas) | Todos, con la CA gestionada por Cloudflare (100 certificados activos por zona); CA propia · *Enterprise* |

## Precio: MVP, crecimiento y escala

<!-- costes:16 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Usuarios activos/mes | 20 000 / 200 000 / 2 M |
| Peticiones/mes | 10 M / 100 M / 1000 M |
| CPU media | 4 ms |
| Datos | D1 para perfiles; KV para configuración remota; R2 para fotos |

| Escenario | Total al mes |
| --- | --- |
| MVP | **5,35 $** |
| Crecimiento | **111,75 $** |
| Escala | **1 626,25 $ + a medida** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 10 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 4 ms de CPU por petición | (40 − 30) × 0,02 $ / M ms de CPU | 0,20 $ |
| KV: lecturas | 10 M lecturas de configuración | dentro de lo incluido (10 M lecturas) | 0,00 $ |
| R2: almacenamiento | 20 GB | (20 − 10) × 0,015 $ / GB-mes | 0,15 $ |
| **Total** | | | **5,35 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 100 M peticiones | (100 − 10) × 0,30 $ / M peticiones | 27,00 $ |
| CPU de Workers | 4 ms de CPU por petición | (400 − 30) × 0,02 $ / M ms de CPU | 7,40 $ |
| KV: lecturas | 100 M | (100 − 10) × 0,50 $ / M lecturas | 45,00 $ |
| D1: filas leídas | 5000 M filas | dentro de lo incluido (25 000 M filas leídas) | 0,00 $ |
| D1: filas escritas | 50 M filas | dentro de lo incluido (50 M filas escritas) | 0,00 $ |
| R2: almacenamiento | 500 GB | (500 − 10) × 0,015 $ / GB-mes | 7,35 $ |
| Plan Pro | Plan Pro | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **111,75 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 1 000 M peticiones | (1 000 − 10) × 0,30 $ / M peticiones | 297,00 $ |
| CPU de Workers | 4 ms de CPU por petición | (4 000 − 30) × 0,02 $ / M ms de CPU | 79,40 $ |
| KV: lecturas | 1000 M | (1 000 − 10) × 0,50 $ / M lecturas | 495,00 $ |
| D1: filas leídas | 50 000 M filas | (50 000 − 25 000) × 0,001 $ / M filas leídas | 25,00 $ |
| D1: filas escritas | 500 M filas | (500 − 50) × 1,00 $ / M filas escritas | 450,00 $ |
| R2: almacenamiento | 5 TB | (5 000 − 10) × 0,015 $ / GB-mes | 74,85 $ |
| Plan Business | Plan Business | 200,00 $ / zona/mes (anual) | 200,00 $ |
| JWT Validation de API Shield y Bot Management para apps móviles · *Enterprise* | | | a medida |
| **Total** | | | **1 626,25 $ + a medida** |

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:16 -->

## Código mínimo

```ts
import { createRemoteJWKSet, jwtVerify } from "jose";
const JWKS = createRemoteJWKSet(new URL("https://auth.example.com/.well-known/jwks.json"));

export default {
  async fetch(req, env): Promise<Response> {
    const token = req.headers.get("authorization")?.replace("Bearer ", "");
    if (!token) return new Response(null, { status: 401 });
    const { payload } = await jwtVerify(token, JWKS, { audience: "app-movil" }).catch(() => ({ payload: null }));
    if (!payload?.sub) return new Response(null, { status: 401 });
    const { success } = await env.LIMITE_USUARIO.limit({ key: payload.sub });
    if (!success) return new Response(null, { status: 429 });
    const config = await env.CONFIG.get("remota", { type: "json", cacheTtl: 60 });
    return Response.json({ usuario: payload.sub, config });
  },
} satisfies ExportedHandler<Env>;
```

</details>

## Enlaces oficiales

- [Rate Limiting binding](https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/)
- [R2: URLs firmadas](https://developers.cloudflare.com/r2/api/s3/presigned-urls/)
- [API Shield: planes](https://developers.cloudflare.com/api-shield/plans/)
- [Reference Architecture: Serverless global APIs](https://developers.cloudflare.com/reference-architecture/diagrams/serverless/serverless-global-apis/)
