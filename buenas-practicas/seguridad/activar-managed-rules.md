# Cómo activar las WAF Managed Rules

> **En una frase:** Activar las reglas del WAF que mantiene Cloudflare para frenar ataques conocidos a tu web.

```mermaid
flowchart LR
    A["Activar en modo registro"] --> R["Revisar una semana"]
    R --> E["Crear excepciones"]
    E --> B["Pasar a bloqueo"]
    B --> V["Vigilar los eventos"]
```

**Qué es y para qué sirve.** Las [managed rules](../../CONCEPTOS.md#managed-rules) son listas de reglas del [WAF](../../CONCEPTOS.md#waf) que escribe y actualiza el equipo de seguridad de Cloudflare: reconocen ataques conocidos (inyección SQL, XSS, fallos de WordPress, CVE recientes) y los paran antes de que lleguen a tu app. Tú no escribes las reglas; decides cuáles se aplican y con qué acción.

**Si tu zona es Free, no hay nada que activar.** En Free ya funciona el *Free Managed Ruleset*, un subconjunto de reglas de alto impacto que Cloudflare despliega por defecto y que no se puede configurar. En el panel lo vimos en **Security › Settings** (filtro *Web application exploits*) como «Cloudflare managed ruleset» con el estado **Always active**, y en **Security › Security rules** la sección *Managed rules* sale vacía con un botón **Upgrade plan**: desplegar y ajustar reglas gestionadas a mano (el Cloudflare Managed Ruleset completo, OWASP, excepciones, cambiar acciones) es **de pago, desde Pro**. Esta guía es para zonas Pro o superiores. Fuentes: [WAF, primeros pasos](https://developers.cloudflare.com/waf/get-started/) («The Free Managed Ruleset is deployed by default on Free plans») y [disponibilidad de Managed Rules](https://developers.cloudflare.com/waf/managed-rules/#availability).

![Panel de Cloudflare en una zona Free: Security, Settings, filtro Web application exploits, con Cloudflare managed ruleset en estado Always active](../../img/capturas/dash-waf-managed-rules.png)

*Zona Free dentro de una cuenta Enterprise, Security › Settings, filtro **Web application exploits** (08-12-2026). Mira la columna **Status**: «Always active», sin interruptor. Cuadra con la documentación (en Free el conjunto gratuito viene desplegado por defecto); lo que no hemos podido comprobar es si una zona Free de una cuenta Free muestra la fila con este mismo nombre.*

**Lo esencial** (Pro o superior)

1. Actívalas primero en modo registro (Log, · *Enterprise*) o en desafío.
2. Revisa durante una semana qué habrían frenado.
3. Crea excepciones estrechas para el tráfico legítimo.
4. Pasa a la acción por defecto y vigila los eventos.

Comprobado en la documentación oficial y en el panel el **08-12-2026**. La disponibilidad por plan está en el [anexo](#anexo-disponibilidad-por-plan), al final.

<details>
<summary><strong>Detalle</strong>: paso a paso, API, Terraform, excepciones y casos límite</summary>

**Qué consigues:** que las reglas que mantiene el equipo de seguridad de Cloudflare (inyección SQL, XSS, vulnerabilidades conocidas de CMS y frameworks, CVE recientes) filtren el tráfico de tu hostname antes de que llegue a tu Worker u origen, empezando en modo observación para no romper nada.

## Antes de empezar

- El hostname tiene que estar **en una zona tuya**, con el tráfico pasando por Cloudflare (proxied). Si tu Worker está en `*.workers.dev`, primero [ponle dominio propio](../worker-en-produccion.md#1-dominio-propio-en-lugar-de-workersdev).
- Conoce tu tecnología: CMS, framework, lenguaje. Las reglas van etiquetadas por tecnología y no todas están activas por defecto.
- Para API o Terraform: un token con permiso **Zone › WAF › Edit** (Zone WAF Write) limitado a la zona.

## Qué hay en Managed Rules

| Ruleset | Qué hace | Opinión |
| --- | --- | --- |
| **Cloudflare Managed Ruleset** | Reglas propias de Cloudflare, actualizadas con frecuencia, incluidas las de vulnerabilidades nuevas | El que hay que activar siempre |
| **Cloudflare OWASP Core Ruleset** | Implementación de OWASP ModSecurity CRS con puntuación: cada regla suma puntos y se actúa al pasar un umbral | Activar con cuidado: más falsos positivos |
| **Free Managed Ruleset** | Subconjunto para vulnerabilidades de alto impacto | Activo por defecto en Free, sin configuración posible |
| **Sensitive Data Detection** · *Enterprise* | Detecta datos sensibles en las respuestas | — |

La propia documentación avisa de que OWASP es propenso a falsos positivos y aporta un beneficio marginal si ya tienes el Cloudflare Managed Ruleset y el attack score. Nuestra recomendación: empieza con el Cloudflare Managed Ruleset; añade OWASP solo si tienes tiempo para ajustarlo.

## Paso 1. Activar en modo observación

La idea es desplegar el ruleset con todas las reglas en acción **Log** unos días, revisar qué habría bloqueado y luego pasar a la acción por defecto.

> **Log en managed rulesets.** La documentación de managed rulesets lista *Log* como acción posible en las sobrescrituras (*overrides*). En **custom rules**, en cambio, la acción *Log* es solo de Enterprise; si en tu panel no aparece *Log* para el ruleset, usa *Managed Challenge* como paso de prueba, que es lo que recomienda la documentación para probar reglas fuera de Enterprise. Compruébalo en tu panel.

### En el panel

1. Entra en tu zona › **Security** › **Settings**.
2. Filtra por **Web application exploits**.
3. Activa **Cloudflare managed ruleset**.
4. Antes de guardar, en la configuración del despliegue cambia la acción de todo el ruleset (*Ruleset action*) a **Log**.
5. Revisa las **etiquetas**: activa las de tu tecnología (por ejemplo, `wordpress`, `php`, `drupal`). Muchas reglas de tecnologías concretas vienen desactivadas por defecto para no generar ruido.
6. **Save** / **Deploy**.

Más tarde puedes volver a la configuración desde **Security rules**, filtrando por **Managed rules**: la regla *Execute* que despliega el ruleset.

### Por API

```bash
curl "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/rulesets/phases/http_request_firewall_managed/entrypoint" \
  --request PUT \
  --header "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  --json '{
    "rules": [
      {
        "action": "execute",
        "expression": "true",
        "description": "Cloudflare Managed Ruleset (en observación)",
        "action_parameters": {
          "id": "efb7b8c949ac4650a09736fc376e9aee",
          "overrides": {
            "action": "log",
            "categories": [
              { "category": "wordpress", "enabled": true }
            ]
          }
        }
      }
    ]
  }'
```

- `efb7b8c949ac4650a09736fc376e9aee` es el ID del Cloudflare Managed Ruleset (documentación oficial, 07-12-2026).
- El `PUT` sobre el *entrypoint* **reemplaza** todas las reglas de la fase. Si ya tienes reglas, primero haz un `GET`, añade la tuya y envía la lista completa.
- Cambia `wordpress` por las etiquetas de tu tecnología, o quita el bloque `categories`.

### Con Terraform

```hcl
resource "cloudflare_ruleset" "managed_waf" {
  zone_id = var.zone_id
  name    = "Managed WAF"
  kind    = "zone"
  phase   = "http_request_firewall_managed"

  rules = [
    {
      action      = "execute"
      expression  = "true"
      description = "Cloudflare Managed Ruleset (en observación)"
      action_parameters = {
        id = "efb7b8c949ac4650a09736fc376e9aee"
        overrides = {
          action = "log"
        }
      }
    }
  ]
}
```

La sintaxis corresponde al proveedor de Terraform de Cloudflare v5 (atributos como listas de objetos). Comprueba la versión de tu proveedor.

## Paso 2. Revisar lo que habría bloqueado

Durante unos días (recomendamos al menos una semana, o un ciclo completo de uso de tu aplicación):

1. **Security** › **Analytics** › pestaña **Events**.
2. Filtra por **Service** = *Managed rules* y por tu hostname.
3. Agrupa por regla (ID y descripción) y por ruta.
4. Para cada regla que salte en tráfico legítimo (tus propios formularios, tu panel, tu API), anota ID, ruta y método.

Útil saber:

- Los datos de eventos pueden estar **muestreados**; mira **Sampled logs** para el detalle de cada petición.
- Puedes exportar hasta 500 eventos en JSON para revisarlos con calma.
- En OWASP, el detalle de la puntuación aparece en **Additional logs** del evento.
- Ver el cuerpo de la petición que disparó la regla (*payload logging*) · *Enterprise*.

## Paso 3. Crear excepciones para los falsos positivos

Una **excepción** (regla *skip*) evita que se evalúen ciertas reglas para ciertas peticiones. Tiene prioridad sobre las sobrescrituras y se evalúa **en orden**: tiene que ir **antes** de la regla *Execute* que quieres saltar.

Hazlas lo más estrechas posible: una ruta, un método y solo las reglas que molestan.

### En el panel

1. **Security rules** › **Create rule** › **Managed rules**.
2. Expresión, por ejemplo: `http.request.uri.path eq "/api/editor" and http.request.method eq "POST"`.
3. Tipo de excepción: *Skip specific rules from a Managed Ruleset* (o el ruleset entero, si no hay más remedio).
4. Deja activado **Log matching requests** para seguir viendo qué se salta.
5. Guarda y comprueba que queda **por encima** de la regla *Execute*.

### Por API (la excepción va primero en la lista)

```json
{
  "rules": [
    {
      "action": "skip",
      "expression": "http.request.uri.path eq \"/api/editor\" and http.request.method eq \"POST\"",
      "description": "Excepción: editor de contenidos",
      "action_parameters": {
        "rules": { "efb7b8c949ac4650a09736fc376e9aee": "<ID_REGLA_1>,<ID_REGLA_2>" }
      },
      "logging": { "enabled": true }
    },
    {
      "action": "execute",
      "expression": "true",
      "action_parameters": { "id": "efb7b8c949ac4650a09736fc376e9aee", "overrides": { "action": "log" } }
    }
  ]
}
```

**OWASP:** como funciona por puntuación, saltar una regla suelta puede no bastar. Para eximir del todo una petición hay que saltar la regla final de puntuación (949110) o todo el ruleset OWASP.

## Paso 4. Pasar a bloqueo

1. Cuando la semana de observación esté limpia (o con sus excepciones), quita la sobrescritura `"action": "log"` para que cada regla use su acción por defecto.
2. Si prefieres ir por partes, deja en *Log* solo las reglas o etiquetas dudosas con sobrescrituras de regla o de etiqueta.
3. Las sobrescrituras de ruleset y de etiqueta **también se aplican a las reglas futuras** que Cloudflare añada. Tenlo en cuenta si dejas todo el ruleset en *Log* «temporalmente».

Cloudflare publica las reglas nuevas primero en acción *Log* durante aproximadamente una semana y luego las pasa a su acción definitiva. Suscríbete al [changelog del WAF (RSS)](https://developers.cloudflare.com/changelog/rss/waf.xml) para enterarte.

### OWASP, si lo activas

- **Paranoia level**: de PL1 a PL4. Por defecto, PL1. Cada nivel añade reglas más agresivas.
- **Umbral de puntuación**: *Low* (60), *Medium* (40, por defecto) o *High* (25). Cuanto más bajo el umbral, más sensible.
- **Acción**: *Block*, *Log*, *Managed Challenge*, *Non-Interactive Challenge*, *Interactive Challenge*.
- Empieza con PL1, umbral *Low* y acción *Log*; ve endureciendo.

## Cómo comprobarlo

1. Prueba una ruta típica de escaneo, solo **en tu propio dominio**:

   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" "https://app.example.com/.env"
   ```

   Con el ruleset en bloqueo y la regla correspondiente activa, deberías ver un `403`. En modo *Log* verás la respuesta normal y un evento en **Security Events**.
2. En **Security** › **Analytics** › **Events**, filtra por **Service** = *Managed rules* y busca tu petición.
3. Revisa los eventos cada semana el primer mes y, después, configura una notificación de picos de eventos.

## Lo que Managed Rules no hace

- **No sustituye a parchear.** Gana tiempo mientras actualizas tu CMS o tu dependencia, pero el arreglo es el parche.
- **No conoce tu lógica de negocio.** La validación de entrada sigue siendo cosa del Worker (ver [checklist](../worker-en-produccion.md#9-validación-de-entrada)).
- **No es rate limiting ni gestión de bots.** Son otras fases (ver [seguridad](README.md)).
- No bloquees países por defecto «por si acaso»: suele romper más de lo que protege. Usa los eventos para decidir.

## Para estar al día

- [Changelog del WAF](https://developers.cloudflare.com/changelog/?product=waf) y su [RSS](https://developers.cloudflare.com/changelog/rss/waf.xml).
- [Cloudflare Radar](https://radar.cloudflare.com/) publica información sobre vulnerabilidades explotadas y la cobertura de las reglas gestionadas de Cloudflare.

## Anexo: disponibilidad por plan

| Función | Free | Pro | Business | Enterprise |
| --- | --- | --- | --- | --- |
| Free Managed Ruleset | Sí (por defecto) | Sí | Sí | Sí |
| Cloudflare Managed Ruleset | No | Sí | Sí | Sí |
| OWASP Core Ruleset | No | Sí | Sí | Sí |
| Sensitive Data Detection | No | No | No | Sí |
| Payload logging | No | No | No | Sí |
| Acción *Log* en custom rules | No | No | No | Sí |
| Attack score | No | No | Sí (un campo) | Sí |

Fuente: [WAF: availability](https://developers.cloudflare.com/waf/) y [Managed Rules: availability](https://developers.cloudflare.com/waf/managed-rules/#availability). Comprobado el 07-12-2026. Comparativa general en el [anexo de planes](../anexo-planes.md).

</details>

## Fuentes

- [WAF Managed Rules](https://developers.cloudflare.com/waf/managed-rules/)
- [Deploy in the dashboard](https://developers.cloudflare.com/waf/managed-rules/deploy-zone-dashboard/)
- [Cloudflare Managed Ruleset](https://developers.cloudflare.com/waf/managed-rules/reference/cloudflare-managed-ruleset/)
- [Cloudflare OWASP Core Ruleset](https://developers.cloudflare.com/waf/managed-rules/reference/owasp-core-ruleset/)
- [WAF exceptions](https://developers.cloudflare.com/waf/managed-rules/waf-exceptions/)
- [Security Events](https://developers.cloudflare.com/waf/analytics/security-events/)
- [Terraform: WAF Managed Rules](https://developers.cloudflare.com/terraform/additional-configurations/waf-managed-rulesets/)
- [Security features interoperability](https://developers.cloudflare.com/waf/feature-interoperability/)
- Opinión y contexto: «Managed Rules y Zero Wire» y «WAF en piloto automático, capa a capa», de Carlos Luengo, en [carlosluengo.com/blog](https://carlosluengo.com/blog/). Ideas adaptadas: el orden de las fases, «las Managed Rules ganan tiempo pero no sustituyen al parche», activar las etiquetas de tu tecnología y la comprobación con `curl` + Security Events.

Todo comprobado el 07-12-2026.
