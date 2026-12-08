[Inicio](../README.md) › [Guías](README.md) › Terraform mínimo

# Terraform mínimo para las cuentas de una organización

> **En una frase:** El ejemplo más pequeño que sirve de verdad: un fichero de variables con tus cuentas y zonas, y Terraform deja todas las zonas con la misma línea base de TLS. Lo demás se añade cuando haga falta.

```mermaid
flowchart LR
    V["cuentas.auto.tfvars: cuentas y zonas"] --> M["main.tf: una zona y sus ajustes por cada entrada"]
    M --> P["terraform plan"]
    P --> A["terraform apply"]
    A --> CF["Cloudflare: todas las zonas iguales"]
```

**Lo esencial**

1. Un token de API de **cuenta** con permisos solo de zona y ajustes de zona, en la variable `CLOUDFLARE_API_TOKEN`. Nunca en los ficheros.
2. Un mapa de zonas con la cuenta a la que pertenecen: añadir una zona es añadir una línea.
3. `terraform plan` siempre antes de `apply`, y mejor desde el CI que desde un portátil.
4. Si las zonas ya existen, impórtalas antes de aplicar.
5. Cuando esto se quede corto, pasa a la [landing zone en Terraform](../landing-zone/terraform/), que añade miembros, tokens, WAF, Access, Logpush y notificaciones.

Sintaxis del proveedor de Cloudflare v5 (comprobada con la v5.30.0 en la [landing zone](../landing-zone/terraform/README.md)). Este fichero no se ha ejecutado contra una cuenta real: revisa el `plan`.

<details>
<summary><strong>Detalle</strong>: ficheros, token, uso, importar y siguientes pasos</summary>

## Los tres ficheros

`versions.tf`:

```hcl
terraform {
  required_version = ">= 1.7"
  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 5.30"
    }
  }
}

# Lee el token de la variable de entorno CLOUDFLARE_API_TOKEN.
provider "cloudflare" {}
```

`main.tf`:

```hcl
variable "zonas" {
  description = "Zona => ID de la cuenta a la que pertenece"
  type        = map(string)
}

resource "cloudflare_zone" "zona" {
  for_each = var.zonas

  account = { id = each.value }
  name    = each.key
  type    = "full"

  lifecycle {
    prevent_destroy = true # que un error en el código no borre una zona
  }
}

locals {
  # Línea base igual para todas las zonas
  ajustes = {
    ssl                      = "strict" # Full (strict): el origen necesita certificado válido
    min_tls_version          = "1.2"
    tls_1_3                  = "on"
    always_use_https         = "on"
    automatic_https_rewrites = "on"
  }

  # Una entrada por cada zona y ajuste
  zona_ajuste = merge([
    for zona in keys(var.zonas) : {
      for ajuste, valor in local.ajustes : "${zona}/${ajuste}" => {
        zona   = zona
        ajuste = ajuste
        valor  = valor
      }
    }
  ]...)
}

resource "cloudflare_zone_setting" "base" {
  for_each = local.zona_ajuste

  zone_id    = cloudflare_zone.zona[each.value.zona].id
  setting_id = each.value.ajuste
  value      = each.value.valor
}

output "servidores_de_nombres" {
  value = { for k, z in cloudflare_zone.zona : k => z.name_servers }
}
```

`cuentas.auto.tfvars` (sin secretos):

```hcl
zonas = {
  "empresa.com"         = "<ID_CUENTA_PRODUCCION>"
  "empresa-staging.com" = "<ID_CUENTA_STAGING>"
}
```

## El token

Ruta del panel: **Manage Account › Account API Tokens › Create Token** (token de cuenta, no de usuario, para que no dependa de una persona). Permisos: *Zone: Edit* y *Zone Settings: Edit*, limitados a las cuentas que gestiona. Si las zonas están en varias cuentas, el token debe tener acceso a todas, o usa un token y un estado por cuenta. Detalle en la [landing zone: identidad y acceso](../landing-zone/02-identidad-y-acceso.md#4-política-de-tokens-de-api).

## Uso

```sh
export CLOUDFLARE_API_TOKEN=...   # desde tu gestor de secretos
terraform init
terraform plan -out plan.tfplan   # lee el plan entero
terraform apply plan.tfplan
```

## Si las zonas ya existen

Añade un bloque `import` por zona antes del primer `apply`, o Terraform intentará crearlas otra vez:

```hcl
import {
  to = cloudflare_zone.zona["empresa.com"]
  id = "<ID_DE_LA_ZONA>"
}
```

Los ajustes de zona se pueden aplicar sin importar: Terraform los fija al valor indicado. Para reglas de WAF y otros *rulesets* sí hay que importar antes con `cf-terraforming`, o se perderán las reglas que ya existan ([landing zone, sección «Si ya tienes cosas en la cuenta»](../landing-zone/terraform/README.md#si-ya-tienes-cosas-en-la-cuenta)).

## Siguientes pasos

- Estado remoto en un bucket R2 privado ([backend remoto en R2](https://developers.cloudflare.com/terraform/advanced-topics/remote-backend/)).
- Un estado por cuenta y entorno cuando crezca el equipo ([buenas prácticas de Terraform](https://developers.cloudflare.com/terraform/advanced-topics/best-practices/)).
- El código de los Workers lo despliega Wrangler, no Terraform ([decisión D8](../landing-zone/decisiones.md#d8-quién-manda-en-los-workers-terraform-o-wrangler)).

</details>
