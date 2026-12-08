output "zone_id" {
  description = "ID de la zona."
  value       = cloudflare_zone.this.id
}

output "name_servers" {
  description = "Servidores de nombres que tienes que poner en tu registrador."
  value       = cloudflare_zone.this.name_servers
}

output "dnssec_ds" {
  description = "Registro DS para el registrador (null si DNSSEC está apagado)."
  value       = var.dnssec ? cloudflare_zone_dnssec.this[0].ds : null
}
