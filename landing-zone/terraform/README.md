# Terraform de la landing zone

> **En una frase:** Un solo fichero de variables para dejar una cuenta de Cloudflare con miembros, tokens, zona protegida, WAF, Access, Logpush, notificaciones y el token de despliegue de Workers.

```mermaid
flowchart LR
    V["terraform.tfvars<br/>(un fichero por entorno)"] --> R["main.tf"]
    R --> C["cuenta"]
    R --> M["miembros"]
    R --> T["tokens"]
    R --> Z["zona-base"]
    R --> W["waf"]
    R --> A["access"]
    R --> L["logpush"]
    R --> N["notificaciones"]
    R --> K["workers"]
    R --- E[("Estado en R2")]
```

**Qué es y para qué sirve.** Es la versión en código de la [landing zone](../README.md): rellenas [`terraform.tfvars.example`](terraform.tfvars.example), cada bloque se enciende o se apaga con su variable y `terraform plan` te enseña lo que va a pasar antes de tocar nada. Sirve para que una persona que empieza mañana deje la cuenta como recomendamos sin ir pantalla por pantalla.

**Lo esencial**

1. Rellena un `terraform.tfvars` por cuenta y entorno; no lleva secretos.
2. Empieza con zona, WAF y notificaciones; enciende el resto cuando lo necesites.
3. Si la zona o la cuenta ya existen, se **importan**: Terraform no crea otra.
4. `terraform plan`, revisarlo con calma y solo entonces `apply`, siempre desde el pipeline.

Comprobado el **08-12-2026** con **Terraform 1.17.3** y el **proveedor de Cloudflare v5.30.0**: `terraform fmt -check` y `terraform validate` sin errores, y el fichero de ejemplo pasa las validaciones de las variables. **No lo hemos aplicado contra una cuenta real**: revisa siempre el `plan`.

<details>
<summary><strong>Detalle</strong>: módulos, permisos, uso, coste y lo que queda fuera</summary>

## Qué hace cada módulo

