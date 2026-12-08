output "token_despliegue" {
  description = "Valor del token de Wrangler para CI (CLOUDFLARE_API_TOKEN). Guárdalo directamente en el gestor de secretos del CI."
  value       = cloudflare_account_token.despliegue.value
  sensitive   = true
}

output "secrets_store_id" {
  description = "ID de la tienda de secretos, para el binding secrets_store_secrets de wrangler.jsonc (null si no se crea)."
  value       = one(cloudflare_secrets_store.this[*].id)
}
