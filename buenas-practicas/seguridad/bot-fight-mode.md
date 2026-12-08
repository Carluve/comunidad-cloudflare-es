# Cómo activar Bot Fight Mode y Super Bot Fight Mode

> **En una frase:** Frenar el tráfico automatizado conocido en todo tu dominio, sin escribir reglas.

```mermaid
flowchart TD
    Q{"¿Tienes una API o una app móvil?"}
    Q -- "No" --> B["Bot Fight Mode (Free)"]
    Q -- "Sí, plan Pro o superior" --> S["Super Bot Fight Mode con excepciones"]
    Q -- "Sí, plan Free" --> R["Rate limiting y Turnstile"]
```

**Qué es y para qué sirve.** Cloudflare da a cada petición una idea de si viene de una persona o de un programa (un *bot*). Con esa señal puedes desafiar o bloquear el tráfico automatizado malo (raspado, fuerza bruta, compras con scripts) sin tocar tu código. Hay tres productos: **Bot Fight Mode** (Free, un interruptor), **Super Bot Fight Mode** (Pro y Business, acciones por grupo y excepciones) y **Bot Management** · *Enterprise* (una [puntuación de bot](../../CONCEPTOS.md#bot-score) de 1 a 99 para tus propias reglas).

**Lo esencial**

1. Si tienes API o app móvil, no actives Bot Fight Mode: no admite excepciones.
2. En Pro o superior, usa Super Bot Fight Mode y empieza en desafío.
3. Revisa los eventos antes de bloquear.

Comprobado en la documentación oficial el **08-12-2026**. La disponibilidad por plan está en el [anexo](#anexo-disponibilidad-por-plan), al final.

<details>
<summary><strong>Detalle</strong>: paso a paso, API, Terraform, excepciones y casos límite</summary>

**Qué consigues:** que Cloudflare desafíe o bloquee el tráfico automatizado conocido en toda tu zona sin escribir reglas, y saber cuándo **no** activarlo porque rompería tu API o tu app móvil.

## Antes de empezar

- El hostname tiene que estar **en una zona tuya** con el tráfico **proxied**. Si tu Worker está en `*.workers.dev`, primero [ponle dominio propio](../worker-en-produccion.md#1-dominio-propio-en-lugar-de-workersdev).
- Haz inventario de **quién te llama sin navegador**: tu app móvil, integraciones de socios, *webhooks* entrantes, monitores de disponibilidad, tu propio CI. Son los que más sufren.
- Para API o Terraform: un token con permiso de edición de **Bot Management** sobre la zona (comprueba el nombre exacto del permiso en tu panel).

## Qué variante tienes

| Variante | Qué hace | Excepciones | Disponibilidad |
| --- | --- | --- | --- |
| **Bot Fight Mode (BFM)** | Desafía las peticiones que coinciden con patrones de bots conocidos, en toda la zona | **No.** No se puede saltar con custom rules, Page Rules ni *Skip/Bypass/Allow* | Free (ver [anexo](#anexo-disponibilidad-por-plan)) |
| **Super Bot Fight Mode (SBFM)** | Acciones por grupo: *Definitely automated*, *Likely automated* y *Verified bots* | Sí: custom rule con acción *Skip* | Pro y Business (y Enterprise sin el complemento de Bot Management) |
| **Bot Management** · *Enterprise* | Puntuación de 1 a 99 por petición (`cf.bot_management.score`) para usar en tus propias reglas | Las que escribas | Complemento de Enterprise |

Fuentes: [Bot Fight Mode](https://developers.cloudflare.com/bots/get-started/bot-fight-mode/) (página del 03-08-2026), [Super Bot Fight Mode](https://developers.cloudflare.com/bots/get-started/super-bot-fight-mode/), [Bot Management](https://developers.cloudflare.com/bots/get-started/bot-management/) (04-11-2026), [plan Free de bots](https://developers.cloudflare.com/bots/plans/free/).

## Qué verás en el panel

Todo está en tu zona › **Security** › **Settings**, filtrando por **Bot traffic**. La navegación de **Security** es ahora: *Overview*, *Analytics*, *Account Abuse Protection*, *Web assets*, *Security rules* y *Settings*.

En **Free** verás el interruptor **Bot fight mode**; en **Pro y Business**, **Super Bot Fight Mode**. Las zonas con **Bot Management** de Enterprise no ven ninguno de los dos: ven **Bot management** con el estado *Always active* ([Bot Management for Enterprise](https://developers.cloudflare.com/bots/plans/bm-subscription/)). Eso pasa también con una zona Free si está dentro de una cuenta con Bot Management Enterprise.

![Security, Settings, filtro Bot traffic, en una cuenta con Bot Management Enterprise: AI Crawler and Agent access policies, AI Labyrinth y Bot management en estado Always active](../../img/capturas/dash-bots.png)

*Panel de una cuenta con Bot Management Enterprise (aunque la zona pone free, la cuenta tiene Bot Management Enterprise); en Free verás el interruptor Bot fight mode.*

![Aviso amarillo Previous bot protections are still active, con el botón Disable previous bot protections](../../img/capturas/dash-bots-aviso.png)

*Panel de una cuenta con Bot Management Enterprise (aunque la zona pone free, la cuenta tiene Bot Management Enterprise); en Free verás el interruptor Bot fight mode. Solo lo verás con Bot Management Enterprise. Léelo: Bot Management puntúa pero no bloquea por sí solo, así que no desactives las protecciones previas sin haber creado antes las custom rules de abajo.*

Otros ajustes que salen en esa lista:

| Ajuste | Qué hace | Plan |
| --- | --- | --- |
| **AI Crawler and Agent access policies** | Qué pueden hacer los rastreadores de IA y los agentes personales en tu sitio. Antes se llamaba *Configure AI bot policies* (changelog del 04-11-2026) | Bloquear rastreadores de IA: todos los planes |
| **AI Labyrinth** (beta) | Mete a los rastreadores de IA que no respetan las normas en un laberinto de páginas generadas, con enlaces *nofollow* que las personas no ven | Todos los planes |
| **Challenge passage** | Cuánto dura el pase de una persona que ya resolvió un desafío | No lo hemos comprobado por plan |
| **Precursor** | JavaScript en el navegador que detecta bots por sesión, no por petición; empieza en *Off* | Desplegándose a todos los clientes desde el 13-07-2026 |
| **Cloudflare managed ruleset** | Aparece también aquí porque tiene reglas etiquetadas como bots. Ver la [guía de managed rules](activar-managed-rules.md) | — |

Fuentes: [reglas personalizadas de bots y ajustes integrados](https://developers.cloudflare.com/bots/additional-configurations/custom-rules/), [changelog de bots](https://developers.cloudflare.com/changelog/product/bots/), [motores de detección](https://developers.cloudflare.com/bots/concepts/bot-detection-engines/) (05-11-2026).

### Bot Management · *Enterprise*: las reglas que sustituyen a las protecciones previas

Las tres reglas base de la documentación ([desafiar bots malos](https://developers.cloudflare.com/waf/custom-rules/use-cases/challenge-bad-bots/)), en **Security rules › Create rule › Custom rules**:

1. `(cf.bot_management.verified_bot)` → *Skip* de las demás custom rules (buscadores y monitores conocidos).
2. `(cf.bot_management.score eq 1)` → *Block*.
3. `(cf.bot_management.score gt 1 and cf.bot_management.score lt 30)` → *Managed Challenge*.

Con una API o una app móvil, acótalas por ruta para no desafiar a tus propios clientes.

## Cuándo no activar Bot Fight Mode

- **Tienes una API pública o una app móvil** que llama a la misma zona. BFM puede desafiar ese tráfico y no hay forma de crear una excepción. La documentación lo avisa expresamente.
- **Tu origen va por Cloudflare Tunnel con WebSockets** y no puedes comprobarlo antes en staging.

Alternativas:

- **Pro o superior:** Super Bot Fight Mode, que sí admite excepciones.
- **Free con API:** deja BFM apagado y usa [rate limiting](rate-limiting.md) en las rutas sensibles y [Turnstile](turnstile-formulario.md) en los formularios.
- **Mueve la API a otra zona** (por ejemplo, `api.example.net`) para activar BFM solo en la web. Es más trabajo, pero separa riesgos (opinión).

## Paso 1. Bot Fight Mode (plan Free)

### En el panel

1. Entra en tu zona › **Security** › **Settings**.
2. Filtra por **Bot traffic**.
3. Activa **Bot fight mode**.

Al activarlo, también se activan las **JavaScript Detections**, que no se pueden desactivar mientras BFM esté activo.

### Por API

```bash
# Lee primero la configuración actual: el PUT sustituye la configuración de bots de la zona
curl "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/bot_management" \
  --header "Authorization: Bearer $CLOUDFLARE_API_TOKEN"

curl "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/bot_management" \
  --request PUT \
  --header "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  --json '{ "fight_mode": true }'
```

Endpoint: [Update zone Bot Management config](https://developers.cloudflare.com/api/resources/bot_management/methods/update/) (`PUT /zones/{zone_id}/bot_management`, campo `fight_mode`).

### Con Terraform

```hcl
resource "cloudflare_bot_management" "this" {
  zone_id    = var.zone_id
  fight_mode = true
}
```

Sintaxis del proveedor v5 (comprobada en la documentación del recurso para la v5.30.0, 08-12-2026).

## Paso 1 (alternativa). Super Bot Fight Mode (Pro y Business)

Si vienes de BFM, **apágalo** al pasar a SBFM.

### Empieza en modo prueba

SBFM no tiene acción *Log*. El paso de prueba es **Managed Challenge**, que deja pasar a las personas y frena a los scripts:

| Grupo | Primera semana | Después | Nota |
| --- | --- | --- | --- |
| *Definitely automated* (puntuación 1) | Managed Challenge | Block | Con Tunnel y WebSockets, déjalo en **Allow** o verás `websocket: bad handshake` |
| *Likely automated* (2-29) | Allow | Managed Challenge | Solo Business y superiores |
| *Verified bots* | Allow | Allow | Buscadores, monitores conocidos |

Valores inspirados en la recomendación oficial para el login ([proteger contra el robo de cuentas](https://developers.cloudflare.com/use-cases/solutions/stop-account-takeover-attacks/)): *Definitely automated* en Managed Challenge y después Block, *Likely automated* en Managed Challenge y *Verified bots* en Allow. Las acciones se aplican a **toda la zona**: no hay rutas.

### En el panel

1. Zona › **Security** › **Settings** › filtra por **Bot traffic**.
2. Configura **Super Bot Fight Mode**: acción por grupo.
3. Opciones: **Static resource protection** (desactivada salvo que la necesites, puede bloquear tráfico legítimo), **JavaScript Detections** y **Optimize for WordPress** si aplica.

### Con Terraform

```hcl
resource "cloudflare_bot_management" "this" {
  zone_id                         = var.zone_id
  sbfm_definitely_automated       = "managed_challenge" # luego "block"
  sbfm_likely_automated           = "allow"             # Business: luego "managed_challenge"
  sbfm_verified_bots              = "allow"
  sbfm_static_resource_protection = false
  enable_js                       = true
}
```

## Paso 2. Revisar qué ha frenado

1. **Security** › **Analytics** › **Events**.
2. Filtra por **Service** = *Bot Fight Mode* (o *Super Bot Fight Mode*) y por tu hostname.
3. Agrupa por ruta, *user agent* y ASN. Busca tu app, tus socios y tu CI.

## Paso 3. Excepciones (solo SBFM)

Una custom rule con acción **Skip** que salta Super Bot Fight Mode para el tráfico legítimo automatizado. Hazla estrecha:

```txt
(starts_with(http.request.uri.path, "/api/") and len(http.request.headers["x-app-version"]) > 0)
```

- En el panel: **Security rules** › **Create rule** › **Custom rules** › acción *Skip* › marca **Super Bot Fight Mode**.
- Una cabecera de tu app no es un secreto: úsala para separar tráfico, no para autenticar. Para autenticar máquinas, mira mTLS o [service tokens de Access](access-panel-admin.md#paso-4-acceso-de-máquinas-con-service-tokens).
- **Con BFM no hay excepciones posibles.**

## Cómo comprobarlo

1. Desde tu máquina, un `curl` sin cabeceras de navegador contra una página de tu sitio:

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" https://www.example.com/
   ```

   Con SBFM en Managed Challenge o Block para *Definitely automated*, verás un `403` o la página del desafío. No siempre: depende de la puntuación que reciba tu petición.
2. En **Security Events** aparece tu petición con el servicio correspondiente.
3. Abre la web en un navegador normal: debe cargar sin desafío.
4. Prueba tu app móvil y tus integraciones en staging antes de producción.

## Lo que no hace

- **No sustituye al rate limiting**: un bot que se comporta como un navegador pasa. Combina con [rate limiting](rate-limiting.md).
- **No protege formularios concretos**: para eso, [Turnstile](turnstile-formulario.md).
- **No distingue rutas** (BFM y SBFM son de zona entera). Para lógica por ruta necesitas Bot Management · *Enterprise* y reglas con `cf.bot_management.score`.

## Lo que no está claro en la documentación

Dos páginas oficiales se contradicen sobre las **IP Access rules**: la de [Bot Fight Mode](https://developers.cloudflare.com/bots/get-started/bot-fight-mode/) dice que BFM puede seguir actuando si tienes IP Access rules, salvo que una de ellas coincida antes; la de [falsos positivos](https://developers.cloudflare.com/bots/troubleshooting/false-positives/) (15-04-2026) dice que BFM se desactiva si existe cualquier IP Access rule. Si usas IP Access rules, comprueba en Security Events si BFM está actuando.

## Anexo: disponibilidad por plan

| Función | Free | Pro | Business | Enterprise |
| --- | --- | --- | --- | --- |
| Bot Fight Mode | Sí | Ver nota | Ver nota | Ver nota |
| Super Bot Fight Mode | No | Sí | Sí | Sí, sin el complemento de Bot Management (equivale a Business) |
| Grupo *Likely automated* en SBFM | No | No | Sí | Sí |
| Excepciones (custom rule *Skip*) | No (BFM no admite) | Sí | Sí | Sí |
| JavaScript Detections | Automáticas con BFM | Opcional | Opcional | Opcional |
| Bot Management (puntuación 1-99) | No | No | No | Complemento |

Nota: unas páginas oficiales presentan Bot Fight Mode como la opción de Free y otras como disponible en todos los planes; lo seguro es que, si pasas a SBFM, hay que apagar BFM, y que las zonas con Bot Management Enterprise no ven ni BFM ni SBFM. Fuentes: [Bot Fight Mode](https://developers.cloudflare.com/bots/get-started/bot-fight-mode/), [Super Bot Fight Mode](https://developers.cloudflare.com/bots/get-started/super-bot-fight-mode/), [planes de bots](https://developers.cloudflare.com/bots/plans/). Comprobado el 08-12-2026. Comparativa general en el [anexo de planes](../anexo-planes.md).

</details>

## Fuentes

- [Plan Free de bots](https://developers.cloudflare.com/bots/plans/free/)
- [Bot Management for Enterprise](https://developers.cloudflare.com/bots/plans/bm-subscription/)
- [Changelog de bots](https://developers.cloudflare.com/changelog/product/bots/)
- [Desafiar bots malos con custom rules](https://developers.cloudflare.com/waf/custom-rules/use-cases/challenge-bad-bots/)
- [Bot Fight Mode](https://developers.cloudflare.com/bots/get-started/bot-fight-mode/)
- [Super Bot Fight Mode](https://developers.cloudflare.com/bots/get-started/super-bot-fight-mode/)
- [Bot Management](https://developers.cloudflare.com/bots/get-started/bot-management/)
- [Falsos positivos](https://developers.cloudflare.com/bots/troubleshooting/false-positives/)
- [Security features interoperability](https://developers.cloudflare.com/waf/feature-interoperability/)
- [API: bot management](https://developers.cloudflare.com/api/resources/bot_management/methods/update/)
- [Proteger contra el robo de cuentas](https://developers.cloudflare.com/use-cases/solutions/stop-account-takeover-attacks/) (página de solución; resume las páginas de producto, así que no la contamos como fuente independiente)

Todo comprobado el 08-12-2026.
