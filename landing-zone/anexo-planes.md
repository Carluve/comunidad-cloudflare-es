# Anexo: disponibilidad por plan (landing zone)

En el cuerpo de la landing zone solo marcamos lo que es **exclusivo de Enterprise**. Aquí va la comparativa de lo que se cita, por plan de la zona o de la cuenta. Para WAF, bots, Turnstile y Access, mira también el [anexo de planes de buenas prácticas](../buenas-practicas/anexo-planes.md).

Comprobado en la documentación oficial el **08-12-2026**. La disponibilidad cambia: comprueba siempre el enlace.

## Cuenta e identidad

| Función | Free | Pro | Business | Enterprise | Fuente |
| --- | --- | --- | --- | --- | --- |
| Organizations | No | No | No | Sí (también distribuidores) | [Organizations](https://developers.cloudflare.com/fundamentals/organizations/) |
| SSO del panel | Sí | Sí | Sí | Sí | [Dashboard SSO](https://developers.cloudflare.com/fundamentals/manage-members/dashboard-sso/) |
| 2FA obligatoria para miembros | Sí | Sí | Sí | Sí | [2FA](https://developers.cloudflare.com/fundamentals/user-profiles/2fa/) |
| Roles con ámbito de dominios y grupos de dominios | Ver nota | Ver nota | Ver nota | Ver nota | [Ámbitos](https://developers.cloudflare.com/fundamentals/manage-members/scope/) |
| Tokens de cuenta | Sí | Sí | Sí | Sí | [Account API tokens](https://developers.cloudflare.com/fundamentals/api/get-started/account-owned-tokens/) |

Nota: no hemos encontrado en la página de ámbitos la disponibilidad por plan de los ámbitos por dominio (está en [sin confirmar](README.md#sin-confirmar)); los ámbitos por recurso están en beta. Compruébalo en tu panel.

## Auditoría, registros y notificaciones

| Función | Free | Pro | Business | Enterprise | Fuente |
| --- | --- | --- | --- | --- | --- |
| Audit Logs v2 (18 meses) | Sí | Sí | Sí | Sí | [Audit Logs](https://developers.cloudflare.com/fundamentals/account/account-security/audit-logs/) |
| Logpush (precio por uso desde el 30-09-2026) | Sí | Sí | Sí | Sí (precio de contrato) | [Logpush](https://developers.cloudflare.com/logs/logpush/) |
| Trabajos de Logpush por cuenta | 1000 | 1000 | 1000 | Sin límite de cuenta | [Logpush](https://developers.cloudflare.com/logs/logpush/) |
| Workers Trace Events Logpush | Workers Paid | Workers Paid | Workers Paid | Workers Paid | [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/) |
| Notificaciones por correo y webhook | Sí | Sí | Sí | Sí | [Alerts](https://developers.cloudflare.com/notifications/) |
| Notificaciones a PagerDuty | No | No | Sí | Sí | [Alerts](https://developers.cloudflare.com/notifications/) |
| HTTP DDoS Attack Alert | Sí | Sí | Sí | Sí | [Notificaciones](https://developers.cloudflare.com/notifications/notification-available/) |
| Advanced HTTP DDoS Attack Alert | No | No | No | Con Advanced DDoS Protection | [Alertas DDoS](https://developers.cloudflare.com/ddos-protection/reference/alerts/) |
| Universal SSL Alert | Sí | Sí | Sí | Sí | [Universal SSL](https://developers.cloudflare.com/ssl/edge-certificates/universal-ssl/alerts/) |
| Origin Error Rate Alert | No | No | No | Sí | [Notificaciones](https://developers.cloudflare.com/notifications/notification-available/) |
| Health Checks | No | Sí | Sí | Sí | [Smart Shield](https://developers.cloudflare.com/smart-shield/get-started/) |
| Usage Based Billing (pago por uso) | No | Sí | Sí | Mayoría de contratos no | [Notificaciones](https://developers.cloudflare.com/notifications/notification-available/) |

## Línea base de zona

| Función | Free | Pro | Business | Enterprise | Fuente |
| --- | --- | --- | --- | --- | --- |
| DNSSEC | Sí | Sí | Sí | Sí | [DNSSEC](https://developers.cloudflare.com/dns/dnssec/) |
| Full (strict), TLS mínimo, Always Use HTTPS | Sí | Sí | Sí | Sí | [SSL/TLS](https://developers.cloudflare.com/ssl/) |
| Strict (SSL-Only Origin Pull) | No | No | No | Sí | [Full (strict)](https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/full-strict/) |
| HSTS | Sí | Sí | Sí | Sí | [HSTS](https://developers.cloudflare.com/ssl/edge-certificates/additional-options/http-strict-transport-security/) |
| TLS mínimo por hostname | Advanced Certificate Manager | ACM | ACM | ACM | [Minimum TLS](https://developers.cloudflare.com/ssl/edge-certificates/additional-options/minimum-tls/) |
| Authenticated Origin Pulls | Sí | Sí | Sí | Sí | [AOP](https://developers.cloudflare.com/ssl/origin-configuration/authenticated-origin-pull/) |
| Dedicated CDN Egress IPs | No | No | No | Sí | [Smart Shield](https://developers.cloudflare.com/smart-shield/get-started/) |
| Cloudflare Tunnel | Sí | Sí | Sí | Sí | [Proteger el origen](https://developers.cloudflare.com/fundamentals/security/protect-your-origin-server/) |
| Client-side security: monitor de scripts | Sí | Sí | Sí | Sí | [Client-side security](https://developers.cloudflare.com/client-side-security/) |
| Client-side security: conexiones, cookies, alertas de recursos nuevos | No | No | Sí | Sí | [Client-side security](https://developers.cloudflare.com/client-side-security/) |
| Client-Side Security Advanced (detección de maliciosos, reglas de contenido) | No | No | No | Complemento | [Client-side security](https://developers.cloudflare.com/client-side-security/) |
| Smart Tiered Cache | Sí | Sí | Sí | Sí | [Tiered Cache](https://developers.cloudflare.com/cache/how-to/tiered-cache/) |
| Generic Global, Regional y Custom Tiered Cache | No | No | No | Sí | [Tiered Cache](https://developers.cloudflare.com/cache/how-to/tiered-cache/) |
| Argo Smart Routing (Smart Shield + Argo) | Complemento | Complemento | Complemento | Sí | [Smart Shield](https://developers.cloudflare.com/smart-shield/get-started/) |

## Zero Trust

| Función | Disponibilidad | Fuente |
| --- | --- | --- |
| Organización de Zero Trust, Access, Tunnel, Gateway DNS | Free hasta 50 usuarios; *Pay-as-you-go* 7 $ por usuario y mes; *Contract* por contrato. Los *service tokens* no ocupan plaza | [Planes de Zero Trust](https://www.cloudflare.com/plans/zero-trust-services/) |
| Perfiles de dispositivo y *managed networks* | Todos los planes de Zero Trust | [Managed networks](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/configure/managed-networks/) |
| Logpush de comandos SSH (Access for Infrastructure) | Solo Enterprise | [SSH](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/use-cases/ssh/ssh-infrastructure-access/) |
| Federación del IdP entre cuentas | Requiere Organizations (Enterprise) | [IdP federation](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/idp-federation/) |
