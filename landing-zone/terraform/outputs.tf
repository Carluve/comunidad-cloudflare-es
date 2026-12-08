output "zone_id" {
  description = "ID de la zona (null si no hay zona)."
  value       = local.zone_id
}

output "name_servers" {
  description = "Servidores de nombres que tienes que poner en tu registrador (zona nueva)."
  value       = local.con_zona ? module.zona[0].name_servers : null
}

output "dnssec_ds" {
  description = "Registro DS para el registrador, cuando la zona ya resuelva por Cloudflare."
  value       = local.con_zona ? module.zona[0].dnssec_ds : null
}

output "tokens" {
  description = "Valor de cada token de CI. Léelo con terraform output -json tokens y guárdalo directamente en el gestor de secretos del CI."
  value       = length(var.tokens) > 0 ? module.tokens[0].valores : {}
  sensitive   = true
}

output "token_wrangler" {
  description = "Token de despliegue de Wrangler (CLOUDFLARE_API_TOKEN del CI)."
  value       = var.workers.activar ? module.workers[0].token_despliegue : null
  sensitive   = true
}

output "secrets_store_id" {
  description = "ID de la tienda de secretos, para wrangler.jsonc."
  value       = var.workers.activar ? module.workers[0].secrets_store_id : null
}

output "access_aplicaciones" {
  description = "ID de cada aplicación de Access."
  value       = var.access.activar ? module.access[0].aplicaciones : {}
}

output "access_token_servicio" {
  description = "client_id y client_secret del token de servicio de Access."
  value       = var.access.activar ? module.access[0].token_servicio : null
  sensitive   = true
}

output "logpush" {
  description = "Bucket y trabajos de Logpush."
  value = var.logpush.activar ? {
    bucket   = module.logpush[0].bucket
    trabajos = module.logpush[0].trabajos
  } : null
}

output "miembros" {
  description = "Estado de las invitaciones."
  value       = length(var.miembros) > 0 ? module.miembros[0].estado : {}
}
