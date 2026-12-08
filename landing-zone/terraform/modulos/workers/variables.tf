variable "account_id" {
  description = "ID de la cuenta."
  type        = string
}

variable "zone_id" {
  description = "Zona donde los Workers tienen rutas o dominios propios. null si solo usas la cuenta."
  type        = string
  default     = null
}

variable "sufijo" {
  description = "Sufijo para los nombres (normalmente el entorno)."
  type        = string
}

variable "ips_ci" {
  description = "Rangos CIDR desde los que sale tu CI. Vacío = sin filtro de IP (no recomendado)."
  type        = list(string)
  default     = []
}

variable "caducidad_token" {
  description = "Caducidad del token de despliegue (RFC 3339)."
  type        = string
}

variable "secrets_store" {
  description = "Crear la tienda de secretos de la cuenta (solo puede haber una)."
  type        = bool
  default     = false
}
