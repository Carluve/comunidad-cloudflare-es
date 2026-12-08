# Access: paneles internos detrás de identidad, sin VPN.
#
# Requisito previo, una sola vez y en el panel: crear la organización de Zero Trust
# (Zero Trust › elegir team name y plan; Free admite hasta 50 usuarios) y conectar
# tu proveedor de identidad (Zero Trust › Integrations › Identity providers).
# Ver landing-zone/05-zero-trust.md.

# ---------------------------------------------------------------------------
# Políticas reutilizables. Panel: Zero Trust › Access controls › Policies.
# ---------------------------------------------------------------------------
resource "cloudflare_zero_trust_access_policy" "equipo" {
  account_id       = var.account_id
  name             = "Equipo (${var.dominio_correo})"
  decision         = "allow"
  session_duration = var.duracion_sesion

  include = [{
    email_domain = { domain = var.dominio_correo }
  }]
}

# Token de servicio para máquinas y CI.
# Panel: Zero Trust › Access controls › Service credentials › Service Tokens.
# El client_secret queda en el estado de Terraform y solo se ve una vez en el panel.
resource "cloudflare_zero_trust_access_service_token" "ci" {
  count = var.token_servicio ? 1 : 0

  account_id = var.account_id
  name       = "ci-${var.sufijo}"
  duration   = var.duracion_token_servicio
}

resource "cloudflare_zero_trust_access_policy" "maquinas" {
  count = var.token_servicio ? 1 : 0

  account_id = var.account_id
  name       = "Máquinas (token de servicio ci-${var.sufijo})"
  decision   = "non_identity" # en el panel se llama Service Auth

  include = [{
    service_token = { token_id = cloudflare_zero_trust_access_service_token.ci[0].id }
  }]
}

locals {
  politicas = concat(
    [{ id = cloudflare_zero_trust_access_policy.equipo.id, precedence = 1 }],
    var.token_servicio ? [{ id = cloudflare_zero_trust_access_policy.maquinas[0].id, precedence = 2 }] : []
  )
}

# ---------------------------------------------------------------------------
# Aplicaciones. Panel: Zero Trust › Access controls › Applications ›
# Create new application › Self-hosted and private › Add public hostname.
# ---------------------------------------------------------------------------
resource "cloudflare_zero_trust_access_application" "this" {
  for_each = var.aplicaciones

  account_id           = var.account_id
  name                 = each.key
  type                 = "self_hosted"
  session_duration     = var.duracion_sesion
  app_launcher_visible = false

  destinations = [{
    type = "public"
    uri  = each.value
  }]

  policies = local.politicas
}
