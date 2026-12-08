# 03. Auditoría, registros y notificaciones

> **En una frase:** Saber quién cambió qué, guardar los registros donde tú decidas y enterarte a tiempo cuando algo falla.

```mermaid
flowchart LR
    C["Cuenta y dominios"] --> A["Registro de auditoría"]
    C --> E["Eventos de seguridad"]
    A -.->|"Logpush"| R[("R2 o tu SIEM")]
    E -.->|"Logpush"| R
    C -.->|"notificaciones"| N("Correo o webhook del equipo")
```

**Qué es y para qué sirve.** Los *Audit Logs* registran cada cambio en la cuenta (quién, qué, cuándo); Logpush envía registros de tráfico y de auditoría a R2 o a tu SIEM; las notificaciones te avisan cuando algo falla. Juntos te permiten investigar un incidente y cumplir auditorías.

**Lo esencial**

1. Revisa el registro de auditoría cada mes.
2. Envía auditoría y eventos de seguridad a R2 o a tu SIEM.
3. Activa alertas de ataques, certificados y salud del origen.
4. Pon alertas de uso para no llevarte sustos en la factura.

Fases: **día 0** (auditoría), **día 1** (notificaciones), **día 2** (Logpush). Comprobado en la documentación oficial el **08-12-2026**. Disponibilidad por plan en el [anexo](anexo-planes.md).

<details>
<summary><strong>Detalle</strong>: cómo hacerlo, cuándo no aplica y cómo comprobarlo</summary>

**Qué consigues:** saber quién cambió qué y cuándo, guardar los registros donde tú decidas y enterarte de los problemas antes que tus usuarios.

## 1. Audit Logs: quién cambió qué

