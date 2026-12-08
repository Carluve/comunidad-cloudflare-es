# 07. Infraestructura como código

> **En una frase:** Configurar Cloudflare con Terraform para que todo cambio quede escrito, revisado y se pueda repetir.

```mermaid
flowchart LR
    C["Código Terraform"] --> R["Revisión en el PR"]
    R --> P["terraform plan"]
    P --> A["terraform apply"]
    A --> CF["Cloudflare"]
    E[("Estado en R2")] --- A
    CF -.->|"cada día: ¿hay cambios a mano?"| P
```

**Qué es y para qué sirve.** Con Terraform describes la configuración de Cloudflare (zonas, reglas, Workers, Access) en ficheros que se revisan en un PR y se aplican con un [token de API](../CONCEPTOS.md#token-de-api) de CI. Así cada cambio queda escrito y se puede repetir o deshacer.

**Lo esencial**

1. Terraform es la fuente de verdad; el panel, solo para mirar.
2. Guarda el estado en un bucket privado y fija la versión del proveedor.
3. Importa lo que ya existe con cf-terraforming.
4. Un job diario avisa si alguien cambió algo a mano.

Fase: **día 2** (aunque cuanto antes empieces, menos tendrás que importar). Comprobado en la documentación oficial el **08-12-2026**.

<details>
<summary><strong>Detalle</strong>: cómo hacerlo, cuándo no aplica y cómo comprobarlo</summary>

**Qué consigues:** que la configuración de Cloudflare viva en un repositorio, se revise en un PR, se pueda reproducir en otra zona y avise cuando alguien la cambia a mano en el panel.

## Terraform como fuente de verdad

- Usa el **proveedor oficial de Cloudflare v5** (la última versión publicada a 08-12-2026 es la **v5.30.0**, del 05-12-2026). La v5 se genera a partir de los esquemas OpenAPI: los bloques anidados se escriben como **listas de objetos** (`rules = [{ ... }]`), no como bloques repetidos de la v4.
- **Fija la versión** (`version = "~> 5.30"`) y súbela a propósito: la v5 ha tenido cambios incompatibles en recursos concretos, por ejemplo en `cloudflare_api_token` y `cloudflare_account_token` en la v5.13.
- Si vienes de la v4, sigue la guía de migración del proveedor antes de cambiar la versión.
- **Un estado por cuenta y entorno** (`landing-zone/prod`, `landing-zone/staging`) como mínimo: un error en staging no bloquea producción. La guía oficial de [buenas prácticas de Terraform](https://developers.cloudflare.com/terraform/advanced-topics/best-practices/) (página del 19-11-2026) va más allá: carpetas por **cuenta › zona › producto**, cada una con su estado, y los rulesets incluso por fase. Cuando el equipo crezca y cada producto tenga su dueño, parte el estado así.
- **Módulos, pocos y planos.** La misma guía recomienda **evitar los módulos o usarlos con moderación**, porque un módulo compartido puede cambiar o recrear recursos sin que se note y complica depurar. Nuestro ejemplo usa un módulo fino por producto, sin módulos anidados, para que cada bloque se pueda mover a su propia carpeta copiando una sola llamada ([decisión D7](decisiones.md#d7-un-estado-o-varios-y-módulos-o-no)).
- Ojo al pasar `rules` por variables de módulo con tipo objeto: Terraform descarta los atributos que no declares, y un `plan` puede borrar campos de las reglas vivas. Declara todos los atributos que uses en el tipo de la variable (aviso de la documentación del recurso `cloudflare_ruleset`).
- Los nombres de los grupos de permisos de los tokens son «cosméticos y pueden cambiar», según la documentación; lo estable es su `id`. El ejemplo los busca por nombre para que se lean, pero comprueba el `plan` ([crear tokens por API](https://developers.cloudflare.com/fundamentals/api/how-to/create-via-api/)).

Ejemplo mínimo comprobado con `terraform validate`: [`terraform/`](terraform/).

## Estado remoto

El estado no puede vivir en un portátil. Cloudflare documenta cómo guardarlo en **R2** con el backend `s3` ([backend remoto en R2](https://developers.cloudflare.com/terraform/advanced-topics/remote-backend/), página del 19-11-2026):

- Bucket privado, solo para el estado.
- Token de R2 con *Object Read & Write* limitado a ese bucket, en variables de entorno del pipeline.
- El estado guarda valores sensibles (por ejemplo, el valor de los tokens que crea Terraform): trátalo como un secreto.
- Si prefieres un servicio de estado con bloqueo y control de acceso ya resueltos (HCP Terraform u otro), también vale; lo importante es que sea remoto, privado y con copia.

## Importar lo que ya existe: cf-terraforming

Si la cuenta ya tiene configuración hecha a mano, [cf-terraforming](https://github.com/cloudflare/cf-terraforming) genera el código y los comandos de importación ([importar recursos](https://developers.cloudflare.com/terraform/advanced-topics/import-cloudflare-resources/)):

```bash
cf-terraforming generate --zone <ZONE_ID> --resource-type cloudflare_ruleset > rulesets.tf
cf-terraforming import   --zone <ZONE_ID> --resource-type cloudflare_ruleset
```

- Terraform asume que controla **toda** la fase de un ruleset: importa antes de aplicar o perderás las reglas que ya existían.
- Importa por tipos de recurso, de uno en uno, y comprueba que `terraform plan` dice «No changes» antes de seguir con el siguiente.
- Para Turnstile y otros recursos de cuenta, usa `--account <ACCOUNT_ID>`.

## Detectar la deriva frente al panel

Alguien cambiará algo en el panel «solo esta vez». Para enterarte:

1. Un job programado (diario, por ejemplo) que ejecuta `terraform plan -detailed-exitcode` con un token de **solo lectura**.
2. Código de salida `2` = hay diferencias: abre un issue o avisa al canal del equipo.
3. Decide en cada caso: o el cambio del panel era bueno y lo pasas al código, o se revierte con `terraform apply` desde el pipeline.
4. Cruza la deriva con **Audit Logs** para saber quién y cuándo ([03](03-auditoria-y-registros.md)).

```yaml
# Fragmento de un workflow de GitHub Actions (orientativo)
- run: terraform init -backend-config=backend.hcl
- run: terraform plan -detailed-exitcode -input=false -lock=false
  env:
    CLOUDFLARE_API_TOKEN: ${{ secrets.CF_TOKEN_LECTURA }}
```

Opinión: limita la escritura en el panel a los Super Administrators para emergencias, y que todo lo demás pase por PR.

## Quién gestiona qué

| Recurso | Herramienta recomendada |
| --- | --- |
| Zonas, ajustes, DNS, rulesets (WAF, rate limiting, reglas), Access, Tunnel, Gateway, tokens, notificaciones, buckets | Terraform |
| Código, versiones y secretos de Workers | Wrangler (o `cf`) desde CI ([06](06-plataforma-desarrolladores.md)) |
| Registros DNS que cambian a menudo desde una aplicación (por ejemplo, Cloudflare for SaaS) | La aplicación, por API, y fuera de Terraform |

## Cuándo no aplica

- **Una persona y una zona**: el panel con Audit Logs puede bastar. Exporta igualmente la configuración con `cf-terraforming` de vez en cuando, como copia.
- **Recursos muy dinámicos** (registros creados por tu producto): no los metas en Terraform; tendrás deriva constante.

## Cómo comprobarlo

- `terraform plan` sobre producción devuelve «No changes» después de cada `apply`.
- El job de deriva se ha ejecutado en las últimas 24 horas.
- Nadie fuera del pipeline tiene un token con permisos de escritura sobre las zonas gestionadas.

</details>

## Fuentes

- [Terraform y Cloudflare](https://developers.cloudflare.com/terraform/)
- [Backend remoto en R2](https://developers.cloudflare.com/terraform/advanced-topics/remote-backend/), [importar recursos](https://developers.cloudflare.com/terraform/advanced-topics/import-cloudflare-resources/)
- [Changelog de Terraform](https://developers.cloudflare.com/changelog/product/terraform/)
- [Proveedor de Cloudflare: versiones](https://github.com/cloudflare/terraform-provider-cloudflare/releases)

Todo comprobado el 08-12-2026.
