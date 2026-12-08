# WAF de la zona: Cloudflare Managed Ruleset (Pro o superior), reglas
# personalizadas opcionales y una regla de rate limiting en el login.
#
# Terraform asume que controla TODA la fase de cada ruleset: si la zona ya tiene
# reglas en esa fase, impórtalas antes con cf-terraforming o se sustituirán.
# Ver landing-zone/07-infraestructura-como-codigo.md.

# ---------------------------------------------------------------------------
# Managed rules. Panel: Security › Settings › (filtro Web application exploits)
# › Cloudflare managed ruleset. En Free no hace falta: el Free Managed Ruleset
# ya está activo y no se gestiona aquí.
# ---------------------------------------------------------------------------
resource "cloudflare_ruleset" "managed" {
  count = var.plan_de_pago ? 1 : 0

  zone_id = var.zone_id
  name    = "Managed WAF"
  kind    = "zone"
  phase   = "http_request_firewall_managed"

  rules = [
    {
      ref         = "cloudflare_managed_ruleset"
      action      = "execute"
      expression  = "true"
      description = "Cloudflare Managed Ruleset"
      action_parameters = {
        # ID público del Cloudflare Managed Ruleset (https://developers.cloudflare.com/waf/managed-rules/).
        id        = "efb7b8c949ac4650a09736fc376e9aee"
        overrides = var.accion_managed == null ? null : { action = var.accion_managed }
      }
    }
  ]
}

# ---------------------------------------------------------------------------
# Reglas personalizadas. Panel: Security › Security rules › Create rule › Custom rules.
# Límite por plan: 5 / 20 / 100 / 1000 (Free / Pro / Business / Enterprise).
# ---------------------------------------------------------------------------
resource "cloudflare_ruleset" "custom" {
  count = length(var.reglas_personalizadas) > 0 ? 1 : 0

  zone_id = var.zone_id
  name    = "Custom rules"
  kind    = "zone"
  phase   = "http_request_firewall_custom"

  rules = [
    for r in var.reglas_personalizadas : {
      ref         = r.ref
      description = r.descripcion
      expression  = r.expresion
      action      = r.accion
    }
  ]
}

# ---------------------------------------------------------------------------
# Rate limiting. Panel: Security › Security rules › Create rule › Rate limiting rules.
# Free admite una regla, con periodo y bloqueo de 10 s.
# ---------------------------------------------------------------------------
resource "cloudflare_ruleset" "rate_limit" {
  count = var.rate_limit == null ? 0 : 1

  zone_id = var.zone_id
  name    = "Rate limiting"
  kind    = "zone"
  phase   = "http_ratelimit"

  rules = [
    {
      ref         = "login_por_ip"
      action      = "block"
      expression  = "(http.request.uri.path eq \"${var.rate_limit.ruta}\")"
      description = "Login: límite por IP"
      ratelimit = {
        characteristics     = ["cf.colo.id", "ip.src"]
        period              = var.rate_limit.periodo
        requests_per_period = var.rate_limit.peticiones
        mitigation_timeout  = var.rate_limit.bloqueo
      }
    }
  ]
}
