# Todas las variables de la landing zone. Los valores van en terraform.tfvars
# (copia terraform.tfvars.example). Cada bloque se activa o desactiva con su
# variable, para que puedas empezar pequeño y crecer.

# ---------------------------------------------------------------------------
# Básico
# ---------------------------------------------------------------------------
variable "account_id" {
  description = "ID de la cuenta de Cloudflare (Search o Cmd/Ctrl+K › «Copy account ID»). No es secreto, pero no lo publiques."
  type        = string

  validation {
    condition     = can(regex("^[0-9a-f]{32}$", var.account_id))
    error_message = "El ID de cuenta son 32 caracteres hexadecimales."
  }
}

variable "entorno" {
  description = "Nombre corto del entorno: prod, staging... Se usa como sufijo en los nombres."
  type        = string
  default     = "prod"
}

# ---------------------------------------------------------------------------
# Cuenta (01) y miembros (02)
# ---------------------------------------------------------------------------
variable "cuenta" {
  description = "Ajustes de la cuenta existente. Con gestionar = true, Terraform la importa y aplica nombre, 2FA obligatoria y correo de abusos."
  type = object({
    gestionar    = optional(bool, false)
    nombre       = optional(string)
    exigir_2fa   = optional(bool, true)
    email_abusos = optional(string)
  })
  default = {}

  validation {
    condition     = !var.cuenta.gestionar || var.cuenta.nombre != null
    error_message = "Con cuenta.gestionar = true tienes que poner cuenta.nombre."
  }
}

variable "miembros" {
  description = "Miembros con roles de toda la cuenta: correo => [nombres de rol del panel]."
  type        = map(list(string))
  default     = {}
}

# ---------------------------------------------------------------------------
# Zona (04)
# ---------------------------------------------------------------------------
variable "zona" {
  description = "Dominio y su línea base. null para no gestionar ninguna zona (por ejemplo, una cuenta solo de Workers)."
  type = object({
    nombre       = string
    plan         = optional(string, "free")
    id_existente = optional(string)
    modo_ssl     = optional(string, "strict")
    tls_minimo   = optional(string, "1.2")
    dnssec       = optional(bool, true)
  })
  default = null

  validation {
    condition     = var.zona == null || contains(["free", "pro", "business", "enterprise"], try(var.zona.plan, "free"))
    error_message = "zona.plan tiene que ser free, pro, business o enterprise."
  }
}

# ---------------------------------------------------------------------------
# WAF (04)
# ---------------------------------------------------------------------------
variable "waf" {
  description = "WAF de la zona: acción del managed ruleset, reglas personalizadas y rate limiting del login."
  type = object({
    accion_managed = optional(string, "log")
    reglas_personalizadas = optional(list(object({
      ref         = string
      descripcion = string
      expresion   = string
      accion      = string
    })), [])
    rate_limit = optional(object({
      ruta       = string
      peticiones = number
      periodo    = number
      bloqueo    = number
    }))
  })
  default = {}
}

# ---------------------------------------------------------------------------
# Tokens (02)
# ---------------------------------------------------------------------------
variable "tokens" {
  description = "Tokens de cuenta para CI y scripts: nombre => { ambito, permisos, ips, caduca }."
  type = map(object({
    ambito   = string
    permisos = list(string)
    ips      = optional(list(string), [])
    caduca   = string
  }))
  default = {}
}

# ---------------------------------------------------------------------------
# Access (05)
# ---------------------------------------------------------------------------
variable "access" {
  description = "Paneles internos detrás de Access. Requiere la organización de Zero Trust creada en el panel."
  type = object({
    activar                 = optional(bool, false)
    dominio_correo          = optional(string)
    aplicaciones            = optional(map(string), {})
    duracion_sesion         = optional(string, "8h")
    token_servicio          = optional(bool, false)
    duracion_token_servicio = optional(string, "8760h")
  })
  default = {}

  validation {
    condition     = !var.access.activar || var.access.dominio_correo != null
    error_message = "Con access.activar = true tienes que poner access.dominio_correo."
  }
}

# ---------------------------------------------------------------------------
# Logpush (03)
# ---------------------------------------------------------------------------
variable "logpush" {
  description = "Exportación de registros a un bucket de R2 con borrado automático."
  type = object({
    activar          = optional(bool, false)
    bucket           = optional(string)
    jurisdiccion     = optional(string, "default")
    retencion_dias   = optional(number, 365)
    conjuntos_cuenta = optional(list(string), ["audit_logs_v2"])
    conjuntos_zona   = optional(list(string), ["firewall_events"])
    excluir_ataques  = optional(bool, true)
    caducidad_token  = optional(string)
  })
  default = {}

  validation {
    condition     = !var.logpush.activar || (var.logpush.bucket != null && var.logpush.caducidad_token != null)
    error_message = "Con logpush.activar = true tienes que poner logpush.bucket y logpush.caducidad_token."
  }
}

# ---------------------------------------------------------------------------
# Notificaciones (03)
# ---------------------------------------------------------------------------
variable "notificaciones" {
  description = "Alertas de plataforma a correo y, si hay, a un webhook."
  type = object({
    activar            = optional(bool, true)
    correos            = optional(list(string), [])
    presupuesto_usd    = optional(number)
    logpush_enterprise = optional(bool, false)
  })
  default = {}
}

variable "webhook_url" {
  description = "URL del webhook del canal del equipo. Sensible: pásala con la variable de entorno TF_VAR_webhook_url."
  type        = string
  default     = null
  sensitive   = true
}

# ---------------------------------------------------------------------------
# Workers (06)
# ---------------------------------------------------------------------------
variable "workers" {
  description = "Token de despliegue de Wrangler para CI y, opcionalmente, Secrets Store."
  type = object({
    activar         = optional(bool, false)
    ips_ci          = optional(list(string), [])
    caducidad_token = optional(string)
    secrets_store   = optional(bool, false)
  })
  default = {}

  validation {
    condition     = !var.workers.activar || var.workers.caducidad_token != null
    error_message = "Con workers.activar = true tienes que poner workers.caducidad_token."
  }
}
