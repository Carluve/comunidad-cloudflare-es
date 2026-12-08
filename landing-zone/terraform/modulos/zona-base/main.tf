# Línea base de una zona: Full (strict), TLS 1.2 mínimo, TLS 1.3, siempre HTTPS,
# DNSSEC y Smart Tiered Cache. Ver landing-zone/04-linea-base-por-zona.md.
#
# Si la zona ya existe, la raíz la importa con un bloque `import` (zona.id_existente).
# El plan de la zona (Free, Pro...) NO se cambia aquí: eso es facturación y se
# hace en el panel (Overview de la zona › Plan).

resource "cloudflare_zone" "this" {
  account = {
    id = var.account_id
  }
  name = var.nombre
  type = "full"

  lifecycle {
    prevent_destroy = true
  }
}

locals {
  ajustes = {
    # Panel: SSL/TLS › Overview › Configure. "strict" = Full (strict).
    # Cuidado: con "strict" el origen necesita un certificado válido o verás el error 526.
    ssl = var.modo_ssl
    # Panel: SSL/TLS › Edge Certificates › Minimum TLS Version. Por defecto Cloudflare deja 1.0.
    min_tls_version = var.tls_minimo
    # Panel: SSL/TLS › Edge Certificates › TLS 1.3. "zrt" activaría además 0-RTT.
    tls_1_3 = "on"
    # Panel: SSL/TLS › Edge Certificates › Always Use HTTPS.
    always_use_https = "on"
    # Panel: SSL/TLS › Edge Certificates › Automatic HTTPS Rewrites.
    automatic_https_rewrites = "on"
  }
  # HSTS (setting_id "security_header") se deja fuera a propósito: actívalo a mano
  # cuando todo lo anterior lleve semanas estable.
}

resource "cloudflare_zone_setting" "this" {
  for_each = local.ajustes

  zone_id    = cloudflare_zone.this.id
  setting_id = each.key
  value      = each.value
}

# Panel: DNS › Settings › Enable DNSSEC. Después copia el registro DS (output)
# en tu registrador, salvo que soporte CDS/CDNSKEY o uses Cloudflare Registrar.
resource "cloudflare_zone_dnssec" "this" {
  count = var.dnssec ? 1 : 0

  zone_id = cloudflare_zone.this.id
  status  = "active"
}

# Panel: Caching › Tiered Cache › Smart Tiered Cache. Todos los planes, sin coste.
resource "cloudflare_tiered_cache" "this" {
  zone_id = cloudflare_zone.this.id
  value   = "on"
}
