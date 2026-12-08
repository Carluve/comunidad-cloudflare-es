# Cómo poner Turnstile en un formulario

> **En una frase:** Comprobar que quien envía un formulario es una persona, sin CAPTCHA de imágenes.

```mermaid
sequenceDiagram
    participant N as Navegador
    participant W as Worker
    participant T as Turnstile
    N->>N: El widget genera un token
    N->>W: Envía el formulario con el token
    W->>T: siteverify: ¿es válido?
    T-->>W: Sí o no
    W-->>N: Procesa o rechaza
```

**Qué es y para qué sirve.** [Turnstile](../../CONCEPTOS.md#turnstile) es un widget que comprueba que hay una persona detrás de un formulario, casi siempre sin pedirle nada. Tu Worker valida el token que genera antes de procesar el envío. Es gratis y funciona aunque la web no pase por Cloudflare.

**Lo esencial**

1. Crea el widget y guarda la clave secreta con wrangler secret.
2. Pon el widget en el formulario.
3. Valida el token en el Worker: cada token vale una vez y 5 minutos.
4. Añade rate limiting a la misma ruta.

Comprobado en la documentación oficial el **08-12-2026**. La disponibilidad por plan está en el [anexo](#anexo-disponibilidad-por-plan), al final.

<details>
<summary><strong>Detalle</strong>: paso a paso, API, Terraform, excepciones y casos límite</summary>

**Qué consigues:** comprobar que quien envía un formulario público (contacto, registro, login) es una persona, sin CAPTCHA de imágenes, validándolo en tu servidor para que no baste con saltarse el JavaScript.

## Antes de empezar

- Turnstile **no necesita** que tu dominio esté en Cloudflare: funciona en cualquier web. Lo que sí necesitas es una cuenta de Cloudflare para crear el *widget*.
- Ten claro **qué hostnames** usarán el widget (producción, staging, local).
- La **clave secreta** irá como secreto del Worker (`wrangler secret put`), nunca en el código ni en `vars`.

## Paso 1. Crear el widget

### En el panel

1. En la cuenta (no en la zona: los widgets son de cuenta), **Application security** › **Turnstile** › **Add widget manually**.
2. Nombre y **hostnames** permitidos.
3. **Modo**:
   - **Managed** (recomendado): Cloudflare decide si muestra una casilla.
   - **Non-Interactive**: nunca pide interacción, pero se ve el widget.
   - **Invisible**: no se ve nada. Si lo usas, tu política de privacidad debe hacer referencia al *Turnstile Privacy Addendum*.
4. **Región**: se elige al crear y **no se puede cambiar** después.
5. Copia la **clave del sitio** (pública) y la **clave secreta**.

![Panel de Cloudflare: lista de widgets de Turnstile con nombres genéricos y el contador de widgets usados](../../img/capturas/dash-turnstile.png)

*Application security › Turnstile (08-12-2026). Cada fila es un widget con su clave pública, sus hostnames y su modo (aquí todos **Managed**). El contador dice «4 of 1000» porque es una cuenta Enterprise: en el plan Free de Turnstile el límite es de **20 widgets** y **10 hostnames por widget** ([planes de Turnstile](https://developers.cloudflare.com/turnstile/plans/)).*

### Con Terraform

```hcl
resource "cloudflare_turnstile_widget" "contacto" {
  account_id = var.account_id
  name       = "Formulario de contacto"
  domains    = ["www.example.com", "staging.example.com"]
  mode       = "managed"
  region     = "world"
}
```

Si ya tienes widgets creados a mano, impórtalos con `cf-terraforming generate --resource-type cloudflare_turnstile_widget --account <ACCOUNT_ID>`. Fuente: [Turnstile con Terraform](https://developers.cloudflare.com/turnstile/get-started/widget-management/terraform/).

## Paso 2. El widget en el HTML

```html
<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>

<form action="/api/contacto" method="POST">
  <input name="email" type="email" required />
  <textarea name="mensaje" required></textarea>
  <div class="cf-turnstile" data-sitekey="<SITE_KEY>" data-action="contacto"></div>
  <button type="submit">Enviar</button>
</form>
```

El widget añade al formulario un campo oculto `cf-turnstile-response` con el token. `data-action` sirve para comprobar después que el token se generó para **este** formulario.

## Paso 3. Validar en el Worker con `siteverify`

**Nunca confíes solo en el cliente.** El token se valida en el servidor contra `https://challenges.cloudflare.com/turnstile/v0/siteverify` ([validación en servidor](https://developers.cloudflare.com/turnstile/get-started/server-side-validation/), página del 01-12-2026).

Lo que dice la documentación sobre el token:

- Máximo **2048 caracteres**.
- Válido **300 segundos**.
- **Un solo uso**: si se reutiliza, `siteverify` devuelve `timeout-or-duplicate`. La detección de reutilización es eventualmente consistente: el objetivo es rechazar al menos el 99 % de las repeticiones enviadas 5 s o más después de la primera.

```ts
interface SiteverifyRespuesta {
  success: boolean;
  "error-codes": string[];
  hostname?: string;
  action?: string;
}

const HOSTNAMES_PERMITIDOS = new Set(["www.example.com", "staging.example.com"]);

async function validarTurnstile(token: string, ip: string | null, secreto: string) {
  const body = new FormData();
  body.append("secret", secreto);
  body.append("response", token);
  if (ip) body.append("remoteip", ip);
  body.append("idempotency_key", crypto.randomUUID()); // permite reintentar sin "gastar" el token

  const r = await fetch("https://challenges.cloudflare.com/turnstile/v0/siteverify", {
    method: "POST",
    body,
  });
  return (await r.json()) as SiteverifyRespuesta;
}

export default {
  async fetch(request, env): Promise<Response> {
    const url = new URL(request.url);
    if (url.pathname !== "/api/contacto" || request.method !== "POST") {
      return new Response("No encontrado", { status: 404 });
    }

    const form = await request.formData();
    const token = form.get("cf-turnstile-response");
    if (typeof token !== "string" || token.length === 0 || token.length > 2048) {
      return new Response("Falta la verificación", { status: 400 });
    }

    const res = await validarTurnstile(
      token,
      request.headers.get("CF-Connecting-IP"),
      env.TURNSTILE_SECRET,
    );

    if (!res.success || res.action !== "contacto" || !HOSTNAMES_PERMITIDOS.has(res.hostname ?? "")) {
      return new Response("Verificación fallida", { status: 403 });
    }

    // Aquí, y solo aquí, procesas el formulario.
    return new Response("Gracias", { status: 200 });
  },
} satisfies ExportedHandler<Env>;
```

- Comprueba **`hostname` y `action`**, no solo `success`: un token válido de otro de tus formularios o de otro sitio con la misma clave no debería servir aquí.
- La clave secreta se carga con `npx wrangler secret put TURNSTILE_SECRET` (y con `--env staging` para staging).
- La `idempotency_key` sirve para **reintentar la misma validación** si falla la red: genérala una vez por envío y reutilízala en el reintento.

## Paso 4. Combinarlo con rate limiting

Turnstile dice «es una persona»; no dice «esta persona no está abusando». Pon también una [regla de rate limiting](rate-limiting.md) en `/api/contacto`: frena a quien resuelve desafíos a mano o con servicios de terceros, y protege el `siteverify` de volúmenes absurdos.

## Paso 5. Probar sin desafíos reales

Turnstile tiene claves de prueba documentadas ([testing](https://developers.cloudflare.com/turnstile/troubleshooting/testing/), página del 05-11-2026):

| Clave del sitio | Comportamiento |
| --- | --- |
| `1x00000000000000000000AA` | Siempre pasa (visible) |
| `2x00000000000000000000AB` | Siempre falla (visible) |
| `1x00000000000000000000BB` | Siempre pasa (invisible) |
| `2x00000000000000000000BB` | Siempre falla (invisible) |
| `3x00000000000000000000FF` | Fuerza un desafío interactivo |

| Clave secreta | Comportamiento |
| --- | --- |
| `1x0000000000000000000000000000000AA` | Siempre pasa |
| `2x0000000000000000000000000000000AA` | Siempre falla |
| `3x0000000000000000000000000000000AA` | Devuelve «token ya usado» |

- Con las claves de prueba, el token de prueba es `XXXX.DUMMY.TOKEN.XXXX` y `siteverify` devuelve como `hostname` `example.com`: en staging, añade `example.com` a tus hostnames permitidos solo mientras pruebas.
- Usa las claves de prueba en local y en tests automáticos; nunca en producción.

## Cómo comprobarlo

1. Envía el formulario desde el navegador: debe funcionar.
2. Envíalo con `curl` sin token:

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" -X POST https://www.example.com/api/contacto --form-string email=prueba --form-string mensaje=hola
   ```

   Esperado: `400` o `403`, nunca `200`.
3. Reenvía dos veces el mismo token (cópialo de las herramientas del navegador): la segunda vez debe fallar.
4. En **Turnstile** › tu widget › **Analytics**, revisa la tasa de resolución y de fallos.

## Lo que no hace

- **No es autenticación**: no sabe quién es el usuario.
- **No frena el abuso por volumen** de personas reales: para eso, [rate limiting](rate-limiting.md).
- **No sustituye a la validación de entrada** del formulario ([checklist](../worker-en-produccion.md#9-validación-de-entrada)).

## Anexo: disponibilidad por plan

Turnstile tiene sus propios planes, independientes del plan de la zona.

| Función | Free | Enterprise |
| --- | --- | --- |
| Desafíos | Ilimitados | Ilimitados |
| Widgets | Hasta 20 | Ilimitados |
| Hostnames por widget | 10 | 200 |
| Cualquier hostname (*Any hostname*) | No | Sí |
| Analítica | 7 días | 30 días |
| Ephemeral IDs | No | Sí |
| Sin marca de Cloudflare (*Offlabel*) | No | Sí |

Fuente: [Turnstile: planes](https://developers.cloudflare.com/turnstile/plans/) (página del 01-12-2026). Comprobado el 08-12-2026. Comparativa general en el [anexo de planes](../anexo-planes.md).

</details>

## Fuentes

- [Turnstile](https://developers.cloudflare.com/turnstile/)
- [Validación en servidor](https://developers.cloudflare.com/turnstile/get-started/server-side-validation/)
- [Modos del widget](https://developers.cloudflare.com/turnstile/concepts/widget/)
- [Pruebas](https://developers.cloudflare.com/turnstile/troubleshooting/testing/)
- [Planes](https://developers.cloudflare.com/turnstile/plans/)
- [Terraform](https://developers.cloudflare.com/turnstile/get-started/widget-management/terraform/)

Todo comprobado el 08-12-2026.
