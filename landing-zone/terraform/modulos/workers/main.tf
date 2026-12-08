# Plataforma de Workers: lo que rodea a los Workers, no su código.
#
# Decisión (landing-zone/decisiones.md, D8): el código, las versiones, los bindings y
# los secretos de cada Worker los gestiona Wrangler desde CI con su wrangler.jsonc.
# Si Terraform declarase también el Worker, cada herramienta desharía los cambios
# de la otra. Aquí solo va:
#   1. El token de cuenta con el que CI ejecuta `wrangler deploy`.
#   2. (Opcional) La tienda de secretos de cuenta (Secrets Store, beta abierta).

# ---------------------------------------------------------------------------
# 1. Token de despliegue para Wrangler.
# Panel: Manage account › Account API tokens › Create Token › plantilla
# "Edit Cloudflare Workers" (la oficial, más amplia). Este es más estrecho:
# añade permisos si tus Workers usan KV, R2, D1, colas, etc.
# ---------------------------------------------------------------------------
data "cloudflare_account_api_token_permission_groups_list" "cuenta" {
  for_each = toset(["Workers Scripts Write", "Account Settings Read"])

  account_id = var.account_id
  name       = each.value
  scope      = "com.cloudflare.api.account"
}

data "cloudflare_account_api_token_permission_groups_list" "rutas" {
  count = var.zone_id == null ? 0 : 1

  account_id = var.account_id
  name       = "Workers Routes Write"
  scope      = "com.cloudflare.api.account.zone"
}

resource "cloudflare_account_token" "despliegue" {
  account_id = var.account_id
  name       = "ci-wrangler-${var.sufijo}"

  policies = concat(
    [{
      effect            = "allow"
      permission_groups = [for k, d in data.cloudflare_account_api_token_permission_groups_list.cuenta : { id = d.result[0].id }]
      resources         = jsonencode({ "com.cloudflare.api.account.${var.account_id}" = "*" })
    }],
    var.zone_id == null ? [] : [{
      effect            = "allow"
      permission_groups = [{ id = data.cloudflare_account_api_token_permission_groups_list.rutas[0].result[0].id }]
      resources         = jsonencode({ "com.cloudflare.api.account.zone.${var.zone_id}" = "*" })
    }]
  )

  condition = length(var.ips_ci) == 0 ? null : {
    request_ip = { in = var.ips_ci }
  }

  expires_on = var.caducidad_token
}

# ---------------------------------------------------------------------------
# 2. Secrets Store (beta abierta): una tienda por cuenta y hasta 100 secretos.
# Panel: Secrets Store. Si ya existe una tienda (se crea sola cuando un
# administrador entra en esa página), impórtala en lugar de crear otra.
# Los VALORES de los secretos no se ponen aquí: quedarían en el estado. Cárgalos
# con `wrangler secrets-store secret create <STORE_ID> --name ... --remote` o en el panel.
# ---------------------------------------------------------------------------
resource "cloudflare_secrets_store" "this" {
  count = var.secrets_store ? 1 : 0

  account_id = var.account_id
  name       = "secretos-${var.sufijo}"
}
