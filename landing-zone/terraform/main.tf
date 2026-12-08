# Landing zone de Cloudflare en Terraform: una llamada por bloque, cada una
# activable desde terraform.tfvars. Los bloques siguen la numeración de
# landing-zone/ (01 cuenta, 02 identidad, 03 registros, 04 zona, 05 Zero Trust,
# 06 Workers). Revisa SIEMPRE `terraform plan` antes de aplicar.
#
# Por qué módulos finos: la guía oficial recomienda pocos módulos y carpetas por
# cuenta › zona › producto. Cada llamada de aquí se puede mover a su propia
# carpeta y estado copiándola tal cual (landing-zone/decisiones.md, D7).

locals {
  sufijo   = var.entorno
  con_zona = var.zona != null
  zone_id  = local.con_zona ? module.zona[0].zone_id : null
}

# ---------------------------------------------------------------------------
# 01 · Cuenta: se importa (nunca se crea) si cuenta.gestionar = true.
# ---------------------------------------------------------------------------
import {
  for_each = var.cuenta.gestionar ? toset([var.account_id]) : toset([])
  to       = module.cuenta[0].cloudflare_account.this
  id       = each.value
}

module "cuenta" {
  source = "./modulos/cuenta"
  count  = var.cuenta.gestionar ? 1 : 0

  nombre       = var.cuenta.nombre
  exigir_2fa   = var.cuenta.exigir_2fa
  email_abusos = var.cuenta.email_abusos
}

# ---------------------------------------------------------------------------
# 02 · Miembros y tokens
# ---------------------------------------------------------------------------
module "miembros" {
  source = "./modulos/miembros"
  count  = length(var.miembros) > 0 ? 1 : 0

  account_id = var.account_id
  miembros   = var.miembros
}

module "tokens" {
  source = "./modulos/tokens"
  count  = length(var.tokens) > 0 ? 1 : 0

  account_id = var.account_id
  zone_id    = local.zone_id
  tokens     = var.tokens
}

# ---------------------------------------------------------------------------
# 04 · Zona y WAF. Si la zona ya existe, se importa con zona.id_existente.
# ---------------------------------------------------------------------------
import {
  for_each = local.con_zona && try(var.zona.id_existente, null) != null ? toset([var.zona.id_existente]) : toset([])
  to       = module.zona[0].cloudflare_zone.this
  id       = each.value
}

module "zona" {
  source = "./modulos/zona-base"
  count  = local.con_zona ? 1 : 0

  account_id = var.account_id
  nombre     = var.zona.nombre
  modo_ssl   = var.zona.modo_ssl
  tls_minimo = var.zona.tls_minimo
  dnssec     = var.zona.dnssec
}

module "waf" {
  source = "./modulos/waf"
  count  = local.con_zona ? 1 : 0

  zone_id               = local.zone_id
  plan_de_pago          = var.zona.plan != "free"
  accion_managed        = var.waf.accion_managed
  reglas_personalizadas = var.waf.reglas_personalizadas
  rate_limit            = var.waf.rate_limit
}

# ---------------------------------------------------------------------------
# 05 · Access
# ---------------------------------------------------------------------------
module "access" {
  source = "./modulos/access"
  count  = var.access.activar ? 1 : 0

  account_id              = var.account_id
  sufijo                  = local.sufijo
  dominio_correo          = var.access.dominio_correo
  aplicaciones            = var.access.aplicaciones
  duracion_sesion         = var.access.duracion_sesion
  token_servicio          = var.access.token_servicio
  duracion_token_servicio = var.access.duracion_token_servicio
}

# ---------------------------------------------------------------------------
# 03 · Logpush y notificaciones
# ---------------------------------------------------------------------------
module "logpush" {
  source = "./modulos/logpush"
  count  = var.logpush.activar ? 1 : 0

  account_id       = var.account_id
  zone_id          = local.zone_id
  bucket           = var.logpush.bucket
  jurisdiccion     = var.logpush.jurisdiccion
  retencion_dias   = var.logpush.retencion_dias
  conjuntos_cuenta = var.logpush.conjuntos_cuenta
  conjuntos_zona   = var.logpush.conjuntos_zona
  excluir_ataques  = var.logpush.excluir_ataques
  caducidad_token  = var.logpush.caducidad_token
}

module "notificaciones" {
  source = "./modulos/notificaciones"
  count  = var.notificaciones.activar ? 1 : 0

  account_id            = var.account_id
  sufijo                = local.sufijo
  correos               = var.notificaciones.correos
  webhook_url           = var.webhook_url
  presupuesto_usd       = var.notificaciones.presupuesto_usd
  logpush_enterprise    = var.logpush.activar && var.notificaciones.logpush_enterprise
  token_servicio_access = var.access.activar && var.access.token_servicio
}

# ---------------------------------------------------------------------------
# 06 · Workers: token de despliegue para Wrangler y Secrets Store.
# ---------------------------------------------------------------------------
module "workers" {
  source = "./modulos/workers"
  count  = var.workers.activar ? 1 : 0

  account_id      = var.account_id
  zone_id         = local.zone_id
  sufijo          = local.sufijo
  ips_ci          = var.workers.ips_ci
  caducidad_token = var.workers.caducidad_token
  secrets_store   = var.workers.secrets_store
}
