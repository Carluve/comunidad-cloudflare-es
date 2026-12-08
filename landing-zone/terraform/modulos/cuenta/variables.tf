variable "nombre" {
  description = "Nombre de la cuenta tal y como quieres verlo en el panel (máximo 65 bytes)."
  type        = string
}

variable "exigir_2fa" {
  description = "Exigir 2FA a todos los miembros (2FA Enforcement)."
  type        = bool
  default     = true
}

variable "email_abusos" {
  description = "Correo al que Cloudflare envía los avisos de abuso. null para no tocarlo."
  type        = string
  default     = null
}
