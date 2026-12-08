[Inicio](../../README.md) › [Arquitecturas](../README.md) › [APIs y backend](../README.md#apis-y-backend) · [← 02](../02-api-workers-d1/) · [11 →](../11-webhooks-colas/)

# 06. API pública con API Shield y rate limiting

<img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers"> <img src="../../img/iconos/naranja/waf.svg" width="24" height="24" alt="WAF" title="WAF"> <img src="../../img/iconos/naranja/api-shield.svg" width="24" height="24" alt="API Shield" title="API Shield">

> **En una frase:** Una API para terceros (apps, socios, clientes con clave) protegida por capas antes de llegar a tu código.

![Diagrama de la arquitectura 06: API pública con API Shield y rate limiting. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Qué es y para qué sirve.** Una API pública recibe tráfico que no controlas, así que la protegemos por capas antes del código: [rate limiting](../../CONCEPTOS.md#rate-limiting), [reglas personalizadas](../../CONCEPTOS.md#regla-personalizada) del [WAF](../../CONCEPTOS.md#waf) y validación del esquema con API Shield (un esquema OpenAPI es un fichero que describe cada ruta de tu API y qué parámetros y cuerpos acepta, así que todo lo que no encaje se puede bloquear). Sirve para APIs que usan apps, socios o clientes con clave.

**Lo esencial**

1. Declara tu API (esquema OpenAPI) y bloquea lo que no cumpla.
2. Pide certificado de cliente a los socios (mTLS).
3. Limita peticiones por IP en la zona.
4. En el Worker, comprueba la clave y aplica una cuota por cliente.
5. JWT Validation y API Discovery son · *Enterprise*.

**Familia:** APIs y backend  
**Nivel:** intermedio  
**Piezas:** Workers, D1, WAF (custom rules y rate limiting rules), API Shield (Endpoint Management, Schema Validation, mTLS; JWT Validation y API Discovery · *Enterprise*), binding de Rate Limiting  
**Framework recomendado:** [Hono](../../guias/frameworks.md#hono)  
**Precio orientativo:** de 25 $/mes (Pro, 5 M de peticiones) a unos 220 $/mes (Business, 50 M); a escala, Enterprise con API Shield completo, a medida  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, cuándo usarla, coste, límites, seguridad y código</summary>

> Una API que consumen terceros (apps móviles, socios, clientes con clave de API) protegida en capas: reglas de zona antes de tu código, validación de esquema y certificados de cliente con API Shield, y cuotas por cliente dentro del Worker.


## Cómo funciona

1. La API vive en un **Custom Domain** de tu zona (`api.example.com`), con `workers_dev` y `preview_urls` desactivados: así todo el tráfico pasa por las reglas de la zona.
2. **Endpoint Management** guarda las operaciones de tu API (método + ruta). Si subes un esquema OpenAPI desde el panel, las operaciones se añaden solas.
3. **Schema Validation** compara cada petición con el esquema OpenAPI 3.0 que subes. Con Schema Validation 2.0, la detección queda en el campo `cf.schema_validation.uploaded.violated` y la aplicas con una custom rule.
4. Una **regla para endpoints no declarados** (`cf.api_gateway.fallthrough_detected`) frena las llamadas a rutas que no están en tu inventario.
5. **mTLS** para los socios: solo los clientes con un certificado emitido por tu CA gestionada por Cloudflare pasan a las rutas de socios.
6. **Rate limiting rule** por IP en la zona para cortar el volumen bruto antes de que cueste CPU.
7. El **Worker** autentica la clave de API y aplica la **cuota por cliente** con el binding de Rate Limiting (la regla de zona no sabe quién es el cliente).
8. Con **JWT Validation** · *Enterprise* (complemento de API Shield), Cloudflare valida los JWT antes del Worker; sin él, valídalos en el Worker.

## Cuándo usarla y cuándo no

**Úsala si…**

- APIs públicas o de socios con contrato estable y un esquema OpenAPI.
- Apps móviles propias que llaman a tu API (con mTLS si puedes distribuir certificados).
- APIs con endpoints caros (IA, informes) donde necesitas cuotas por cliente.

**No la uses si… (y qué usar)**

- **API interna** entre tus Workers: usa [service bindings](../../buenas-practicas/workers-que-se-llaman.md), sin URL pública.
- **Panel o herramienta interna**: ponla detrás de Access ([arquitectura 07](../07-panel-interno-access/)).
- **Sin esquema OpenAPI y sin intención de mantenerlo**: Schema Validation sin esquema al día bloquea peticiones legítimas. Empieza solo con rate limiting y autenticación.
- **Esquemas OpenAPI 2.0 o con semántica solo de 3.1**: no se admiten.

## Qué capa hace qué

API Shield **detecta** (esquema incumplido, endpoint no declarado, certificado ausente) y las **custom rules** deciden qué hacer con esas detecciones; por eso todo lo que bloquea API Shield se evalúa en la fase de custom rules, antes del rate limiting ([Schema Validation](https://developers.cloudflare.com/api-shield/security/schema-validation/), [interoperabilidad](https://developers.cloudflare.com/waf/feature-interoperability/)).

| Capa | Para qué | Dónde se configura | Disponibilidad |
| --- | --- | --- | --- |
| Custom rule mTLS | Solo socios con certificado | Security rules | Todos los planes (CA gestionada por Cloudflare); CA propia · *Enterprise* |
| Regla de endpoints no declarados | Cortar rutas fuera del inventario | Security rules › Templates | Ver [anexo](../../buenas-practicas/anexo-planes.md#api-shield) |
| Rate limiting rule | Volumen por IP | Security rules | Todos los planes, con límites por plan |
| Schema Validation | Peticiones que no cumplen el esquema | Web Assets › Schema validation | Todos los planes con límites; acción *Log* · *Enterprise* |
| JWT Validation | Tokens válidos antes del Worker | API Shield | · *Enterprise* (complemento) |
| API Discovery | Encontrar endpoints que no sabías que tenías | API Shield | · *Enterprise* (complemento) |
| Binding de Rate Limiting | Cuota por cliente | `wrangler.jsonc` | Workers |

Detalle por plan en el [anexo de planes](../../buenas-practicas/anexo-planes.md#api-shield).

## Cómo escala y sus límites

- El Worker y las protecciones de la zona escalan sin configuración; lo que cambia con el plan es el número de reglas y las características para contar (IP en todos; cabecera, cookie o clave de API con Advanced Rate Limiting · *Enterprise*).
- Para clientes de API con mucho volumen, combina las reglas de zona con el binding de Rate Limiting por clave de API dentro del Worker.

- **Schema Validation**: esquemas activos y tamaño total por plan (Free: 5 esquemas y 200 KiB; Business: 10 esquemas y 2 MiB), y tamaño de cuerpo inspeccionado por plan (Free: 1 KiB; Pro y Business: 8 KiB; Enterprise: 128 KiB). Los cuerpos más grandes no se validan enteros ([Schema Validation](https://developers.cloudflare.com/api-shield/security/schema-validation/), [planes de API Shield](https://developers.cloudflare.com/api-shield/plans/), 11-11-2026).
- **Endpoint Management**: operaciones guardadas por plan (Free: 100; Enterprise con API Shield: 10 000).
- **Rate limiting rules**: 1 regla en Free, 2 en Pro, 5 en Business ([guía](../../buenas-practicas/seguridad/rate-limiting.md#anexo-disponibilidad-por-plan)).
- **Binding de Rate Limiting**: periodo de 10 o 60 s; el conteo es **local a cada ubicación** de Cloudflare y eventualmente consistente, así que se puede superar el límite ([Rate Limiting binding](https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/), 12-11-2026). Sirve para cuotas aproximadas, no para facturar.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | KV para las claves de API (lectura rápida) | D1 si necesitas consultar y auditar las claves. |
| Base de datos | D1 | Hyperdrive con Postgres si la API expone datos de tu base principal. |
| IA y modelos | Ninguno | Si la API sirve un modelo, pon AI Gateway detrás para límites de gasto por cliente ([20](../20-inferencia-ai-gateway/)). |

Guías: [almacenamiento y base de datos](../../guias/elegir-almacenamiento-y-base-de-datos.md) y [modelos de IA](../../guias/elegir-modelos-de-ia.md).

## Application security

La tabla «Qué capa hace qué» de esta página es su capa de application security. Más en [application security de punta a punta](../../guias/application-security.md).

## Precio: MVP, crecimiento y escala

<!-- costes:06 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Peticiones/mes | 5 M / 50 M / 500 M |
| CPU media | 5 ms |
| Protección | WAF, rate limiting y API Shield de la zona; JWT Validation y Advanced Rate Limiting son · *Enterprise* |

| Escenario | Total al mes |
| --- | --- |
| MVP | **25,00 $** |
| Crecimiento | **221,40 $** |
| Escala | **201,40 $ + a medida** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 5 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 5 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| Plan Pro | Plan Pro: reglas gestionadas del WAF | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **25,00 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 50 M peticiones | (50 − 10) × 0,30 $ / M peticiones | 12,00 $ |
| CPU de Workers | 5 ms de CPU por petición | (250 − 30) × 0,02 $ / M ms de CPU | 4,40 $ |
| Plan Business | Plan Business | 200,00 $ / zona/mes (anual) | 200,00 $ |
| **Total** | | | **221,40 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 500 M peticiones | (500 − 10) × 0,30 $ / M peticiones | 147,00 $ |
| CPU de Workers | 5 ms de CPU por petición | (2 500 − 30) × 0,02 $ / M ms de CPU | 49,40 $ |
| Plan Enterprise con API Shield completo y Advanced Rate Limiting | | | a medida |
| **Total** | | | **201,40 $ + a medida** |

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:06 -->

## Seguridad

- **Empieza en modo prueba**: Schema Validation y la regla de endpoints no declarados, con la acción de registro (*Log*) en Enterprise; fuera de Enterprise, revisa primero en **Security Events** y activa *Block* ruta a ruta.
- **mTLS**: un certificado por socio, para poder revocar uno sin tocar a los demás; añade `cf.tls_client_auth.cert_revoked` a la regla.
- **Claves de API**: guarda solo el hash (SHA-256) en D1 y compara en tiempo constante. Nunca en `vars` ni en el código.
- **Bot Fight Mode**: **no** lo actives en la zona de la API; desafía clientes legítimos y no admite excepciones ([guía](../../buenas-practicas/seguridad/bot-fight-mode.md#cuándo-no-activar-bot-fight-mode)).
- **CORS** solo para los orígenes que lo necesitan ([APIs en Workers](../../buenas-practicas/apis.md)).

## Código mínimo

Regla de mTLS para las rutas de socios (custom rule, acción *Block*):

```txt
(starts_with(http.request.uri.path, "/socios/") and (not cf.tls_client_auth.cert_verified or cf.tls_client_auth.cert_revoked))
```

Antes, activa mTLS en el hostname: **SSL/TLS** › **Client Certificates** › añade `api.example.com` a los hosts ([configurar mTLS](https://developers.cloudflare.com/api-shield/security/mtls/configure/)).

```jsonc
// wrangler.jsonc
{
  "name": "api-publica",
  "main": "src/index.ts",
  "compatibility_date": "2026-12-08",
  "routes": [{ "pattern": "api.example.com", "custom_domain": true }],
  "workers_dev": false,
  "preview_urls": false,
  "d1_databases": [{ "binding": "DB", "database_name": "api-publica-prod", "database_id": "<DATABASE_ID>" }],
  "ratelimits": [
    // namespace_id: entero que eliges tú, único en la cuenta
    { "name": "CUOTA_CLIENTE", "namespace_id": "1001", "simple": { "limit": 600, "period": 60 } }
  ],
  "observability": { "enabled": true, "head_sampling_rate": 0.1 }
}
```

```ts
// src/index.ts
async function sha256Hex(texto: string): Promise<string> {
  const hash = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(texto));
  return [...new Uint8Array(hash)].map((b) => b.toString(16).padStart(2, "0")).join("");
}

export default {
  async fetch(request, env): Promise<Response> {
    const clave = request.headers.get("authorization")?.replace(/^Bearer\s+/i, "");
    if (!clave) return Response.json({ error: "falta la clave" }, { status: 401 });

    // Se guarda solo el hash: buscar por hash evita comparar secretos en claro
    const cliente = await env.DB.prepare("SELECT id, plan FROM clientes WHERE clave_sha256 = ? AND activo = 1")
      .bind(await sha256Hex(clave))
      .first<{ id: string; plan: string }>();
    if (!cliente) return Response.json({ error: "clave no válida" }, { status: 401 });

    const { success } = await env.CUOTA_CLIENTE.limit({ key: cliente.id });
    if (!success) return Response.json({ error: "cuota superada" }, { status: 429 });

    const url = new URL(request.url);
    if (request.method === "GET" && url.pathname === "/v1/estado") {
      return Response.json({ ok: true, cliente: cliente.id });
    }
    return Response.json({ error: "no encontrado" }, { status: 404 });
  },
} satisfies ExportedHandler<Env>;
```

La regla de rate limiting de la zona, con Terraform, está en la [landing zone](../../landing-zone/terraform/main.tf) y en la [guía de rate limiting](../../buenas-practicas/seguridad/rate-limiting.md#con-terraform).

## Cómo comprobarlo

```bash
# Sin clave: 401
curl -s -o /dev/null -w "%{http_code}\n" https://api.example.com/v1/estado
# Ruta de socios sin certificado de cliente: 403
curl -s -o /dev/null -w "%{http_code}\n" https://api.example.com/socios/pedidos
# Con certificado de cliente de prueba
curl --cert socio.pem --key socio.key -s -o /dev/null -w "%{http_code}\n" https://api.example.com/socios/pedidos
```

En **Security** › **Analytics** › **Events** verás qué capa ha frenado cada petición.

</details>

## Enlaces oficiales

- [API Shield](https://developers.cloudflare.com/api-shield/) y sus [planes](https://developers.cloudflare.com/api-shield/plans/)
- [Endpoint Management](https://developers.cloudflare.com/api-shield/management-and-monitoring/endpoint-management/)
- [Schema Validation](https://developers.cloudflare.com/api-shield/security/schema-validation/)
- [mTLS](https://developers.cloudflare.com/api-shield/security/mtls/) y [configurar mTLS](https://developers.cloudflare.com/api-shield/security/mtls/configure/)
- [JWT Validation](https://developers.cloudflare.com/api-shield/security/jwt-validation/)
- [Rate limiting rules](https://developers.cloudflare.com/waf/rate-limiting-rules/)
- [Rate Limiting binding](https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/)
- [Security features interoperability](https://developers.cloudflare.com/waf/feature-interoperability/) (orden de las fases)
