# Cómo proteger un panel de administración con Cloudflare Access

> **En una frase:** Que tu panel de administración pida identidad antes de que la petición llegue a tu código.

```mermaid
sequenceDiagram
    participant P as Persona
    participant A as Access
    participant I as Proveedor de identidad
    participant W as Worker
    P->>A: Abre /admin
    A->>I: ¿Quién es?
    I-->>A: Usuario con MFA
    A->>W: Petición con token firmado
    W-->>P: Panel, si el token es válido
```

**Qué es y para qué sirve.** [Access](../../CONCEPTOS.md#access) es la parte de [Zero Trust](../../CONCEPTOS.md#zero-trust) que pide identidad (tu proveedor de identidad, MFA, correo de empresa) antes de dejar pasar a una aplicación o una ruta. Sirve para proteger paneles de administración y herramientas internas sin VPN y sin tocar el código de login.

**Lo esencial**

1. Crea una aplicación de Access para el panel o para el Worker entero.
2. Política mínima: un grupo de tu proveedor de identidad, con MFA.
3. Valida en el código el token firmado de Access.
4. Las máquinas entran con service tokens.

Comprobado en la documentación oficial el **08-12-2026**. La disponibilidad por plan está en el [anexo](#anexo-disponibilidad-por-plan), al final.

<details>
<summary><strong>Detalle</strong>: paso a paso, API, Terraform, excepciones y casos límite</summary>

**Qué consigues:** que `/admin` (o un Worker interno entero) pida identidad antes de que la petición llegue a tu código, que tu código lo compruebe por su cuenta y que las máquinas (CI, crons) entren con credenciales propias y no con la cuenta de una persona.

## Antes de empezar

- Una **organización de Zero Trust** creada (el plan gratuito sirve) y tu **proveedor de identidad** conectado. Si aún no la tienes: [landing zone, bloque 05](../../landing-zone/05-zero-trust.md#1-organización-de-zero-trust-idp-y-políticas-por-defecto).
- Decide **qué proteges**:
  - **Un Worker entero** (todas sus rutas, dominios, `workers.dev` y *previews*): Access a nivel de Worker.
  - **Solo una ruta** de un hostname (`app.example.com/admin/*`): una aplicación de Access por hostname y ruta.
- ¿Usa **WebSockets**? Las políticas a nivel de Worker no los admiten (el *upgrade* devuelve 403). En ese caso, protege por hostname.

## Paso 1. Crear la aplicación de Access

### Opción A: un Worker entero (panel)

1. **Workers & Pages** › tu Worker › **Access**.
2. Activa la protección y elige la política: **miembros de tu cuenta de Cloudflare** o un **dominio de correo**.
3. Si quieres, activa **Protect all Workers** para la cuenta y deja como excepción solo los públicos.

Cubre rutas, Custom Domains, `workers.dev` y *previews* ([Access para Workers](https://developers.cloudflare.com/workers/configuration/cloudflare-access/), página del 02-11-2026).

### Opción B: solo una ruta (panel)

1. **Zero Trust** › **Access controls** › **Applications** › **Create new application** › **Self-hosted**.
2. Destino: `app.example.com` con la ruta `/admin`.
3. Duración de sesión corta (por ejemplo, 8 horas).
4. Asigna las políticas del paso 2.

![Panel de Zero Trust: Access controls, Applications, con aplicaciones de ejemplo, sus destinos y sus políticas](../../img/capturas/dash-access-apps.png)

*Zero Trust › Access controls › Applications (08-12-2026). Mira las dos columnas de la derecha: **Destinations** (el hostname o la ruta protegida, por ejemplo `app2.ejemplo.com/api/*`) y **Policies** (quién entra). Las filas «(Workers)» son las que crea la opción A desde el propio Worker.*

### Con Terraform

```hcl
resource "cloudflare_zero_trust_access_policy" "equipo" {
  account_id = var.account_id
  name       = "Equipo: dominio de correo de la empresa"
  decision   = "allow"
  include    = [{ email_domain = { domain = "example.com" } }]
}

resource "cloudflare_zero_trust_access_application" "admin" {
  account_id       = var.account_id
  name             = "Panel de administración"
  type             = "self_hosted"
  destinations     = [{ type = "public", uri = "app.example.com/admin" }]
  session_duration = "8h"
  policies = [
    { id = cloudflare_zero_trust_access_policy.equipo.id, precedence = 1 },
  ]
}
```

Sintaxis del proveedor v5, comprobada con `terraform validate` contra la v5.30.0 el 08-12-2026.

## Paso 2. Política mínima recomendada

| Política | Incluye | Requiere | Acción |
| --- | --- | --- | --- |
| Equipo | Grupo del IdP «admins-panel» (mejor que todo el dominio de correo) | MFA en el IdP | Allow |
| Máquinas | El *service token* concreto | — | Service Auth |

- Mejor **un grupo del IdP** que todo el dominio: no todo el mundo de la empresa necesita el panel.
- La MFA, exígela en tu IdP (o con la configuración de MFA de la política, si la usas).
- **No uses Bypass** para «arreglar» algo que no funciona: deja la ruta abierta a internet.

## Paso 3. Validar el JWT en tu código

Access añade a cada petición autenticada la cabecera `Cf-Access-Jwt-Assertion`. Valídala siempre: si alguien llega a tu Worker u origen por otro camino (una ruta que se te olvidó, un registro sin proxy), sin JWT válido no entra. La cabecera es más fiable que la cookie.

### Si usas Access a nivel de Worker: `ctx.access`

```ts
export default {
  async fetch(request, env, ctx): Promise<Response> {
    if (!ctx.access) {
      // Access no autenticó esta petición: no sirvas nada
      return new Response("No autorizado", { status: 401 });
    }
    const identidad = await ctx.access.getIdentity();
    return new Response(`Hola, ${identidad?.email ?? "usuario"}`);
  },
} satisfies ExportedHandler<Env>;
```

Cuidado con lo que **no** hace `ctx.access` ([Access para Workers](https://developers.cloudflare.com/workers/configuration/cloudflare-access/)):

- **No se propaga** por service bindings ni RPC: el Worker interno no sabe quién es el usuario. Pásale la identidad como argumento.
- **No llega** a los Workers con Static Assets cuando sirve el enrutador interno de assets.
- Con el Cloudflare One Client en modo sin navegador, solo viene rellenado `aud`.
- Para desarrollo local: `"access": { "dev": { "aud": "<AUD>", "identity": { ... } } }` en la configuración de Wrangler.

### En cualquier Worker u origen: validar con `jose`

```ts
import { createRemoteJWKSet, jwtVerify } from "jose";

// TEAM_DOMAIN = "https://<equipo>.cloudflareaccess.com"; POLICY_AUD = el AUD de la aplicación
export async function exigirAccess(request: Request, env: Env) {
  const token = request.headers.get("cf-access-jwt-assertion");
  if (!token) throw new Response("Falta el token de Access", { status: 403 });

  const JWKS = createRemoteJWKSet(new URL(`${env.TEAM_DOMAIN}/cdn-cgi/access/certs`));
  const { payload } = await jwtVerify(token, JWKS, {
    issuer: env.TEAM_DOMAIN,
    audience: env.POLICY_AUD,
  });
  return payload; // email, sub, etc.
}
```

- `TEAM_DOMAIN` y `POLICY_AUD` no son secretos: pueden ir en `vars`.
- El AUD está en la configuración de la aplicación de Access (**Overview** › *Application Audience (AUD) Tag*).
- Fuente: [Validate JWTs](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/validating-json/).

## Paso 4. Acceso de máquinas con service tokens

Para CI, crons o integraciones que necesitan llamar al panel o a su API:

1. **Zero Trust** › **Access controls** › **Service credentials** › **Service Tokens** › crear. Copia el `Client Secret`: **solo se muestra una vez**. Guárdalo en el gestor de secretos del consumidor.
2. Crea una política con acción **Service Auth** que incluya ese token, y añádela a la aplicación.
3. El cliente envía dos cabeceras:

```bash
curl https://app.example.com/admin/api/informe \
  --header "CF-Access-Client-Id: $ACCESS_CLIENT_ID" \
  --header "CF-Access-Client-Secret: $ACCESS_CLIENT_SECRET"
```

Buenas prácticas con los service tokens ([service tokens](https://developers.cloudflare.com/cloudflare-one/access-controls/service-credentials/service-tokens/)):

- **Uno por consumidor**, con nombre claro y **caducidad**.
- **Rota** con periodo de gracia (de 1 hora a 30 días, desde el 25-08-2026), para cambiar el secreto sin cortar el servicio.
- Los secretos creados desde el 26-08-2026 tienen formato escaneable (`cfast_`…) para que las herramientas de escaneo los detecten. Cloudflare puede recibir avisos de filtración de socios como GitHub, y un token marcado como filtrado no se reactiva hasta que rotes el secreto. No cuentes con ello: no los subas.
- Puedes agruparlos con etiquetas (hasta cinco por token) y usarlas en las políticas de Service Auth.
- En las organizaciones de Zero Trust creadas desde el 05-10-2026, la autenticación estricta de *service tokens* viene activada y no se puede desactivar.

Con Terraform:

```hcl
resource "cloudflare_zero_trust_access_service_token" "cron" {
  account_id = var.account_id
  name       = "cron-informes-prod"
  duration   = "8760h" # un año; rótalo antes
}

resource "cloudflare_zero_trust_access_policy" "maquinas" {
  account_id = var.account_id
  name       = "Máquinas: cron de informes"
  decision   = "non_identity" # Service Auth
  include = [{
    service_token = { token_id = cloudflare_zero_trust_access_service_token.cron.id }
  }]
}
```

El secreto del token queda en el estado de Terraform: protégelo ([landing zone, bloque 07](../../landing-zone/07-infraestructura-como-codigo.md#estado-remoto)).

## Cómo comprobarlo

1. En una **ventana privada**, `https://app.example.com/admin` debe llevarte a la pantalla de inicio de sesión de Access.
2. Sin credenciales, no debe devolver contenido del panel:

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" https://app.example.com/admin
   ```

   Esperado: una redirección (`302`) al inicio de sesión de Access o un `403`, nunca un `200` con el panel.
3. Con las cabeceras del *service token*, la llamada de la máquina debe funcionar; con un secreto inventado, no.
4. En **Zero Trust** › **Logs** › **Access** verás los accesos permitidos y denegados.

## Lo que no hace

- **No sustituye a la autorización de tu aplicación**: Access dice *quién* es; qué puede hacer cada uno dentro del panel lo decides tú.
- **No protege rutas que no estén en la aplicación**: revisa que `/admin` no sea accesible también por otro hostname o por `workers.dev`.
- **No te protege si el origen acepta conexiones directas**: pon el origen [detrás de Tunnel](../../landing-zone/05-zero-trust.md#2-tunnel-en-lugar-de-puertos-abiertos) y valida el JWT.

## Anexo: disponibilidad por plan

Access forma parte de **Cloudflare One** (Zero Trust), que tiene sus propios planes, independientes del plan de la zona.

| Función | Plan gratuito de Zero Trust | Planes de pago |
| --- | --- | --- |
| Aplicaciones de Access (self-hosted) | Sí | Sí |
| Access a nivel de Worker | Sí (ver nota) | Sí |
| Service tokens | Sí | Sí |
| Número de usuarios | Hasta 50 | Sin límite: 7 $ por usuario y mes (*Pay-as-you-go*) o por contrato |
| Plazas de *service tokens* | No ocupan plaza | No ocupan plaza |

Fuentes: [planes de SASE / Zero Trust](https://www.cloudflare.com/plans/zero-trust-services/) y [gestión de plazas](https://developers.cloudflare.com/cloudflare-one/team-and-resources/users/seat-management/), consultadas el 08-12-2026. Lo único que no hemos confirmado es si Access a nivel de Worker tiene alguna restricción de plan (la documentación no menciona ninguna). Comparativa general en el [anexo de planes](../anexo-planes.md).

</details>

## Fuentes

- [Cloudflare Access para Workers](https://developers.cloudflare.com/workers/configuration/cloudflare-access/)
- [Validate JWTs](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/authorization-cookie/validating-json/)
- [Service tokens](https://developers.cloudflare.com/cloudflare-one/access-controls/service-credentials/service-tokens/)
- [Changelog de Access](https://developers.cloudflare.com/cloudflare-one/changelog/access/)
- Proveedor de Terraform: `cloudflare_zero_trust_access_application`, `cloudflare_zero_trust_access_policy`, `cloudflare_zero_trust_access_service_token` (v5.30.0)

Todo comprobado el 08-12-2026.
