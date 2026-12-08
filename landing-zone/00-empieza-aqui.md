# 00. Empieza aquí: día 1, semana 1, mes 1

> **En una frase:** Si empiezas mañana con Cloudflare, esto es lo que haces el primer día, la primera semana y el primer mes, con la ruta exacta en el panel y el bloque de Terraform que lo automatiza.

```mermaid
flowchart LR
    D["Día 1<br/>que solo entre quien debe"] --> S["Semana 1<br/>la zona nace protegida"]
    S --> M["Mes 1<br/>todo en código y registrado"]
    M --> T["Cada trimestre<br/>revisión"]
```

**Qué es y para qué sirve.** Es el camino corto por la landing zone para quien llega nuevo. Cada paso dice dónde está en el panel (con los nombres que usa la documentación oficial) y qué variable de [`terraform.tfvars.example`](terraform/terraform.tfvars.example) hace lo mismo. Antes de empezar, lee las [decisiones clave](decisiones.md): si aceptas las recomendaciones, no tienes que decidir nada más.

**Lo esencial**

1. **Día 1:** acceso: SSO o 2FA, dos Super Administrators y nada de Global API Key.
2. **Semana 1:** la zona con Full (strict), TLS 1.2, DNSSEC, WAF en *Log* y alertas.
3. **Mes 1:** Terraform con estado remoto, Logpush a R2, Access para lo interno y Workers desplegados desde CI.

Comprobado en la documentación oficial el **08-12-2026**. Las rutas del panel cambian a menudo: si no encuentras una opción, usa **Search** (Cmd/Ctrl + K) con el nombre en negrita. Solo marcamos lo exclusivo de Enterprise (· *Enterprise*); el resto de diferencias por plan están en el [anexo](anexo-planes.md).

<details>
<summary><strong>Detalle</strong>: los pasos, uno a uno</summary>

## Día 1: que solo entre quien debe

