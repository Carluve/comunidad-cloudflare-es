variable "account_id" {
  description = "ID de la cuenta."
  type        = string
}

variable "miembros" {
  description = "Mapa correo => lista de nombres de rol de cuenta (por ejemplo [\"Administrator Read Only\"])."
  type        = map(list(string))
  default     = {}
}
