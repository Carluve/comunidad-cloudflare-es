variable "account_id" {
  description = "ID de la cuenta."
  type        = string
}

variable "sufijo" {
  description = "Sufijo para los nombres (normalmente el entorno: prod, staging)."
  type        = string
}

variable "dominio_correo" {
  description = "Dominio de correo del equipo que puede entrar, por ejemplo empresa.com."
  type        = string
}

variable "aplicaciones" {
  description = "Mapa nombre => hostname (con ruta opcional) que Access protege, por ejemplo { \"Panel\" = \"admin.example.com\" }."
  type        = map(string)
  default     = {}
}

variable "duracion_sesion" {
  description = "Duración de la sesión de Access, en formato Go (\"8h\", \"30m\"). Corta para lo sensible."
  type        = string
  default     = "8h"
}

variable "token_servicio" {
  description = "Crear un token de servicio para CI y una política Service Auth."
  type        = bool
  default     = false
}

variable "duracion_token_servicio" {
  description = "Validez del token de servicio (\"8760h\" = 1 año). Rótalo antes y activa la alerta de caducidad."
  type        = string
  default     = "8760h"
}
