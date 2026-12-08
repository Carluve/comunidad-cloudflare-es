output "aplicaciones" {
  description = "ID de cada aplicación de Access. Su AUD tag está en el panel y sirve para validar el JWT."
  value       = { for k, a in cloudflare_zero_trust_access_application.this : k => a.id }
}

output "token_servicio_id" {
  description = "ID del token de servicio (null si no se crea)."
  value       = one(cloudflare_zero_trust_access_service_token.ci[*].id)
}

output "token_servicio" {
  description = "client_id y client_secret del token de servicio, para las cabeceras CF-Access-Client-Id y CF-Access-Client-Secret."
  value = var.token_servicio ? {
    client_id     = cloudflare_zero_trust_access_service_token.ci[0].client_id
    client_secret = cloudflare_zero_trust_access_service_token.ci[0].client_secret
  } : null
  sensitive = true
}
