# 08. Checklist de arranque

> **En una frase:** La lista para imprimir: cada punto con su responsable, ordenado por fases.

```mermaid
flowchart LR
    D0["Día 0: identidad y cuentas"] --> D1["Día 1: dominios y seguridad"]
    D1 --> D2["Día 2: plataforma, registros y gobierno"]
    D2 --> R["Revisión cada trimestre"]
```

Para imprimir o copiar en un issue. Cada punto enlaza a su bloque. Las marcas · *Enterprise* indican lo que solo existe en Enterprise; el resto está en todos los planes o en el plan indicado en el [anexo](anexo-planes.md).

**Responsables** (ajústalos a tu equipo):

- **ADM**: administración de la cuenta (Super Administrator).
- **SEG**: seguridad.
- **PLA**: plataforma o infraestructura.
- **DEV**: desarrollo.
- **FIN**: finanzas.

Si eres nuevo, empieza por [00 · Empieza aquí](00-empieza-aqui.md), que ordena estos mismos puntos en día 1, semana 1 y mes 1 con la ruta del panel y la variable de Terraform de cada uno. Las recomendaciones de fondo están en [decisiones clave](decisiones.md).

Comprobado el **08-12-2026**.

## Día 0: identidad y cuenta

| ✓ | Punto | Responsable | Bloque |
| --- | --- | --- | --- |
| ☐ | Decidir la estructura de cuentas: como mínimo, producción y staging separadas | ADM | [01](01-cuentas-y-organizacion.md#cuándo-separar-cuentas-y-cuándo-no) |
| ☐ | Crear la organización y añadir las cuentas · *Enterprise* | ADM | [01](01-cuentas-y-organizacion.md#organizations-si-tienes-enterprise) |
| ☐ | Acordar el esquema de nombres (cuentas, Workers, buckets, tokens, túneles) | PLA | [01](01-cuentas-y-organizacion.md#nombres) |
| ☐ | Crear la organización de Zero Trust (plan gratuito) para el SSO | ADM | [05](05-zero-trust.md#1-organización-de-zero-trust-idp-y-políticas-por-defecto) |
| ☐ | Verificar el dominio de correo y configurar un IdP de respaldo antes de activar el SSO | ADM | [02](02-identidad-y-acceso.md#1-sso-del-panel-con-tu-proveedor-de-identidad) |
| ☐ | Crear un token de cuenta de emergencia con *SSO Connector Edit* y guardarlo fuera de línea | ADM | [02](02-identidad-y-acceso.md#1-sso-del-panel-con-tu-proveedor-de-identidad) |
| ☐ | Activar el SSO del panel con el IdP, con MFA exigida en el IdP | ADM | [02](02-identidad-y-acceso.md#1-sso-del-panel-con-tu-proveedor-de-identidad) |
| ☐ | Activar 2FA obligatoria para quien no entre por SSO | ADM | [02](02-identidad-y-acceso.md#2-2fa-obligatoria-para-quien-no-entre-por-sso) |
| ☐ | Dejar solo dos Super Administrators | ADM | [02](02-identidad-y-acceso.md#3-roles-con-mínimo-privilegio) |
| ☐ | Asignar roles por equipo con ámbito de dominios o grupos de dominios | ADM | [02](02-identidad-y-acceso.md#3-roles-con-mínimo-privilegio) |
| ☐ | Eliminar cualquier uso de la Global API Key en scripts e integraciones | PLA | [02](02-identidad-y-acceso.md#4-política-de-tokens-de-api) |
| ☐ | Crear tokens de cuenta para CI: uno por pipeline y entorno, con filtro de IP y caducidad | PLA | [02](02-identidad-y-acceso.md#5-cuentas-de-servicio-para-ci-tokens-de-cuenta) |
| ☐ | Comprobar que Audit Logs registra los cambios y definir quién los revisa cada mes | SEG | [03](03-auditoria-y-registros.md#1-audit-logs-quién-cambió-qué) |

## Día 1: zonas y seguridad (por cada zona)

| ✓ | Punto | Responsable | Bloque |
| --- | --- | --- | --- |
| ☐ | Proxy activado en todos los registros HTTP; ningún registro sin proxy hacia el origen | PLA | [04](04-linea-base-por-zona.md#proxy-activado) |
| ☐ | Revisar registros huérfanos (CNAME a servicios dados de baja) | PLA | [04](04-linea-base-por-zona.md#registros-huérfanos-opinión) |
| ☐ | Activar DNSSEC y publicar el DS en el registrador | PLA | [04](04-linea-base-por-zona.md#dnssec) |
| ☐ | Revisar CAA si usas certificados de otras CA | SEG | [04](04-linea-base-por-zona.md#caa) |
| ☐ | Certificado válido en el origen (Origin CA o CA pública) y modo Full (strict) | PLA | [04](04-linea-base-por-zona.md#modo-de-cifrado-full-strict) |
| ☐ | TLS mínimo 1.2 y TLS 1.3 activado | SEG | [04](04-linea-base-por-zona.md#tls-mínimo-12) |
| ☐ | Always Use HTTPS activado y redirecciones del origen quitadas | PLA | [04](04-linea-base-por-zona.md#always-use-https) |
| ☐ | Origen solo detrás de Cloudflare: Tunnel, o AOP con certificado propio + firewall | PLA | [04](04-linea-base-por-zona.md#el-origen-solo-detrás-de-cloudflare) |
| ☐ | Cloudflare Managed Ruleset en *Log* (Pro o superior) | SEG | [04](04-linea-base-por-zona.md#waf-managed-rules-primero-log-luego-bloqueo) |
| ☐ | Una semana después: excepciones y paso a la acción por defecto | SEG | [Guía WAF](../buenas-practicas/seguridad/activar-managed-rules.md) |
| ☐ | Regla de rate limiting en el login | SEG | [Guía](../buenas-practicas/seguridad/rate-limiting.md) |
| ☐ | Bot Fight Mode (Free) o Super Bot Fight Mode (Pro y Business), revisando APIs y apps | SEG | [Guía](../buenas-practicas/seguridad/bot-fight-mode.md) |
| ☐ | Bot Management con reglas por puntuación · *Enterprise* | SEG | [Guía](../buenas-practicas/seguridad/bot-fight-mode.md) |
| ☐ | Under Attack apagado; procedimiento escrito para activarlo en un ataque | SEG | [04](04-linea-base-por-zona.md#security-level-y-under-attack) |
| ☐ | Monitor de scripts de client-side security activado | SEG | [04](04-linea-base-por-zona.md#client-side-security-antes-page-shield) |
| ☐ | Smart Tiered Cache activado | PLA | [04](04-linea-base-por-zona.md#rendimiento-y-exposición) |
| ☐ | Notificaciones: DDoS HTTP, Universal SSL y salud del origen (Health Checks, Pro o superior), a un canal del equipo | SEG | [03](03-auditoria-y-registros.md#3-notificaciones) |
| ☐ | Notificaciones de uso y presupuesto | FIN | [03](03-auditoria-y-registros.md#3-notificaciones) |
| ☐ | IdP conectado en Zero Trust y políticas reutilizables (equipo, administradores, máquinas) | SEG | [05](05-zero-trust.md#1-organización-de-zero-trust-idp-y-políticas-por-defecto) |
| ☐ | Túneles con dos réplicas de `cloudflared` y firewall sin entradas | PLA | [05](05-zero-trust.md#2-tunnel-en-lugar-de-puertos-abiertos) |
| ☐ | Paneles internos y *previews* detrás de Access, con JWT validado en la aplicación | DEV | [05](05-zero-trust.md#3-paneles-internos-detrás-de-access) |
| ☐ | (Si proteges equipos del personal) Cloudflare One Client con perfiles por grupo | SEG | [05](05-zero-trust.md#4-cloudflare-one-client-antes-warp-con-perfiles-de-dispositivo) |
| ☐ | (Si proteges equipos del personal) Gateway: bloquear categorías de seguridad | SEG | [05](05-zero-trust.md#5-gateway-con-políticas-dns-mínimas) |
| ☐ | HSTS, solo cuando todo lo anterior lleve semanas estable | SEG | [04](04-linea-base-por-zona.md#hsts-con-cuidado) |

## Día 2: plataforma, observabilidad y gobierno

| ✓ | Punto | Responsable | Bloque |
| --- | --- | --- | --- |
| ☐ | Plantilla de `wrangler.jsonc` con `workers_dev` y `preview_urls` en `false` | DEV | [06](06-plataforma-desarrolladores.md#configuración-de-partida) |
| ☐ | Un Worker por entorno, siempre en dominio propio | DEV | [06](06-plataforma-desarrolladores.md#las-reglas-de-la-plataforma) |
| ☐ | Secretos con `wrangler secret` y `secrets.required` en la configuración | DEV | [06](06-plataforma-desarrolladores.md#configuración-de-partida) |
| ☐ | Workers que se llaman por service binding (RPC), no por URL pública | DEV | [Guía](../buenas-practicas/workers-que-se-llaman.md) |
| ☐ | Observabilidad activada con muestreo ajustado al tráfico | DEV | [Observabilidad](../buenas-practicas/observabilidad.md) |
| ☐ | Despliegues solo desde CI con token de cuenta | PLA | [02](02-identidad-y-acceso.md#5-cuentas-de-servicio-para-ci-tokens-de-cuenta) |
| ☐ | Logpush de `audit_logs_v2` y `firewall_events` a R2 o al SIEM | SEG | [03](03-auditoria-y-registros.md#2-logpush-a-r2-o-a-tu-siem) |
| ☐ | Regla de ciclo de vida en el bucket de registros según tu política de retención | SEG | [03](03-auditoria-y-registros.md#cómo-montarlo) |
| ☐ | Terraform con estado remoto privado y versión del proveedor fijada | PLA | [07](07-infraestructura-como-codigo.md#estado-remoto) |
| ☐ | Importar con cf-terraforming lo que ya existía | PLA | [07](07-infraestructura-como-codigo.md#importar-lo-que-ya-existe-cf-terraforming) |
| ☐ | Job diario de deriva con `terraform plan -detailed-exitcode` | PLA | [07](07-infraestructura-como-codigo.md#detectar-la-deriva-frente-al-panel) |
| ☐ | Revisión trimestral: miembros, tokens (caducidad), registros DNS y excepciones del WAF | SEG | [02](02-identidad-y-acceso.md), [04](04-linea-base-por-zona.md) |

## Firma

| Fase | Fecha | Revisado por |
| --- | --- | --- |
| Día 0 | | |
| Día 1 | | |
| Día 2 | | |
