variable "account_id" {
  description = "ID de la cuenta."
  type        = string
}

variable "zone_id" {
  description = "ID de la zona para los conjuntos de zona. null si no hay zona."
  type        = string
  default     = null
}

variable "bucket" {
  description = "Nombre del bucket de R2 para los registros (privado, solo para esto)."
  type        = string
}

variable "jurisdiccion" {
  description = "Jurisdicción del bucket: \"default\", \"eu\" (datos en la UE) o \"fedramp\"."
  type        = string
  default     = "default"
}

variable "retencion_dias" {
  description = "Días que se guardan los registros antes de borrarse."
  type        = number
  default     = 365
}

variable "conjuntos_cuenta" {
  description = "Conjuntos de datos de cuenta que se exportan."
  type        = list(string)
  default     = ["audit_logs_v2"]
}

variable "conjuntos_zona" {
  description = "Conjuntos de datos de zona que se exportan. http_requests es el más voluminoso."
  type        = list(string)
  default     = ["firewall_events"]
}

variable "excluir_ataques" {
  description = "Excluir el tráfico de ataques DDoS de los registros de zona (menos volumen y menos coste)."
  type        = bool
  default     = true
}

variable "caducidad_token" {
  description = "Caducidad del token de escritura en R2 (RFC 3339). Cuando caduque, Logpush dejará de escribir: rótalo antes."
  type        = string
}
