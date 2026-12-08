output "rulesets" {
  description = "IDs de los rulesets creados."
  value = {
    managed    = one(cloudflare_ruleset.managed[*].id)
    custom     = one(cloudflare_ruleset.custom[*].id)
    rate_limit = one(cloudflare_ruleset.rate_limit[*].id)
  }
}
