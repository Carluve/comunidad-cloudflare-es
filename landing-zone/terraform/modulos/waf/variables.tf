variable "zone_id" {
  description = "ID de la zona."
  type        = string
}

variable "plan_de_pago" {
  description = "true si la zona es Pro, Business o Enterprise (necesario para el Cloudflare Managed Ruleset)."
  type        = bool
}

variable "accion_managed" {
  description = "Acción de todo el Cloudflare Managed Ruleset: \"log\" la primera semana; null para la acción por defecto de cada regla."
  type        = string
  default     = "log"
  nullable    = true
}

variable "reglas_personalizadas" {
  description = "Reglas personalizadas en orden de ejecución. ref es un identificador estable que no debes cambiar."
  type = list(object({
    ref         = string
    descripcion = string
    expresion   = string
    accion      = string
  }))
  default = []
}

variable "rate_limit" {
  description = "Regla de rate limiting del login. null para no crearla."
  type = object({
    ruta       = string
    peticiones = number
    periodo    = number
    bloqueo    = number
  })
  default = null
}
