variable "account_id" {
  description = "ID de la cuenta."
  type        = string
}

variable "nombre" {
  description = "Dominio de la zona, por ejemplo example.com."
  type        = string
}

variable "modo_ssl" {
  description = "Modo de cifrado: \"strict\" = Full (strict). Usa \"full\" solo mientras instalas el certificado del origen."
  type        = string
  default     = "strict"

  validation {
    condition     = contains(["strict", "full"], var.modo_ssl)
    error_message = "Usa \"strict\" o, de forma temporal, \"full\". \"flexible\" deja el tramo al origen sin cifrar."
  }
}

variable "tls_minimo" {
  description = "Versión mínima de TLS: \"1.2\" (recomendado) o \"1.3\"."
  type        = string
  default     = "1.2"

  validation {
    condition     = contains(["1.2", "1.3"], var.tls_minimo)
    error_message = "Usa \"1.2\" o \"1.3\"."
  }
}

variable "dnssec" {
  description = "Activar DNSSEC. Apágalo durante una migración de DNS."
  type        = bool
  default     = true
}
