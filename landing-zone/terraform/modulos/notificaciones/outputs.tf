output "alertas" {
  description = "ID de cada notificación creada, por tipo."
  value       = { for k, p in cloudflare_notification_policy.this : k => p.id }
}
