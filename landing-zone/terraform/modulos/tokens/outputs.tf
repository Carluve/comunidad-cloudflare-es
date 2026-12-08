output "ids" {
  description = "ID de cada token."
  value       = { for k, t in cloudflare_account_token.this : k => t.id }
}

output "valores" {
  description = "Valor de cada token. Léelo con terraform output -json tokens y guárdalo directamente en el gestor de secretos del CI."
  value       = { for k, t in cloudflare_account_token.this : k => t.value }
  sensitive   = true
}
