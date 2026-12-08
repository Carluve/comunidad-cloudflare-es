# Notificaciones de plataforma: ataques DDoS HTTP, certificados Universal SSL,
# presupuesto y, si aplica, Logpush y tokens de servicio de Access.
#
# Panel: Observability › Alerts › Platform Notifications (o la página Notifications)
#        › Add. Destinos: Observability › Alerts › Destinations.
# Correo y webhooks en todos los planes; PagerDuty desde Business.
# Lista oficial: https://developers.cloudflare.com/notifications/notification-available/

# Webhook (Slack, Google Chat, Teams o uno genérico). La URL suele llevar un
# secreto dentro: pásala como variable sensible, nunca en el repositorio.
resource "cloudflare_notification_policy_webhooks" "equipo" {
  count = var.webhook_url == null ? 0 : 1

  account_id = var.account_id
  name       = "equipo-${var.sufijo}"
  url        = var.webhook_url
}

locals {
  destinos = {
    email    = length(var.correos) == 0 ? null : [for c in var.correos : { id = c }]
    webhooks = var.webhook_url == null ? null : [{ id = cloudflare_notification_policy_webhooks.equipo[0].id }]
  }

  # alert_type => { nombre, filtros }. Solo se crean las que aplican.
  alertas = merge(
    {
      # HTTP DDoS Attack Alert: todos los planes, sin filtros.
      dos_attack_l7 = { nombre = "Ataque DDoS HTTP mitigado", filtros = null }
      # Universal SSL Alert: validación, emisión, renovación y caducidad.
      universal_ssl_event_type = { nombre = "Certificado Universal SSL", filtros = null }
    },
    var.presupuesto_usd == null ? {} : {
      # Budget alert: solo cuentas de pago por uso (no contratos Enterprise).
      billing_budget_alert = { nombre = "Presupuesto de ${var.presupuesto_usd} USD", filtros = { total_spend_dollars = [tostring(var.presupuesto_usd)] } }
    },
    var.logpush_enterprise ? {
      # Failing Logpush Job Disabled: la documentación la da para Enterprise.
      failing_logpush_job_disabled_alert = { nombre = "Trabajo de Logpush desactivado", filtros = null }
    } : {},
    var.token_servicio_access ? {
      # Expiring Access Service Token Alert: todos los tokens actuales y futuros.
      expiring_service_token_alert = { nombre = "Token de servicio de Access a punto de caducar", filtros = null }
    } : {}
  )
}

resource "cloudflare_notification_policy" "this" {
  for_each = local.alertas

  account_id  = var.account_id
  name        = "${each.value.nombre} (${var.sufijo})"
  description = "Gestionado con Terraform"
  alert_type  = each.key
  enabled     = true
  filters     = each.value.filtros

  mechanisms = local.destinos

  lifecycle {
    precondition {
      condition     = length(var.correos) > 0 || var.webhook_url != null
      error_message = "Pon al menos un correo o un webhook en notificaciones."
    }
  }
}
