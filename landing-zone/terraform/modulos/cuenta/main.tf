# Ajustes de la cuenta que ya existe: nombre, 2FA obligatoria y correo de abusos.
#
# Importante: este recurso NO crea la cuenta. La raíz lo importa con un bloque
# `import` (ver ../../main.tf). Sin ese import, Terraform intentaría crear una
# cuenta Free nueva. Panel equivalente:
#   Manage account › Members › 2FA Enforcement  (exigir 2FA)
resource "cloudflare_account" "this" {
  name = var.nombre

  settings = {
    enforce_twofactor   = var.exigir_2fa
    abuse_contact_email = var.email_abusos
  }

  lifecycle {
    # Nunca borres la cuenta desde Terraform por accidente.
    prevent_destroy = true
  }
}