| Módulo | Bloque | Crea | Se activa con | Equivalente en el panel |
| --- | --- | --- | --- | --- |
| [`cuenta`](modulos/cuenta/) | [01](../01-cuentas-y-organizacion.md) | Importa la cuenta y fija nombre, **2FA Enforcement** y correo de abusos | `cuenta.gestionar = true` | **Manage account** › **Members** › **2FA Enforcement** |
| [`miembros`](modulos/miembros/) | [02](../02-identidad-y-acceso.md) | Invitaciones con roles de toda la cuenta | `miembros` no vacío | **Manage account** › **Members** › **Invite** |
| [`tokens`](modulos/tokens/) | [02](../02-identidad-y-acceso.md#4-política-de-tokens-de-api) | Tokens de cuenta con permisos mínimos, filtro de IP y caducidad | `tokens` no vacío | **Manage account** › **Account API tokens** › **Create Token** |
| [`zona-base`](modulos/zona-base/) | [04](../04-linea-base-por-zona.md) | Zona (o la importa), Full (strict), TLS 1.2, TLS 1.3, Always Use HTTPS, Automatic HTTPS Rewrites, DNSSEC y Smart Tiered Cache | `zona` distinto de `null` | **SSL/TLS** › **Overview** y **Edge Certificates**; **DNS** › **Settings**; **Caching** › **Tiered Cache** |
| [`waf`](modulos/waf/) | [04](../04-linea-base-por-zona.md#seguridad) | Cloudflare Managed Ruleset en *Log* (Pro o superior), reglas personalizadas y rate limiting del login | `zona` distinto de `null` | **Security** › **Settings** y **Security** › **Security rules** |
| [`access`](modulos/access/) | [05](../05-zero-trust.md) | Políticas reutilizables (equipo y máquinas), aplicaciones *self-hosted* y token de servicio | `access.activar` | **Zero Trust** › **Access controls** › **Applications** / **Policies** / **Service credentials** |
| [`logpush`](modulos/logpush/) | [03](../03-auditoria-y-registros.md#2-logpush-a-r2-o-a-tu-siem) | Bucket de R2, regla de borrado, token limitado al bucket y un trabajo por conjunto | `logpush.activar` | Página **Logpush** › **Create a Logpush job** |
| [`notificaciones`](modulos/notificaciones/) | [03](../03-auditoria-y-registros.md#3-notificaciones) | Webhook y alertas de DDoS HTTP, Universal SSL, presupuesto y, si aplica, Logpush y tokens de servicio | `notificaciones.activar` (por defecto, sí) | **Observability** › **Alerts** › **Platform Notifications** / **Destinations** |
| [`workers`](modulos/workers/) | [06](../06-plataforma-desarrolladores.md) | Token de despliegue para Wrangler y, si quieres, la tienda de Secrets Store | `workers.activar` | **Manage account** › **Account API tokens**; **Secrets Store** |

Cada módulo es plano (sin módulos dentro) y se puede copiar a su propia carpeta con su propio estado cuando el equipo crezca, como recomienda la [guía oficial de Terraform](https://developers.cloudflare.com/terraform/advanced-topics/best-practices/) (ver [decisión D7](../decisiones.md#d7-un-estado-o-varios-y-módulos-o-no)).

## El token que ejecuta Terraform

Va en la variable de entorno `CLOUDFLARE_API_TOKEN`, nunca en un fichero. Dale solo lo que usen los módulos que actives (nombres del panel; en la API, «Edit» es «Write»):

| Módulo | Permisos |
| --- | --- |
| `cuenta`, `miembros` | Account › Account Settings › Edit |
| `tokens`, `logpush`, `workers` | Account › Account API Tokens › Edit |
| `zona-base` | Zone › Zone › Edit, Zone › Zone Settings › Edit, Zone › DNS › Edit (DNSSEC) |
| `waf` | Zone › Zone WAF › Edit |
| `access` | Account › Access: Apps and Policies › Edit, Account › Access: Service Tokens › Edit |
| `logpush` | Account › Workers R2 Storage › Edit, Account › Logs › Edit, Zone › Logs › Edit |
| `notificaciones` | Account › Notifications › Edit |
| `workers` (Secrets Store) | Account › Secrets Store › Edit |

Es un token poderoso: úsalo solo desde el pipeline de infraestructura, con filtro de IP y caducidad. Los nombres exactos de cada permiso están en la [lista oficial](https://developers.cloudflare.com/fundamentals/api/reference/permissions/); comprueba los de Access y DNSSEC en tu panel antes de crearlo ([sin confirmar](../README.md#sin-confirmar)).

## Uso

```bash
cp backend.hcl.example backend.hcl            # bucket del estado y account ID
cp terraform.tfvars.example terraform.tfvars  # el único fichero de variables
export CLOUDFLARE_API_TOKEN=...               # desde tu gestor de secretos
export AWS_ACCESS_KEY_ID=... AWS_SECRET_ACCESS_KEY=...  # token de R2 del estado
# export TF_VAR_webhook_url=...               # si usas webhook

terraform init -backend-config=backend.hcl
terraform plan -out plan.tfplan               # revísalo con calma
terraform apply plan.tfplan                   # mejor desde el pipeline
```

Después del primer `apply`:

1. Pon los `name_servers` en tu registrador (si la zona es nueva).
2. Copia `dnssec_ds` en el registrador cuando la zona ya resuelva por Cloudflare.
3. Guarda los tokens en el gestor de secretos del CI: `terraform output -json tokens` y `terraform output -raw token_wrangler`.
4. Pasada una semana de observación del WAF, pon `waf.accion_managed = null` y vuelve a aplicar.

## Si ya tienes cosas en la cuenta

- **Cuenta:** `cuenta.gestionar = true` la importa con un bloque `import` (no crea otra).
- **Zona:** pon su Zone ID en `zona.id_existente` y se importa.
- **Reglas del WAF y otros rulesets:** Terraform asume que controla toda la fase. Antes de aplicar, genera e importa lo que haya con [cf-terraforming](https://github.com/cloudflare/cf-terraforming) o perderás esas reglas:

```bash
cf-terraforming generate --zone <ZONE_ID> --resource-type cloudflare_ruleset
cf-terraforming import   --zone <ZONE_ID> --resource-type cloudflare_ruleset
```

- **Secrets Store:** solo puede haber una tienda por cuenta y se crea sola cuando un administrador entra en esa página. Si ya existe, impórtala en lugar de poner `secrets_store = true`.

## Coste

| Módulo | Coste |
| --- | --- |
| `cuenta`, `miembros`, `tokens`, `zona-base`, `notificaciones` | Sin coste |
| `waf` | Sin coste añadido: el Cloudflare Managed Ruleset viene con el plan Pro o superior |
| `access` | Zero Trust Free hasta 50 usuarios; luego 7 $ por usuario y mes. Los tokens de servicio no ocupan plaza |
| `logpush` | 25 GB/mes incluidos hacia R2, luego 0,03 $/GB; más R2 (0,015 $/GB-mes en Standard) |
| `workers` | El token, sin coste. Secrets Store está en beta abierta y no hemos encontrado su precio |

Cifras del [anexo de planes](../anexo-planes.md) y de [FUENTES.md](../../FUENTES.md), comprobadas el 08-12-2026.

## Seguridad del estado

- El estado guarda el **valor de los tokens** que crea Terraform y el secreto del token de servicio de Access. El bucket de R2 del estado tiene que ser privado y su token, limitado a ese bucket.
- `.gitignore` excluye `terraform.tfvars`, `backend.hcl` y cualquier `*.tfstate`.
- No hemos comprobado el bloqueo del estado en R2 (`use_lockfile`): evita aplicar desde dos sitios a la vez ([sin confirmar](../README.md#sin-confirmar)).

## Lo que queda fuera a propósito

- **HSTS**: se activa a mano cuando todo lleve semanas estable ([04](../04-linea-base-por-zona.md#hsts-con-cuidado)).
- **El código de los Workers**: lo despliega Wrangler desde CI ([decisión D8](../decisiones.md#d8-quién-manda-en-los-workers-terraform-o-wrangler)).
- **Tunnel y Gateway**: dependen de tu red; ver [05](../05-zero-trust.md).
- **Roles por dominio o grupo de dominios**: en el panel por ahora.
- **Organizations** · *Enterprise*: el recurso `cloudflare_organization` necesita la Global API Key ([limitaciones](https://developers.cloudflare.com/fundamentals/organizations/limitations/)), que no queremos en un pipeline.

</details>

## Fuentes

- [Terraform y Cloudflare](https://developers.cloudflare.com/terraform/), [buenas prácticas](https://developers.cloudflare.com/terraform/advanced-topics/best-practices/), [backend remoto en R2](https://developers.cloudflare.com/terraform/advanced-topics/remote-backend/), [importar recursos](https://developers.cloudflare.com/terraform/advanced-topics/import-cloudflare-resources/)
- [Permisos de los tokens](https://developers.cloudflare.com/fundamentals/api/reference/permissions/), [tokens de cuenta](https://developers.cloudflare.com/fundamentals/api/get-started/account-owned-tokens/), [crear tokens por API](https://developers.cloudflare.com/fundamentals/api/how-to/create-via-api/)
- [Credenciales S3 de R2 a partir de un token](https://developers.cloudflare.com/r2/api/tokens/), [Logpush a R2](https://developers.cloudflare.com/logs/logpush/logpush-job/enable-destinations/r2/), [precios de Logpush](https://developers.cloudflare.com/logs/logpush/pricing/)
- [Notificaciones disponibles](https://developers.cloudflare.com/notifications/notification-available/), [alertas de presupuesto](https://developers.cloudflare.com/billing/manage/budget-alerts/)
- [Secrets Store](https://developers.cloudflare.com/secrets-store/manage-secrets/)
- Esquema del proveedor v5.30.0 (`terraform providers schema -json`) y su documentación en el [Terraform Registry](https://registry.terraform.io/providers/cloudflare/cloudflare/latest/docs)

Código bajo licencia MIT, como el resto del código del repositorio.
