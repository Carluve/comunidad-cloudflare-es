variable "account_id" {
  description = "ID de la cuenta."
  type        = string
}

variable "sufijo" {
  description = "Sufijo para los nombres (normalmente el entorno)."
  type        = string
}

variable "correos" {
  description = "Correos que reciben las alertas. Mejor una lista del equipo que una persona."
  type        = list(string)
  default     = []
}

variable "webhook_url" {
  description = "URL del webhook del canal del equipo. Sensible: pásala con TF_VAR_webhook_url."
  type        = string
  default     = null
  sensitive   = true
}

variable "presupuesto_usd" {
  description = "Umbral de gasto por uso de la cuenta, en dólares. null para no crear la alerta."
  type        = number
  default     = null
}

variable "logpush_enterprise" {
  description = "Crear la alerta de trabajo de Logpush desactivado (la documentación la da para Enterprise)."
  type        = bool
  default     = false
}

variable "token_servicio_access" {
  description = "Crear la alerta de caducidad de los tokens de servicio de Access."
  type        = bool
  default     = false
}
