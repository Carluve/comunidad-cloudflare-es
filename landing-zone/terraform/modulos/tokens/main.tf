# Tokens de cuenta (Account API tokens) para CI y scripts: uno por consumidor,
# con permisos mínimos, filtro de IP y caducidad.
#
# Panel equivalente: Manage account › Account API tokens › Create Token.
# El token que ejecuta Terraform necesita el permiso Account › Account API Tokens › Edit.
# El VALOR de cada token queda en el estado de Terraform: protege el bucket del estado.
#
# Los permisos se buscan por su nombre de API ("DNS Write", "Workers Scripts Write"...),
# que es el de https://developers.cloudflare.com/fundamentals/api/reference/permissions/
# (el panel dice "Edit" donde la API dice "Write"). La documentación avisa de que los
# nombres pueden cambiar y que lo estable es el id: revisa el plan.

locals {
  ambito_api = {
    cuenta = "com.cloudflare.api.account"
    zona   = "com.cloudflare.api.account.zone"
  }

  # Cada par (permiso, ámbito) se busca una sola vez.
  permisos = toset(flatten([
    for nombre, t in var.tokens : [for p in t.permisos : "${t.ambito}|${p}"]
  ]))

  recurso = {
    cuenta = jsonencode({ "com.cloudflare.api.account.${var.account_id}" = "*" })
    zona   = var.zone_id == null ? null : jsonencode({ "com.cloudflare.api.account.zone.${var.zone_id}" = "*" })
  }
}

data "cloudflare_account_api_token_permission_groups_list" "this" {
  for_each = local.permisos

  account_id = var.account_id
  name       = split("|", each.value)[1]
  scope      = local.ambito_api[split("|", each.value)[0]]
}

resource "cloudflare_account_token" "this" {
  for_each = var.tokens

  account_id = var.account_id
  name       = each.key

  policies = [{
    effect = "allow"
    permission_groups = [
      for p in each.value.permisos : {
        id = data.cloudflare_account_api_token_permission_groups_list.this["${each.value.ambito}|${p}"].result[0].id
      }
    ]
    resources = local.recurso[each.value.ambito]
  }]

  condition = length(each.value.ips) == 0 ? null : {
    request_ip = { in = each.value.ips }
  }

  expires_on = each.value.caduca

  lifecycle {
    precondition {
      condition     = contains(["cuenta", "zona"], each.value.ambito)
      error_message = "El ámbito del token ${each.key} tiene que ser \"cuenta\" o \"zona\"."
    }
    precondition {
      condition     = each.value.ambito != "zona" || var.zone_id != null
      error_message = "El token ${each.key} es de zona, pero no hay zona."
    }
  }
}
