# Versiones comprobadas el 08-12-2026: Terraform 1.17.3 y proveedor de Cloudflare v5.30.0.
# Hace falta Terraform 1.7 o superior por los bloques `import` con for_each de main.tf.
terraform {
  required_version = ">= 1.7"

  required_providers {
    cloudflare = {
      source  = "cloudflare/cloudflare"
      version = "~> 5.30"
    }
  }

  # Estado remoto en R2 (API compatible con S3). Configuración parcial:
  # los valores van en backend.hcl, que no se sube al repositorio.
  #   terraform init -backend-config=backend.hcl
  backend "s3" {}
}

# El proveedor lee el token de la variable de entorno CLOUDFLARE_API_TOKEN.
# Nunca pongas el token en un fichero .tf ni en terraform.tfvars.
provider "cloudflare" {}