**Audit Logs v2** registra quién cambió qué en la cuenta. Disponible de forma general desde el **10-03-2026**, para todos los clientes de Cloudflare, y cubre alrededor del 95 % de los productos ([changelog del 10-03-2026](https://developers.cloudflare.com/changelog/post/2026-03-10-audit-logs-v2-ga/), [Audit Logs v2](https://developers.cloudflare.com/fundamentals/account/account-security/audit-logs/), comprobado el 08-12-2026):

- **Retención: 18 meses.** En el panel, las consultas abarcan como mucho 90 días; para más, usa la API (`GET /accounts/{account_id}/logs/audit`).
- **Historial de recursos** con diferencias antes/después (desde el 27-07-2026): útil para ver qué cambió exactamente en una regla.
- Disponible en **todos los planes**.
- Con Organizations · *Enterprise*, hay registros de auditoría de la organización por API.
- **Lecturas (acciones *view*)**: en el lanzamiento no se registraban las peticiones `GET` ni las respuestas 4xx. **Desde el 13-10-2026** también se registran las acciones *view* de los endpoints compatibles, pero el panel las **oculta por defecto** (filtro **Action type** *is not* `view`); por API y Logpush llegan siempre ([changelog del 13-10-2026](https://developers.cloudflare.com/changelog/post/2026-10-13-audit-logs-v2-view-actions/)). Si exportas con Logpush, filtra: las lecturas generan mucho volumen. Si se registran ya las peticiones que fallan con 4xx está en [sin confirmar](README.md#sin-confirmar).

Qué hacer el día 0:

1. Comprueba que ves eventos en **Manage account** › **Audit Logs**.
2. Si necesitas guardarlos **más de 18 meses** (cumplimiento, auditorías), envíalos con Logpush (conjunto `audit_logs_v2`) a R2 o a tu SIEM. Ojo: la página de Audit Logs todavía dice que esto es para clientes Enterprise, aunque Logpush está en todos los planes desde el 30-09-2026 ([sin confirmar](README.md#sin-confirmar)).
3. Define quién revisa qué: altas de miembros, tokens nuevos, cambios de DNS y de reglas de seguridad, como mínimo una vez al mes.

![Panel de Cloudflare: Audit logs nuevos con el gráfico de acciones de los últimos 7 días y los totales de acciones, actores y productos](../img/capturas/dash-audit-logs.png)

*Manage account › Audit logs (08-12-2026). Arriba a la derecha está **Switch to old Audit Logs**: esta es la versión nueva (v2). Mira **Unique Actors** (cuántas personas o tokens han cambiado algo) y, debajo del gráfico, la tabla de eventos (en la captura queda cortada) con el recurso y el actor de cada cambio, para saber quién tocó qué.*

## 2. Logpush a R2 o a tu SIEM

**Cambio importante:** desde el **30-09-2026** Logpush está disponible en **todos los planes** con precio por uso ([changelog](https://developers.cloudflare.com/changelog/post/2026-09-30-logpush-usage-based-pricing/), [precios](https://developers.cloudflare.com/logs/logpush/pricing/), página del 12-10-2026). Antes era prácticamente cosa de Enterprise.

| Uso | Incluido al mes por cuenta | Después |
| --- | --- | --- |
| Exportación a destinos internos (R2, Pipelines) | 25 GB | 0,03 $/GB |
| Exportación a destinos externos (SIEM, S3, HTTP…) | 25 GB | 0,10 $/GB |
| Transformaciones (*Transformers*, SQL antes de enviar) | 1 GB | 0,04 $/GB |

- Se mide en **bytes sin comprimir entregados**.
- No incluye el coste del destino (por ejemplo, el almacenamiento en R2).
- Los contratos Enterprise existentes mantienen su precio hasta la renovación.
- **Workers Trace Events** (los registros de Workers) va aparte: requiere Workers Paid, incluye 10 millones de peticiones al mes y luego 0,05 $ por millón.
- Límite de trabajos: 1000 por cuenta en Free, Pro y Business; en Enterprise, sin límite de cuenta y, en general, 1000 por conjunto de datos.

### Qué conjuntos de datos

| Conjunto | Ámbito | Para qué | Recomendación |
| --- | --- | --- | --- |
| `audit_logs_v2` | Cuenta | Cambios de configuración | Siempre, si necesitas más de 18 meses |
| `http_requests` | Zona | Cada petición HTTP | Si tienes SIEM o necesitas investigar incidentes; es el más voluminoso |
| `firewall_events` | Zona | Lo que hicieron WAF, rate limiting y bots | Sí, si no exportas `http_requests` completo |
| `workers_trace_events` | Cuenta | Registros de Workers | Mejor la exportación OpenTelemetry para integraciones nuevas, como recomienda la documentación |
| Conjuntos de Zero Trust (Access, Gateway) | Cuenta | Accesos y DNS de empleados | Si usas Zero Trust |
| `ssh_logs` | Cuenta | Comandos SSH con Access for Infrastructure · *Enterprise* | Si lo usas |

La documentación avisa de que **la disponibilidad de cada conjunto depende de los productos que tengas en la cuenta**, y los campos disponibles, del plan. Qué conjuntos de zona puedes exportar fuera de Enterprise está en nuestra lista de [sin confirmar](README.md#sin-confirmar): compruébalo en tu panel antes de diseñar el SIEM.

### Cómo montarlo

1. Crea un bucket de R2 (por ejemplo, `logs-prod`) en la cuenta de **producción** o en una de seguridad separada.
2. **Logpush** › **Create a Logpush job** › **R2 Object Storage - automatic** (la opción automática crea las credenciales por ti) o la configuración manual con un token de R2 limitado a ese bucket.
3. Activa **subcarpetas diarias**.
4. Filtra lo que no necesitas (por ejemplo, el tráfico de un ataque DDoS identificado, opción disponible desde el 18-09-2026) y usa *Transformers* para quitar datos personales antes de enviar.
5. Pon una regla de ciclo de vida en el bucket para borrar lo antiguo según tu política de retención.

Opinión: R2 como destino por defecto es lo más sencillo y lo más barato (tarifa a destinos de Cloudflare, 0,03 $/GB); desde ahí puedes llevar los datos a tu SIEM o consultarlos cuando haga falta.

Fuentes: [Logpush](https://developers.cloudflare.com/logs/logpush/), [conjuntos de datos](https://developers.cloudflare.com/logs/logpush/logpush-job/datasets/), [R2 como destino](https://developers.cloudflare.com/logs/logpush/logpush-job/enable-destinations/r2/).

## 3. Notificaciones

Las notificaciones de plataforma están en **Observability** › **Alerts** › **Platform Notifications** ([notificaciones disponibles](https://developers.cloudflare.com/notifications/notification-available/), página del 21-10-2026). Destinos: correo y webhooks en todos los planes; PagerDuty a partir de Business.

Línea base que recomendamos (el día 1, por zona o por cuenta):

| Categoría | Notificación | Disponibilidad | Por qué |
| --- | --- | --- | --- |
| Seguridad | **HTTP DDoS Attack Alert** | Todos los planes | Saber que te atacaron, aunque Cloudflare lo haya mitigado (más de 100 peticiones por segundo) |
| Seguridad | Advanced HTTP DDoS Attack Alert | · *Enterprise* con Advanced DDoS Protection | Umbral y filtros configurables |
| Seguridad | Alertas de client-side security (scripts nuevos o de dominios nuevos) | Ver anexo | Detectar cambios en los scripts de terceros de tus páginas |
| Certificados | **Universal SSL Alert** | Todos los planes | Validación, emisión, renovación y caducidad; actúa si falla |
| Certificados | Alertas de certificados avanzados, de AOP y de mTLS de Access | Si usas esos productos | Avisan 30 y 14 días antes de caducar (AOP y mTLS) |
| Salud del origen | Passive Origin Monitoring | Ya no aparece en la lista oficial (08-12-2026); ver [sin confirmar](README.md#sin-confirmar) | Cloudflare no llega a tu origen durante unos minutos |
| Salud del origen | Origin Error Rate Alert | · *Enterprise* | Tasa de 5xx del origen por encima de lo normal |
| Salud del origen | Health Checks | Pro y superiores | Comprobación activa del origen |
| Uso y facturación | **Usage Based Billing** | Pro y superiores, solo pago por uso | Aviso cuando un producto pasa del umbral que pongas |
| Uso y facturación | **Budget alerts** | Solo cuentas de pago por uso ([facturación](https://developers.cloudflare.com/billing/manage/budget-alerts/)) | Aviso por gasto total en dólares |
| Registros | Failing Logpush Job Disabled | · *Enterprise* | Un trabajo de Logpush que falla se desactiva y dejas de recibir registros |
| Zero Trust | Expiring Access Service Token Alert | Si usas tokens de servicio de Access | Rotar el token antes de que CI se quede fuera |

El módulo [`notificaciones`](terraform/modulos/notificaciones/) crea las de DDoS HTTP y Universal SSL siempre, y las de presupuesto, Logpush y tokens de servicio cuando aplican.

Si necesitas una alerta que no existe, los **Monitors** permiten definir una consulta SQL sobre tus datos con umbral, detección de anomalías o SLO ([Monitors](https://developers.cloudflare.com/notifications/monitors/)).

## Cuándo no aplica

- Logpush completo de `http_requests` no tiene sentido si nadie va a mirar esos datos: empieza por `firewall_events` y `audit_logs_v2`.
- Si ya tienes un SIEM con conector de Cloudflare, envía directamente allí y no dupliques en R2 salvo que quieras una copia barata.

## Cómo comprobarlo

1. Haz un cambio inocuo (por ejemplo, la descripción de una regla) y búscalo en Audit Logs.
2. Comprueba que el bucket de R2 recibe ficheros cada día.
3. Usa el botón de prueba del webhook o crea una notificación de prueba y verifica que llega al canal del equipo.

</details>

## Fuentes

- [Audit Logs](https://developers.cloudflare.com/fundamentals/account/account-security/audit-logs/)
- [Logpush](https://developers.cloudflare.com/logs/logpush/), [precios](https://developers.cloudflare.com/logs/logpush/pricing/), [conjuntos de datos](https://developers.cloudflare.com/logs/logpush/logpush-job/datasets/), [R2](https://developers.cloudflare.com/logs/logpush/logpush-job/enable-destinations/r2/)
- [Notificaciones](https://developers.cloudflare.com/notifications/), [lista](https://developers.cloudflare.com/notifications/notification-available/), [alertas de DDoS](https://developers.cloudflare.com/ddos-protection/reference/alerts/), [Universal SSL](https://developers.cloudflare.com/ssl/edge-certificates/universal-ssl/alerts/)
- [Proteger el origen: monitorizar la salud](https://developers.cloudflare.com/fundamentals/security/protect-your-origin-server/)
- [Facturación por uso](https://developers.cloudflare.com/billing/understand/usage-based-billing/)

Todo comprobado el 08-12-2026.
