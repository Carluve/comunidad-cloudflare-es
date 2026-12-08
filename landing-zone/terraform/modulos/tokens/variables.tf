variable "account_id" {
  description = "ID de la cuenta."
  type        = string
}

variable "zone_id" {
  description = "ID de la zona para los tokens de ámbito \"zona\". null si no hay zona."
  type        = string
  default     = null
}

variable "tokens" {
  description = "Mapa nombre => { ambito = \"cuenta\" | \"zona\", permisos = [nombres de API], ips = [CIDR], caduca = RFC 3339 }."
  type = map(object({
    ambito   = string
    permisos = list(string)
    ips      = optional(list(string), [])
    caduca   = string
  }))
  default = {}
}