| # | Qué | Dónde en el panel | En Terraform |
| --- | --- | --- | --- |
| 1 | Activa la 2FA en tu propio usuario, con dos factores y los códigos de respaldo guardados | **My Profile** › **Authentication** | — |
| 2 | Decide las cuentas: producción y staging separadas ([D1](decisiones.md#d1-cuántas-cuentas)). Crea la de staging | **Accounts** › **Create Account** | — (se crean a mano) |
| 3 | Copia el ID de cada cuenta | **Search** › «Copy account ID» | `account_id` |
| 4 | Exige 2FA a todos los miembros | **Manage Account** › **Members** › **2FA Enforcement** | `cuenta.exigir_2fa` |
| 5 | Si tenéis IdP: crea la organización de Zero Trust (Free hasta 50 usuarios) y conecta el IdP | **Zero Trust** › **Integrations** › **Identity providers** | — |
| 6 | Antes del SSO, crea un token de cuenta de emergencia con el permiso *SSO Connector Edit* y guárdalo fuera de línea | **Manage account** › **Account API tokens** › **Create token** | — (a mano, a propósito) |
| 7 | Activa el SSO del panel para tu dominio de correo | **Members** › conectores de SSO ([guía](https://developers.cloudflare.com/fundamentals/manage-members/dashboard-sso/)) | — |
| 8 | Deja dos Super Administrators e invita al resto con roles de mínimo privilegio | **Members** › **Invite members** | `miembros` (solo roles estables, [D9](decisiones.md#d9-miembros-en-terraform-o-en-el-panel)) |
| 9 | Busca y retira la Global API Key de scripts e integraciones | **My Profile** › **API Tokens** › **Global API Key** | — |
| 10 | Mira que Audit Logs registra lo que acabas de hacer | **Manage Account** › **Audit Logs** | — |

## Semana 1: la zona nace protegida

| # | Qué | Dónde en el panel | En Terraform |
| --- | --- | --- | --- |
| 1 | Añade el dominio (o anota su Zone ID si ya está) y pon los servidores de nombres en el registrador | **Domains** › **Onboard a domain**; Zone ID en **Overview** › **API** | `zona.nombre`, `zona.id_existente` |
| 2 | Revisa los registros DNS: proxy activado en lo HTTP, nada huérfano | **DNS** › **Records** | — (ver [04](04-linea-base-por-zona.md#proxy-activado)) |
| 3 | Certificado válido en el origen y modo **Full (strict)** | **SSL/TLS** › **Overview** › **Configure** | `zona.modo_ssl` |
| 4 | **Minimum TLS Version** 1.2, **TLS 1.3**, **Always Use HTTPS**, **Automatic HTTPS Rewrites** | **SSL/TLS** › **Edge Certificates** | `zona.tls_minimo` (el resto, siempre) |
| 5 | **DNSSEC** y el registro DS en el registrador | **DNS** › **Settings** › **Enable DNSSEC** | `zona.dnssec` y el output `dnssec_ds` |
| 6 | **Smart Tiered Cache** | **Caching** › **Tiered Cache** | siempre |
| 7 | Cloudflare Managed Ruleset en *Log* (Pro o superior) | **Security** › **Settings** › filtro **Web application exploits** | `waf.accion_managed = "log"` |
| 8 | Rate limiting en el login | **Security** › **Security rules** › **Create rule** › **Rate limiting rules** | `waf.rate_limit` |
| 9 | Alertas de DDoS HTTP y de Universal SSL a un canal del equipo | **Alerts** › **Destinations** y **Alerts** › **Add** ([guía](https://developers.cloudflare.com/notifications/get-started/)) | `notificaciones` y `TF_VAR_webhook_url` |
| 10 | Alerta de presupuesto si pagas por uso | **Manage Account** › **Billing** › **Billable Usage** › **Create budget alert** | `notificaciones.presupuesto_usd` |
| 11 | Al final de la semana: revisa los eventos del WAF, añade excepciones y quita el *Log* | **Security** › **Analytics** | `waf.accion_managed = null` |

## Mes 1: todo en código y registrado

| # | Qué | Dónde | En Terraform |
| --- | --- | --- | --- |
| 1 | Bucket privado de R2 para el estado de Terraform, con token limitado a él | **R2 object storage** › **Overview** | [`backend.hcl.example`](terraform/backend.hcl.example) |
| 2 | Token del pipeline de infraestructura (solo los permisos de los módulos que uses) | **Manage account** › **Account API tokens** | Ver la [tabla de permisos](terraform/README.md#el-token-que-ejecuta-terraform) |
| 3 | Importa lo que ya existe (sobre todo reglas del WAF) con cf-terraforming | Terminal | [07](07-infraestructura-como-codigo.md#importar-lo-que-ya-existe-cf-terraforming) |
| 4 | `terraform plan`, revisión en un PR y `apply` desde el pipeline | CI | Todo `terraform.tfvars` |
| 5 | Logpush de `audit_logs_v2` y `firewall_events` a R2 con borrado a 365 días | Página **Logpush** › **Create a Logpush job** | `logpush` |
| 6 | Paneles internos detrás de Access, con política por dominio de correo | **Zero Trust** › **Access controls** › **Applications** | `access` |
| 7 | Tunnel en lugar de puertos abiertos en el origen | **Networking** › **Tunnels** ([05](05-zero-trust.md#2-tunnel-en-lugar-de-puertos-abiertos)) | — (fuera a propósito) |
| 8 | Token de Wrangler para CI y plantilla de `wrangler.jsonc` | **Manage account** › **Account API tokens** | `workers` + [06](06-plataforma-desarrolladores.md#configuración-de-partida) |
| 9 | Detección de deriva: `terraform plan -detailed-exitcode` cada día | CI | [07](07-infraestructura-como-codigo.md#detectar-la-deriva-frente-al-panel) |
| 10 | Apunta en el calendario la caducidad de cada token y la revisión trimestral | — | `caduca`, `caducidad_token` |

## Cada trimestre

Miembros y roles, tokens (caducidad y uso), registros DNS, excepciones del WAF, gasto de Logpush y R2. La lista completa, con responsables, está en la [checklist de arranque](08-checklist-arranque.md).

</details>

## Sin confirmar

1. **Ruta exacta de 2FA Enforcement y de los conectores de SSO.** La documentación dice «Manage Account › Members» pero no nombra el botón; el panel se rediseñó el 30-10-2025.

## Fuentes

- [2FA](https://developers.cloudflare.com/fundamentals/user-profiles/2fa/), [miembros](https://developers.cloudflare.com/fundamentals/manage-members/manage/), [Dashboard SSO](https://developers.cloudflare.com/fundamentals/manage-members/dashboard-sso/), [tokens de cuenta](https://developers.cloudflare.com/fundamentals/api/get-started/account-owned-tokens/), [IDs de cuenta y zona](https://developers.cloudflare.com/fundamentals/account/find-account-and-zone-ids/), [crear cuentas](https://developers.cloudflare.com/fundamentals/account/create-account/), [Audit Logs](https://developers.cloudflare.com/fundamentals/account/account-security/audit-logs/)
- [Full (strict)](https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/full-strict/), [Minimum TLS](https://developers.cloudflare.com/ssl/edge-certificates/additional-options/minimum-tls/), [DNSSEC](https://developers.cloudflare.com/dns/dnssec/), [Tiered Cache](https://developers.cloudflare.com/cache/how-to/tiered-cache/)
- [Managed rules en la zona](https://developers.cloudflare.com/waf/managed-rules/deploy-zone-dashboard/), [rate limiting en el panel](https://developers.cloudflare.com/waf/rate-limiting-rules/create-zone-dashboard/), [Security Analytics](https://developers.cloudflare.com/waf/analytics/security-analytics/)
- [Notificaciones](https://developers.cloudflare.com/notifications/get-started/), [alertas de presupuesto](https://developers.cloudflare.com/billing/manage/budget-alerts/), [Logpush a R2](https://developers.cloudflare.com/logs/logpush/logpush-job/enable-destinations/r2/), [aplicaciones self-hosted de Access](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/), [crear un túnel](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/get-started/create-remote-tunnel/), [añadir un dominio](https://developers.cloudflare.com/fundamentals/manage-domains/add-site/), [Global API Key](https://developers.cloudflare.com/fundamentals/api/get-started/keys/)

Todo consultado el 08-12-2026.
