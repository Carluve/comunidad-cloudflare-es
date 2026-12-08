# Miembros de la cuenta con roles de ámbito de cuenta.
#
# Panel equivalente: Manage account › Members › Invite.
# Cada miembro recibe una invitación por correo (estado "pending" hasta que
# la acepte). Los roles se buscan por su nombre oficial, el mismo que ves en
# el panel y en https://developers.cloudflare.com/fundamentals/manage-members/roles/
#
# Limitación a propósito: aquí solo hay roles de toda la cuenta. Los roles
# limitados a dominios o a grupos de dominios necesitan `policies` con
# `resource_groups`; hazlos en el panel hasta que los automatices
# (ver landing-zone/02-identidad-y-acceso.md).

# Aviso (v5.30.0): `terraform validate` marca este data source como obsoleto y
# sugiere cloudflare_account_permission_group. Lo mantenemos porque `roles` de
# cloudflare_account_member espera IDs de ROL, no de grupo de permisos, y no
# hemos confirmado la equivalencia (ver "Sin confirmar" en landing-zone/README.md).
data "cloudflare_account_roles" "todos" {
  account_id = var.account_id
}

locals {
  rol_id = { for r in data.cloudflare_account_roles.todos.result : r.name => r.id }
}

resource "cloudflare_account_member" "this" {
  for_each = var.miembros

  account_id = var.account_id
  email      = each.key
  roles      = [for nombre in each.value : local.rol_id[nombre]]

  lifecycle {
    precondition {
      condition     = alltrue([for nombre in each.value : contains(keys(local.rol_id), nombre)])
      error_message = "Algún rol de ${each.key} no existe en la cuenta. Usa el nombre exacto del panel, por ejemplo \"Administrator Read Only\"."
    }
  }
}
