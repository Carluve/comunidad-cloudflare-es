[Inicio](../../README.md) › [Arquitecturas](../README.md) › [Seguridad y acceso](../README.md#seguridad-y-acceso) · [← 20](../20-inferencia-ai-gateway/) · [21 →](../21-application-security-completa/)

# 07. Panel interno detrás de Access, con service tokens

<img src="../../img/iconos/naranja/access.svg" width="24" height="24" alt="Access" title="Access"> <img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers"> <img src="../../img/iconos/naranja/d1.svg" width="24" height="24" alt="D1" title="D1">

> **En una frase:** Un panel interno al que solo entran tu equipo (con su usuario de empresa) y las máquinas que autorices, sin VPN.

![Diagrama de la arquitectura 07: Panel interno detrás de Access, con service tokens. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Qué es y para qué sirve.** [Access](../../CONCEPTOS.md#access) pone un inicio de sesión con tu proveedor de identidad delante del panel, sin tocar su código; las máquinas entran con *service tokens*. Sustituye a la VPN para herramientas internas y es gratis hasta 50 usuarios.

**Lo esencial**

1. Access pide identidad antes de llegar al panel.
2. Las personas entran con su usuario de empresa y MFA.
3. Las máquinas entran con un service token propio.
4. El Worker comprueba el token firmado de Access en cada petición.

**Familia:** seguridad y acceso  
**Nivel:** intermedio  
**Piezas:** Workers, Cloudflare Access (Zero Trust), service tokens, D1  
**Framework recomendado:** [React + Vite](../../guias/frameworks.md#react--vite), con lo sensible por [RPC](../../guias/frameworks.md#rpc-entre-workers)  
**Precio orientativo:** 5 $/mes (Workers Paid; Access gratis hasta 50 usuarios) a unos 1060 $/mes con 150 personas en Zero Trust Pay-as-you-go  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, cuándo usarla, coste, límites, seguridad y código</summary>

> Un panel de administración o una herramienta interna en Workers al que solo entran personas de tu equipo (con su proveedor de identidad y MFA) y las máquinas que tú autorices (CI, crons, integraciones) con *service tokens*, sin VPN y sin URL abierta a Internet.


## Cómo funciona

1. El panel es un Worker en un **Custom Domain** (`admin.example.com`), con `workers_dev` y `preview_urls` desactivados, o con **Access a nivel de Worker**, que cubre también `workers.dev` y las *previews*.
2. Una **aplicación de Access** protege el hostname. Dos políticas:
   - **Equipo** (*Allow*): un grupo del IdP, con MFA exigida en el IdP.
   - **Máquinas** (*Service Auth*): los *service tokens* concretos de cada consumidor.
3. Access pide identidad antes de que la petición llegue al Worker y, si pasa, añade la cabecera `Cf-Access-Jwt-Assertion`.
4. El Worker **valida el JWT** (firma, `aud` e `iss`) y distingue persona de máquina: en un token de servicio, `sub` va vacío y `common_name` lleva el Client ID ([application token](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/application-token/)).
5. La lógica sensible (pagos, borrados) vive en un **Worker interno** sin URL pública, al que el panel llama por [service binding](../../buenas-practicas/workers-que-se-llaman.md). La identidad se pasa como argumento: `ctx.access` no se propaga por el binding.

## Cuándo usarla y cuándo no

**Úsala si…**

- Paneles de administración, *backoffice*, herramientas de soporte, paneles de métricas.
- *Previews* y entornos de staging que no deben ser públicos.
- Endpoints que solo llaman tus crons o tu CI.

**No la uses si… (y qué usar)**

- **API pública para terceros**: usa la [arquitectura 06](../06-api-publica-api-shield/). Los *service tokens* son para máquinas tuyas o de pocos socios, no para miles de clientes.
- **Usuarios finales** de tu producto: su inicio de sesión es parte de tu aplicación, no de Access.
- **Panel con WebSockets** protegido a nivel de Worker: no se admite (el *upgrade* devuelve 403). Protégelo con una aplicación por hostname.

## Cómo escala y sus límites

- Access se aplica en la red antes de llegar al Worker: no hay que escalar nada para la autenticación.
- Lo que escala con el equipo es el número de plazas de Zero Trust; los *service tokens* no ocupan plaza.

- **WebSockets**: no con Access a nivel de Worker.
- **`ctx.access`**: no llega por service bindings ni RPC, ni a los Workers con Static Assets cuando sirve el enrutador de assets; con el Cloudflare One Client en modo sin navegador solo trae `aud` ([Access para Workers](https://developers.cloudflare.com/workers/configuration/cloudflare-access/), 02-11-2026). Por eso aquí validamos el JWT directamente.
- **Service tokens**: el secreto solo se muestra una vez; rotación con periodo de gracia de 1 hora a 30 días; hasta cinco etiquetas por token ([service tokens](https://developers.cloudflare.com/cloudflare-one/access-controls/service-credentials/service-tokens/), 07-12-2026).
- **Duración de sesión**: por aplicación (por defecto 24 h en el proveedor de Terraform); para un panel, mejor 8 h o menos.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | D1 | KV para configuración; R2 para exportaciones. |
| Base de datos | D1 | Hyperdrive con Postgres si el panel administra tu base principal. |
| IA y modelos | Ninguno | Un agente interno con permisos de Access ([04](../04-agente-ia-agents-sdk/)); AI Gateway con DLP si el equipo usa modelos externos. |

Guías: [almacenamiento y base de datos](../../guias/elegir-almacenamiento-y-base-de-datos.md) y [modelos de IA](../../guias/elegir-modelos-de-ia.md).

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| Access | Identidad, grupos y postura del dispositivo antes de llegar al Worker | Free hasta 50 usuarios |
| Validar el JWT de Access en el Worker | Defensa en profundidad si alguien se salta la ruta | Código propio |
| `workers_dev: false` y sin URLs de versión públicas | Cierra caminos alternativos | Todos |
| Registros de Access | Quién entró y cuándo | 24 h en Free; más con planes de pago |

Más en [application security de punta a punta](../../guias/application-security.md).

## Precio: MVP, crecimiento y escala

<!-- costes:07 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Personas | 10 / 40 / 150 |
| Peticiones/mes | 200 000 / 2 M / 10 M |
| Zero Trust | Free hasta 50 usuarios; Pay-as-you-go a 7 $/usuario |

| Escenario | Total al mes |
| --- | --- |
| MVP | **5,00 $** |
| Crecimiento | **5,00 $** |
| Escala | **1 056,40 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 0,2 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 10 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| **Total** | | | **5,00 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 2 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 10 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| **Total** | | | **5,00 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 10 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 10 ms de CPU por petición | (100 − 30) × 0,02 $ / M ms de CPU | 1,40 $ |
| Zero Trust Pay-as-you-go | 150 personas (se cobran todas, ver «Sin confirmar») | 150 × 7,00 $ / usuario/mes | 1 050,00 $ |
| **Total** | | | **1 056,40 $** |

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:07 -->

## Seguridad

- **Valida siempre el JWT** en el Worker, aunque Access esté delante: si se te olvida una ruta o un hostname, el código no sirve nada sin un token válido.
- **Un service token por consumidor**, con caducidad y rotación. En las organizaciones de Zero Trust creadas desde el 05-10-2026, la autenticación estricta de *service tokens* viene activada y no se puede desactivar.
- **Grupos del IdP** mejor que todo el dominio de correo.
- **Autorización dentro del panel**: Access dice quién es; qué puede hacer cada uno lo decides tú (por ejemplo, una tabla de roles en D1).
- **Registros**: **Zero Trust** › **Logs** › **Access** para los accesos, y Logpush de `access_requests` si los quieres guardar ([landing zone, bloque 03](../../landing-zone/03-auditoria-y-registros.md#2-logpush-a-r2-o-a-tu-siem)).
- Guía paso a paso: [Access para un panel de administración](../../buenas-practicas/seguridad/access-panel-admin.md).

## Código mínimo

```hcl
# access.tf (proveedor cloudflare ~> 5.30; validado con terraform validate el 08-12-2026)
variable "account_id" { type = string }

resource "cloudflare_zero_trust_access_service_token" "cron" {
  account_id = var.account_id
  name       = "cron-informes-prod"
  duration   = "8760h" # un año; rótalo antes
}

resource "cloudflare_zero_trust_access_policy" "equipo" {
  account_id = var.account_id
  name       = "Equipo: dominio de correo de la empresa"
  decision   = "allow"
  include    = [{ email_domain = { domain = "example.com" } }]
}

resource "cloudflare_zero_trust_access_policy" "maquinas" {
  account_id = var.account_id
  name       = "Máquinas: cron de informes"
  decision   = "non_identity" # Service Auth
  include = [{
    service_token = { token_id = cloudflare_zero_trust_access_service_token.cron.id }
  }]
}

resource "cloudflare_zero_trust_access_application" "admin" {
  account_id       = var.account_id
  name             = "Panel de administración"
  type             = "self_hosted"
  destinations     = [{ type = "public", uri = "admin.example.com" }]
  session_duration = "8h"
  policies = [
    { id = cloudflare_zero_trust_access_policy.equipo.id, precedence = 1 },
    { id = cloudflare_zero_trust_access_policy.maquinas.id, precedence = 2 },
  ]
}
```

En producción, cambia la política del equipo a un grupo del IdP. El secreto del *service token* queda en el estado de Terraform: protégelo ([landing zone, bloque 07](../../landing-zone/07-infraestructura-como-codigo.md#estado-remoto)).

```jsonc
// wrangler.jsonc
{
  "name": "panel-admin",
  "main": "src/index.ts",
  "compatibility_date": "2026-12-08",
  "routes": [{ "pattern": "admin.example.com", "custom_domain": true }],
  "workers_dev": false,
  "preview_urls": false,
  "vars": {
    // No son secretos: el dominio del equipo y el AUD de la aplicación de Access
    "TEAM_DOMAIN": "https://<equipo>.cloudflareaccess.com",
    "POLICY_AUD": "<AUD_DE_LA_APLICACION>"
  },
  "services": [{ "binding": "OPERACIONES", "service": "operaciones-interno" }],
  "observability": { "enabled": true }
}
```

```ts
// src/index.ts (npm install jose)
import { createRemoteJWKSet, jwtVerify, type JWTPayload } from "jose";

type Quien = { tipo: "persona"; email: string } | { tipo: "maquina"; clientId: string };

let jwks: ReturnType<typeof createRemoteJWKSet> | undefined;

async function quienLlama(request: Request, env: Env): Promise<Quien | null> {
  const token = request.headers.get("cf-access-jwt-assertion");
  if (!token) return null;
  jwks ??= createRemoteJWKSet(new URL(`${env.TEAM_DOMAIN}/cdn-cgi/access/certs`));
  try {
    const { payload } = await jwtVerify(token, jwks, { issuer: env.TEAM_DOMAIN, audience: env.POLICY_AUD });
    const p = payload as JWTPayload & { email?: string; common_name?: string };
    if (p.sub && p.email) return { tipo: "persona", email: p.email };
    if (!p.sub && p.common_name) return { tipo: "maquina", clientId: p.common_name };
    return null;
  } catch {
    return null;
  }
}

export default {
  async fetch(request, env): Promise<Response> {
    const quien = await quienLlama(request, env);
    if (!quien) return new Response("No autorizado", { status: 403 });

    const url = new URL(request.url);
    if (url.pathname === "/api/informe" && quien.tipo === "maquina") {
      // La identidad viaja como argumento: ctx.access no cruza el service binding
      return Response.json(await env.OPERACIONES.generarInforme({ solicitante: quien.clientId }));
    }
    if (quien.tipo === "persona") {
      return new Response(`Panel. Sesión de ${quien.email}`, { headers: { "content-type": "text/plain; charset=utf-8" } });
    }
    return new Response("No encontrado", { status: 404 });
  },
} satisfies ExportedHandler<Env>;
```

## Cómo comprobarlo

```bash
# Sin credenciales: redirección al inicio de sesión de Access (302) o 403, nunca el panel
curl -s -o /dev/null -w "%{http_code}\n" https://admin.example.com/
# Máquina con su service token (las variables vienen del gestor de secretos del CI)
curl -s https://admin.example.com/api/informe \
  --header "CF-Access-Client-Id: $ACCESS_CLIENT_ID" \
  --header "CF-Access-Client-Secret: $ACCESS_CLIENT_SECRET"
```

En una ventana privada del navegador, `https://admin.example.com` debe llevar a la pantalla de Access.

</details>

## Enlaces oficiales

- [Cloudflare Access para Workers](https://developers.cloudflare.com/workers/configuration/cloudflare-access/)
- [Validate JWTs](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/validating-json/)
- [Application token (campos del JWT)](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/application-token/)
- [Service tokens](https://developers.cloudflare.com/cloudflare-one/access-controls/service-credentials/service-tokens/)
- [Service bindings](https://developers.cloudflare.com/workers/runtime-apis/bindings/service-bindings/)
- [Planes de Zero Trust](https://www.cloudflare.com/plans/zero-trust-services/)
