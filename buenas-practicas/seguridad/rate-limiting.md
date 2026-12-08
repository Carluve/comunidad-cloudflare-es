# Cómo poner rate limiting a login, registro y endpoints caros

> **En una frase:** Limitar cuántas peticiones puede hacer un mismo cliente a una ruta sensible, como el login.

```mermaid
flowchart LR
    C["Cliente"] --> R{"¿Más de 10 peticiones por minuto?"}
    R -- "No" --> W["Tu Worker u origen"]
    R -- "Sí" --> B["Desafío o bloqueo"]
```

**Qué es y para qué sirve.** Una regla de [rate limiting](../../CONCEPTOS.md#rate-limiting) cuenta las peticiones que hace cada cliente (normalmente, cada IP) a una ruta y, si pasan de un umbral en un periodo, las desafía o las bloquea durante un rato. Sirve para frenar la fuerza bruta en el login, el *scraping* y el abuso de endpoints que te cuestan dinero.

> **Ojo en Free: solo hay una regla y puede que ya esté ocupada.** En Free la detección de credenciales filtradas viene activada, y el panel ofrece desplegar la plantilla «Leaked credential check» como regla de rate limiting (bloquea a la IP que envía contraseñas filtradas). Si la desplegaste, ya has gastado tu única regla: para limitar el login tendrás que editarla (o sustituirla) o pasar a Pro (2 reglas). Fuente: [leaked credentials, primeros pasos](https://developers.cloudflare.com/waf/detections/leaked-credentials/get-started/).

![Panel de Cloudflare en una zona Free: Security rules con Custom rules 0 de 5 y Rate limiting rules 1 de 1, ocupada por la regla Leaked credential check](../../img/capturas/dash-rate-limiting.png)

*Zona Free dentro de una cuenta Enterprise, Security › Security rules (08-12-2026). Los límites coinciden con la documentación del plan Free: 5 custom rules y 1 regla de rate limiting. Mira los contadores: **Custom rules 0/5** y **Rate limiting rules 1/1** con el aviso amarillo; la única regla la ocupa «Leaked credential check».*

**Lo esencial**

1. Elige la ruta más sensible: login, registro o un endpoint caro.
2. Crea la regla en desafío la primera semana.
3. Revisa a quién frenaría y ajusta el umbral.
4. Pasa a bloqueo. Para cuotas por usuario, usa el binding del Worker.

Comprobado en la documentación oficial el **08-12-2026**. La disponibilidad por plan está en el [anexo](#anexo-disponibilidad-por-plan), al final.

<details>
<summary><strong>Detalle</strong>: paso a paso, API, Terraform, excepciones y casos límite</summary>

**Qué consigues:** limitar cuántas peticiones puede hacer un mismo cliente a una ruta sensible en un periodo, para frenar la fuerza bruta, el *scraping* y el abuso de endpoints caros (por ejemplo, los que llaman a un modelo de IA), antes de que lleguen a tu Worker u origen.

## Antes de empezar

- El hostname tiene que estar **en una zona tuya** con el tráfico **proxied**.
- Elige **qué rutas** limitar: login, registro, recuperación de contraseña, formularios públicos y cualquier endpoint que te cueste dinero por llamada.
- Mira **cuántas reglas te deja tu plan** (en Free, una sola, y comprueba que no esté ya ocupada por la plantilla de credenciales filtradas): empieza por la ruta que más daño haría.
- Para API o Terraform: un token con permiso **Zone › WAF › Edit** (Zone WAF Write) limitado a la zona.

## Regla de zona o binding del Worker

| | Rate limiting rules (zona) | Binding de Rate Limiting (Worker) |
| --- | --- | --- |
| Dónde actúa | Antes de tu código, en la fase `http_ratelimit` | Dentro de tu código |
| Clave de conteo | IP (más características en Enterprise) | La que tú elijas: usuario, clave de API, *tenant* |
| Bueno para | Login, formularios, frenar a una IP | Cuotas por cliente o por usuario autenticado |
| Coste | Incluido en el plan (número de reglas limitado) | Incluido en Workers; el conteo es local a cada ubicación |

Recomendación: usa **las dos**. La regla de zona frena el volumen bruto antes de que te cueste CPU; el binding aplica la cuota de negocio por usuario. Para el binding, mira la [documentación](https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/) (periodo de 10 o 60 s y conteo local a cada ubicación, así que no es un contador global exacto) y no uses la IP como clave si tus usuarios comparten salida.

## Paso 1. Crear la regla en modo prueba

**En qué modo probar.** La acción *Log* es solo de Enterprise ([acciones del Ruleset Engine](https://developers.cloudflare.com/ruleset-engine/rules-language/actions/), 23-04-2026). Fuera de Enterprise, prueba con **Managed Challenge**: las personas pasan el desafío, los scripts no. Ojo: en Free, Pro y Business, una regla con acción de desafío necesita `mitigation_timeout: 0` por API.

**Cifras de partida.** En las [buenas prácticas oficiales](https://developers.cloudflare.com/waf/rate-limiting-rules/best-practices/) (página del 23-10-2026) los ejemplos usan entre 4 y 10 peticiones por minuto y por IP; el de *credential stuffing* cuenta solo los intentos fallidos (respuestas 401 y 403) con una expresión de conteo, que requiere Business o superior. Aquí usamos 10 peticiones por minuto como punto de partida (opinión). En Free el periodo y el bloqueo son de 10 segundos, así que ajusta la cifra (por ejemplo, 5 peticiones cada 10 s).

### En el panel

1. Zona › **Security rules** › **Create rule** › **Rate limiting rules**.
2. Nombre: `Login: límite por IP`.
3. **If incoming requests match**: *URI Path* *equals* `/api/auth/login`. Desde Business puedes añadir *Request Method* *equals* `POST`.
4. **With the same characteristics**: *IP* (en Business y Enterprise, *IP with NAT support* si muchos usuarios comparten salida).
5. **When rate exceeds**: 10 peticiones por 1 minuto (o lo que permita tu plan).
6. **Then take action**: *Managed Challenge* la primera semana.
7. **For duration**: 1 minuto.
8. **Deploy**.

### Por API

Si la fase ya tiene un ruleset, añade la regla con `POST .../rulesets/$RULESET_ID/rules`. Si no existe (un `GET` al *entrypoint* devuelve 404), créalo:

```bash
curl "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/rulesets/phases/http_ratelimit/entrypoint" \
  --header "Authorization: Bearer $CLOUDFLARE_API_TOKEN"

curl "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/rulesets/$RULESET_ID/rules" \
  --request POST \
  --header "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  --json '{
    "description": "Login: límite por IP",
    "expression": "(http.request.uri.path eq \"/api/auth/login\")",
    "action": "managed_challenge",
    "ratelimit": {
      "characteristics": ["cf.colo.id", "ip.src"],
      "period": 60,
      "requests_per_period": 10,
      "mitigation_timeout": 0
    }
  }'
```

- `cf.colo.id` (identificador de la ubicación de Cloudflare que recibe la petición) es obligatorio en las características: el conteo se hace por ubicación.
- No uses `PUT` sobre el *entrypoint* si ya tienes reglas: **reemplaza todas** las de la fase.

### Con Terraform

```hcl
resource "cloudflare_ruleset" "rate_limit" {
  zone_id = var.zone_id
  name    = "Rate limiting"
  kind    = "zone"
  phase   = "http_ratelimit"

  rules = [{
    ref         = "login_por_ip"
    description = "Login: límite por IP"
    expression  = "(http.request.uri.path eq \"/api/auth/login\")"
    action      = "block"
    ratelimit = {
      characteristics     = ["cf.colo.id", "ip.src"]
      period              = 60
      requests_per_period = 10
      mitigation_timeout  = 60
    }
  }]
}
```

Sintaxis del proveedor v5 (lista de objetos en `rules`). Terraform asume que controla toda la fase: si ya hay reglas creadas en el panel, impórtalas antes con `cf-terraforming`. Ejemplo completo y validado en la [landing zone](../../landing-zone/terraform/).

## Paso 2. Revisar a quién habría frenado

1. **Security** › **Analytics** › **Events**, filtra por **Service** = *Rate limiting rules* y por la regla.
2. Mira las IP y ASN que saltan: ¿son tus usuarios detrás de una oficina o de un operador móvil, o son scripts?
3. Si ves usuarios legítimos, sube el umbral o cambia la característica (*IP with NAT support*, o una cabecera o cookie en Enterprise con Advanced Rate Limiting).

Puede que pasen **algunas peticiones de más** antes de que la regla empiece a actuar: la documentación avisa de un retraso de hasta unos segundos en actualizar los contadores. No diseñes el límite como si fuera exacto.

## Paso 3. Excepciones

- **Tu propio Worker en la misma zona**: las subrequests de un Worker a un hostname de la misma zona pueden contar dos veces. Exclúyelas, como indica la [resolución de problemas oficial](https://developers.cloudflare.com/waf/rate-limiting-rules/troubleshooting/), añadiendo a la expresión `and (cf.worker.upstream_zone == "" or cf.worker.upstream_zone != "example.com")`.
- **Monitores y socios**: mejor una custom rule *Skip* estrecha (fase anterior) que subir el límite para todos. Recuerda que *Skip* en una custom rule puede saltar también el rate limiting.
- **Cache**: desde Business, puedes excluir del conteo las respuestas servidas desde la caché.

## Paso 4. Pasar a bloqueo

Cuando la semana en *Managed Challenge* esté limpia, cambia la acción a **Block** y pon la duración (`mitigation_timeout`) que quieras. La respuesta por defecto es un `429`; desde Pro puedes personalizarla (código entre 400 y 499).

## Cómo comprobarlo

```bash
# Solo contra tu propio dominio y en una ruta de prueba
for i in $(seq 1 15); do
  curl -s -o /dev/null -w "%{http_code}\n" -X POST https://app.example.com/api/auth/login
done
```

Tras superar el umbral verás `429` (Block) o la página del desafío. En **Security Events** aparecerá el evento con la regla.

## Lo que no hace

- **No identifica usuarios**: cuenta por IP (y por lo que tu plan permita). Las cuotas por usuario van en el Worker.
- **No para un ataque distribuido** desde miles de IP con pocas peticiones cada una: para eso están la protección DDoS (siempre activa) y la gestión de bots ([Bot Fight Mode](bot-fight-mode.md)).
- **No sustituye a Turnstile** en formularios: combínalos ([Turnstile](turnstile-formulario.md)).

## Anexo: disponibilidad por plan

| Función | Free | Pro | Business | Enterprise | Enterprise + Advanced Rate Limiting |
| --- | --- | --- | --- | --- | --- |
| Número de reglas | 1 | 2 | 5 | 100 (según contrato; hace falta tener seguridad de aplicaciones en el contrato) | 100 |
| Campos en la expresión | Ruta, bot verificado | + Host, URI, URI completa, query | + Método, IP de origen, User-Agent | + Cabeceras, campos de Bot Management | + Campos del cuerpo |
| Características de conteo | IP | IP | IP, IP con NAT | IP, IP con NAT | Muchas (cabeceras, cookie, ASN, JA3/JA4, JSON…) |
| Periodo de conteo | 10 s | Hasta 1 min | Hasta 10 min | Hasta 65 535 s | Hasta 65 535 s |
| Duración del bloqueo | 10 s | Hasta 1 h | Hasta 1 día | 1 día (personalizable por API) | 1 día (personalizable por API) |
| Excluir respuestas de caché | No | No | Sí | Sí | Sí |
| Expresión de conteo personalizada | No | No | Sí | Sí | Sí |
| Respuesta personalizada (Block) | No | Sí | Sí | Sí | Sí |
| Acción *Log* | No | No | No | Sí | Sí |
| Throttle con Block | No | No | No | Sí | Sí |
| Conteo por complejidad | No | No | No | No | Sí |

Fuentes: [Rate limiting rules: availability](https://developers.cloudflare.com/waf/rate-limiting-rules/#availability); respuesta personalizada desde Pro según [crear en el panel](https://developers.cloudflare.com/waf/rate-limiting-rules/create-zone-dashboard/) (03-08-2026); acción *Log* según [acciones](https://developers.cloudflare.com/ruleset-engine/rules-language/actions/). Comprobado el 08-12-2026. Comparativa general en el [anexo de planes](../anexo-planes.md).

</details>

## Fuentes

- [Rate limiting rules](https://developers.cloudflare.com/waf/rate-limiting-rules/) y sus [parámetros](https://developers.cloudflare.com/waf/rate-limiting-rules/parameters/)
- [Resolución de problemas](https://developers.cloudflare.com/waf/rate-limiting-rules/troubleshooting/), [acciones del Ruleset Engine](https://developers.cloudflare.com/ruleset-engine/rules-language/actions/)
- [Crear por API](https://developers.cloudflare.com/waf/rate-limiting-rules/create-api/), [buenas prácticas](https://developers.cloudflare.com/waf/rate-limiting-rules/best-practices/)
- [Terraform: rate limiting rules](https://developers.cloudflare.com/terraform/additional-configurations/rate-limiting-rules/)
- [Security features interoperability](https://developers.cloudflare.com/waf/feature-interoperability/)
- [Rate Limiting binding de Workers](https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/)

Todo comprobado el 08-12-2026.
