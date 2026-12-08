# Logpush a R2: un bucket privado para registros, una regla de ciclo de vida
# que borra lo antiguo, un token limitado a ese bucket y un trabajo por conjunto.
#
# Coste (08-12-2026): 25 GB/mes incluidos hacia R2, luego 0,03 $/GB, más el
# almacenamiento de R2 (0,015 $/GB-mes en Standard). Ver landing-zone/03-auditoria-y-registros.md.
# Panel equivalente: página Logpush de la cuenta o de la zona › Create a Logpush job › R2 Object Storage.

resource "cloudflare_r2_bucket" "logs" {
  account_id   = var.account_id
  name         = var.bucket
  jurisdiction = var.jurisdiccion

  lifecycle {
    prevent_destroy = true
  }
}

# Panel: R2 object storage › tu bucket › Settings › Object Lifecycle Rules › Add rule.
resource "cloudflare_r2_bucket_lifecycle" "logs" {
  account_id   = var.account_id
  bucket_name  = cloudflare_r2_bucket.logs.name
  jurisdiction = var.jurisdiccion

  rules = [{
    id         = "borrar-registros-antiguos"
    enabled    = true
    conditions = { prefix = "" }
    delete_objects_transition = {
      condition = {
        type    = "Age"
        max_age = var.retencion_dias * 86400
      }
    }
  }]
}

# Token de cuenta limitado a ESTE bucket. Sus credenciales S3 son:
#   Access Key ID     = id del token
#   Secret Access Key = SHA-256 del valor del token
# (https://developers.cloudflare.com/r2/api/tokens/#get-s3-api-credentials-from-an-api-token)
data "cloudflare_account_api_token_permission_groups_list" "r2_escritura" {
  account_id = var.account_id
  name       = "Workers R2 Storage Bucket Item Write"
  scope      = "com.cloudflare.edge.r2.bucket"
}

resource "cloudflare_account_token" "logpush" {
  account_id = var.account_id
  name       = "logpush-${var.bucket}-r2-escritura"

  policies = [{
    effect            = "allow"
    permission_groups = [{ id = data.cloudflare_account_api_token_permission_groups_list.r2_escritura.result[0].id }]
    resources = jsonencode({
      "com.cloudflare.edge.r2.bucket.${var.account_id}_${var.jurisdiccion}_${var.bucket}" = "*"
    })
  }]

  expires_on = var.caducidad_token
}

locals {
  destino = {
    for c in concat(var.conjuntos_cuenta, var.conjuntos_zona) : c =>
    "r2://${var.bucket}/${c}/{DATE}?account-id=${var.account_id}&access-key-id=${cloudflare_account_token.logpush.id}&secret-access-key=${sha256(cloudflare_account_token.logpush.value)}"
  }
}

# Conjuntos de cuenta (por ejemplo audit_logs_v2).
resource "cloudflare_logpush_job" "cuenta" {
  for_each = toset(var.conjuntos_cuenta)

  account_id       = var.account_id
  name             = "${each.value}-r2"
  dataset          = each.value
  destination_conf = local.destino[each.value]
  enabled          = true
}

# Conjuntos de zona (por ejemplo firewall_events). La disponibilidad de cada
# conjunto depende de los productos de la zona (ver sin confirmar).
resource "cloudflare_logpush_job" "zona" {
  for_each = var.zone_id == null ? toset([]) : toset(var.conjuntos_zona)

  zone_id               = var.zone_id
  name                  = "${each.value}-r2"
  dataset               = each.value
  destination_conf      = local.destino[each.value]
  enabled               = true
  filter_attack_traffic = var.excluir_ataques
}
