output "estado" {
  description = "Estado de cada invitación (pending o accepted)."
  value       = { for k, m in cloudflare_account_member.this : k => m.status }
}
