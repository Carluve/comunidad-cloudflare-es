output "bucket" {
  description = "Bucket de R2 de los registros."
  value       = cloudflare_r2_bucket.logs.name
}

output "trabajos" {
  description = "ID de cada trabajo de Logpush."
  value = merge(
    { for k, j in cloudflare_logpush_job.cuenta : k => j.id },
    { for k, j in cloudflare_logpush_job.zona : k => j.id }
  )
}
