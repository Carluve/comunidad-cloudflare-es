# Landing Zone de Cloudflare

> **En una frase:** La configuración de arranque de una cuenta de Cloudflare: identidad, registros, protección de dominios y automatización desde el primer día.

```mermaid
flowchart LR
    I("Proveedor de identidad") -->|"inicio de sesión único"| C["Tus cuentas de Cloudflare"]
    C --> Z["Dominios con línea base"]
    C --> T["Zero Trust: Access y Tunnel"]
    C --> W["Workers por entorno"]
    C -.->|"registros"| L[("R2 o tu SIEM")]
    CI["CI con Terraform"] -->|"token limitado"| C
```

**Qué es y para qué sirve.** Una *landing zone* es la configuración de partida de una cuenta: identidad, registros, protección de cada [zona](../CONCEPTOS.md#zona), [Zero Trust](../CONCEPTOS.md#zero-trust) y automatización. Hacerla el primer día es mucho más barato que ordenar después una cuenta que ha crecido sin reglas.

**Lo esencial**

1. Día 0: cuentas separadas, inicio de sesión único y tokens limitados.
2. Día 1: cada dominio con su línea base de seguridad y Zero Trust.
3. Día 2: registros guardados, plataforma para developers y todo en Terraform.
4. ¿Empiezas mañana? Ve a [00 · Empieza aquí](00-empieza-aqui.md) (día 1, semana 1, mes 1), acepta las [decisiones clave](decisiones.md) y rellena el [único fichero de variables](terraform/terraform.tfvars.example).
5. Sigue la [checklist de arranque](08-checklist-arranque.md).

Comprobado en la documentación oficial el **08-12-2026**. En el cuerpo solo marcamos lo que es **exclusivo de Enterprise** (· *Enterprise*); la comparativa por planes está en el [anexo](anexo-planes.md). Las recomendaciones son opinión de quienes contribuyen, no de Cloudflare.

<details>
<summary><strong>Detalle</strong>: las piezas, estructura completa y fases</summary>

**Qué es:** la configuración de arranque que dejas hecha **antes** de poner el primer servicio en Cloudflare: quién entra y cómo, qué queda registrado, qué protección tiene cada zona por defecto, cómo se conectan los orígenes y cómo se gestiona todo como código.

**Para quién:** equipos de desarrollo y startups que empiezan con Cloudflare (o que ya están dentro y quieren ordenarlo). **Qué decides con esto:** qué configurar el día 0, el día 1 y el día 2, en qué orden y quién se encarga.

## Las piezas y dónde están en Cloudflare

| Necesidad | En Cloudflare | Notas |
| --- | --- | --- |
| Agrupar cuentas con administración común | **Organizations** · *Enterprise* | GA desde el 07-10-2026. Sin Enterprise, cuentas sueltas con los mismos miembros, el mismo SSO y el mismo [`terraform/`](terraform/). [Ver 01](01-cuentas-y-organizacion.md) |
| Agrupar por entorno o negocio | Una cuenta por entorno + **grupos de dominios** (*domain groups*) dentro de una cuenta | No hay jerarquía de grupos de cuentas. El ámbito de un rol puede ser la cuenta, dominios concretos o un grupo de dominios |
| Poner un techo a lo que se puede hacer | **Roles con ámbito**, **tokens** estrechos y **reglas compartidas de la organización** (WAF, Gateway) · *Enterprise* | No hay un «denegar» por encima del Super Administrator: por eso, dos como máximo. Ver [sin confirmar](#sin-confirmar) |
| Inicio de sesión federado | **SSO del panel** con tu IdP + **2FA obligatoria** | El SSO del panel está en todos los planes. [Ver 02](02-identidad-y-acceso.md) |
| Mínimo privilegio | **Roles** (actor + rol + ámbito) y **tokens de API** con permisos, recursos, IP y caducidad | Nunca la Global API Key. [Ver 02](02-identidad-y-acceso.md) |
| Quién cambió qué | **Audit Logs v2** (18 meses) | En todos los planes. [Ver 03](03-auditoria-y-registros.md) |
| Inventario y deriva de configuración | **Terraform** como fuente de verdad + `terraform plan` periódico | No hay reglas de cumplimiento gestionadas. [Ver 07](07-infraestructura-como-codigo.md) |
| Detección y alertas | **Notificaciones** + **Security Analytics** + Logpush a tu SIEM | [Ver 03](03-auditoria-y-registros.md) |
| Orígenes sin puertos abiertos | **Cloudflare Tunnel** (solo salida) + **Access** + reglas del firewall del origen | [Ver 04](04-linea-base-por-zona.md) y [05](05-zero-trust.md) |
| Protección L7 y DDoS | **WAF**, **rate limiting**, gestión de bots y DDoS (siempre activo) | [Ver 04](04-linea-base-por-zona.md) |
| Cuentas nuevas con la línea base aplicada | No hay una fábrica de cuentas: la cuenta se crea en el panel (**Accounts** › **Create Account**) y se le aplica [`terraform/`](terraform/) con su `tfvars` | Por API solo con un token de usuario; los tokens de cuenta no crean cuentas |
| Bloquear cambios que no cumplen antes de aplicarlos | Revisión del `terraform plan` en el PR y, si el equipo crece, políticas OPA/Conftest | Es lo que hace la propia Cloudflare ([blog, 09-12-2025](https://blog.cloudflare.com/shift-left-enterprise-scale/)) |

## La estructura completa

```mermaid
flowchart TB
    IDP(Tu proveedor de identidad) -->|SSO + MFA| ORG

    subgraph ORG[Organización · Enterprise, o conjunto de cuentas]
        direction TB
        subgraph PROD[Cuenta producción]
            ZP[Zona example.com<br/>línea base] --> WP[Workers producción]
            ZT[Zero Trust: Access, Tunnel, Gateway]
        end
        subgraph STG[Cuenta staging / sandbox]
            ZS[Zona staging] --> WS[Workers staging]
        end
        AUD[(Audit Logs v2)]
    end

    CI[CI/CD con Terraform] -->|token de cuenta, mínimo privilegio| PROD
    CI -->|token de cuenta| STG
    STATE[(Estado remoto en R2)] --- CI
    PROD -.Logpush.-> SIEM[(R2 o SIEM)]
    STG -.Logpush.-> SIEM
    AUD -.Logpush.-> SIEM
    PROD -.notificaciones.-> ALERT(Correo, webhook, PagerDuty)
    ZT --> TUN[cloudflared en el origen<br/>sin puertos de entrada]
```

## Las tres fases

| Fase | Objetivo | Bloques | Duración orientativa |
| --- | --- | --- | --- |
| **Día 0: identidad y cuenta** | Que solo entre quien debe y que todo quede registrado | [01 Cuentas](01-cuentas-y-organizacion.md), [02 Identidad](02-identidad-y-acceso.md), [03 Auditoría](03-auditoria-y-registros.md) (parte de cuenta) | Una tarde |
| **Día 1: zonas y seguridad** | Que cada zona nazca protegida y el origen no quede expuesto | [04 Línea base por zona](04-linea-base-por-zona.md), [05 Zero Trust](05-zero-trust.md), [03 Notificaciones](03-auditoria-y-registros.md#3-notificaciones) | Uno o dos días por zona, más una semana de observación del WAF |
| **Día 2: plataforma, observabilidad y gobierno** | Que el equipo despliegue rápido sin salirse de la línea base | [06 Plataforma de desarrolladores](06-plataforma-desarrolladores.md), [07 IaC](07-infraestructura-como-codigo.md), [03 Logpush](03-auditoria-y-registros.md#2-logpush-a-r2-o-a-tu-siem) | Continuo |

La lista imprimible, con responsable por punto, está en la [checklist de arranque](08-checklist-arranque.md). El Terraform, con un módulo fino por bloque y un único fichero de variables comentado, está en [`terraform/`](terraform/).

## Cuándo no hace falta todo esto

- **Proyecto personal o prueba de concepto** con una zona y una persona: basta con 2FA, un token por uso, Full (strict) y el Worker en dominio propio. El resto, cuando haya un segundo miembro o datos de clientes.
- **Si Cloudflare solo te hace de DNS** (registros sin proxy), la mayor parte del bloque 04 no aplica: sin proxy no hay WAF, caché ni TLS de Cloudflare delante.
- **Si ya gestionas la identidad y los registros en otra plataforma**, no dupliques: conecta el SSO y el Logpush a lo que ya tienes.

## Lo que esta landing zone no cubre

- Migrar DNS desde otro proveedor (ver la [guía oficial de buenas prácticas de DNS](https://developers.cloudflare.com/learning-paths/dns-best-practices/concepts/phase-4/)).
- Red corporativa completa (Cloudflare WAN, Magic Transit) ni inspección HTTP de Gateway.
- Cumplimiento normativo concreto (PCI, ENS, ISO). La línea base ayuda, pero no certifica nada.

</details>

## Sin confirmar

Lo que no hemos podido comprobar en una fuente oficial, o donde dos páginas oficiales se contradicen, a fecha 08-12-2026:

1. **Techo de permisos por encima del Super Administrator.** No hemos encontrado un mecanismo de «denegar» a nivel de organización que limite lo que puede hacer un Super Administrator de una cuenta. Los *Organization Roles* siguen en beta.
2. ~~**Plazas y precio de Zero Trust.**~~ **Resuelto el 08-12-2026:** Free hasta 50 usuarios y *Pay-as-you-go* a 7 $ por usuario y mes ([planes](https://www.cloudflare.com/plans/zero-trust-services/)).
3. **Conjuntos de datos de Logpush por plan.** Desde el 30-09-2026 Logpush está en todos los planes con precio por uso, pero la documentación dice que «la disponibilidad de cada conjunto de datos depende de los productos de tu cuenta». No hemos confirmado qué conjuntos de zona (por ejemplo, `http_requests`) se pueden exportar fuera de Enterprise.
4. **Bloqueo de estado de Terraform en R2.** La guía oficial del backend en R2 no menciona el bloqueo del estado (`use_lockfile`). No lo hemos probado.
5. **Plan necesario para *Passive Origin Monitoring*.** La documentación lo recomienda, pero no hemos encontrado el plan en el que se incluye, y a 08-12-2026 ya no aparece en la [lista de notificaciones disponibles](https://developers.cloudflare.com/notifications/notification-available/). Por eso el módulo `notificaciones` no lo crea.
6. **Service bindings entre cuentas.** La página de RPC habla de Workers «de la misma cuenta»; la de claves de caché de Workers menciona un service binding hacia un Worker de otra cuenta. No sabemos si es una función disponible para todos.
7. **Tokens de usuario al dar de baja en el IdP.** No hemos confirmado si los tokens de API de usuario dejan de funcionar cuando la persona se desactiva solo en el IdP del SSO.
8. **Plan de los roles con ámbito por dominio.** No hemos encontrado en qué planes se pueden limitar los roles a dominios concretos o a grupos de dominios.
9. **Bot Fight Mode e IP Access rules.** Dos páginas oficiales se contradicen sobre si las IP Access rules desactivan Bot Fight Mode (detalle en la [guía de BFM](../buenas-practicas/seguridad/bot-fight-mode.md)).
10. **Schema Validation fuera de Enterprise.** La página de planes de API Shield da límites de esquemas para Free, Pro y Business, pero la de Schema Validation 2.0 dice que los *Schema Profiles* están en el derecho de API Security y en beta cerrada para Enterprise sin él. Afecta a la [arquitectura 06](../arquitecturas/06-api-publica-api-shield/).
11. **Precio del binding de Rate Limiting de Workers.** No aparece como concepto en la página de precios de Workers.
12. ~~**Plazas de los *service tokens* de Access.**~~ **Resuelto el 08-12-2026:** no consumen plazas ([gestión de plazas](https://developers.cloudflare.com/cloudflare-one/team-and-resources/users/seat-management/)).
13. **Audit Logs y las peticiones fallidas.** Desde el 13-10-2026 se registran las lecturas (*view*), pero no hemos encontrado si ya se registran las respuestas 4xx, que no se registraban en el lanzamiento.
14. **Audit Logs más allá de 18 meses fuera de Enterprise.** La página de Audit Logs dice que «los clientes Enterprise» pueden guardarlos más tiempo con Logpush, pero Logpush está en todos los planes desde el 30-09-2026 y `audit_logs_v2` es un conjunto de cuenta. No lo hemos probado en una cuenta sin Enterprise.
15. **Credenciales de R2 a partir de un token de cuenta.** La documentación de R2 deriva la clave S3 del `id` y del SHA-256 del valor de un token, y su ejemplo de Logpush con Terraform usa un token de usuario. El módulo `logpush` de [`terraform/`](terraform/) usa un token de cuenta; no lo hemos aplicado contra una cuenta real.
16. **Permisos mínimos de Wrangler en CI.** La plantilla oficial es *Edit Cloudflare Workers*; el módulo `workers` crea un token más estrecho (Workers Scripts, Account Settings Read y, si hay zona, Workers Routes). Según los *bindings* (KV, R2, D1, colas) hará falta añadir permisos.
17. **Tokens limitados a Workers concretos.** Desde el 15-09-2026 un token de cuenta puede limitarse a *Specified Workers*, pero no hemos encontrado el formato del recurso para escribirlo en Terraform.
18. **Precio de Secrets Store.** Está en beta abierta (una tienda y 100 secretos por cuenta) y no hemos encontrado su precio.
19. **Roles de miembros en Terraform.** Con el proveedor v5.30.0, `terraform validate` marca `cloudflare_account_roles` como obsoleto y sugiere `cloudflare_account_permission_group`, pero `cloudflare_account_member.roles` sigue pidiendo IDs de rol. El módulo `miembros` mantiene el primero hasta confirmar la equivalencia.
20. **Permisos del token de Terraform para Access y DNSSEC.** Los nombres de la [tabla](terraform/README.md#el-token-que-ejecuta-terraform) salen de la lista oficial, pero no hemos probado un `apply` con ese token exacto.
21. **Ruta de 2FA Enforcement y de los conectores de SSO.** La documentación dice «Manage Account › Members» sin nombrar el botón.

## Fuentes principales

- [Organizations](https://developers.cloudflare.com/fundamentals/organizations/) y [limitaciones](https://developers.cloudflare.com/fundamentals/organizations/limitations/)
- [Dashboard SSO](https://developers.cloudflare.com/fundamentals/manage-members/dashboard-sso/), [roles](https://developers.cloudflare.com/fundamentals/manage-members/roles/) y [ámbitos](https://developers.cloudflare.com/fundamentals/manage-members/scope/)
- [Tokens de API](https://developers.cloudflare.com/fundamentals/api/get-started/create-token/) y [Global API Key (legado)](https://developers.cloudflare.com/fundamentals/api/get-started/keys/)
- [Audit Logs](https://developers.cloudflare.com/fundamentals/account/account-security/audit-logs/), [Logpush](https://developers.cloudflare.com/logs/logpush/) y [notificaciones](https://developers.cloudflare.com/notifications/notification-available/)
- [Proteger el origen](https://developers.cloudflare.com/fundamentals/security/protect-your-origin-server/)
- [Terraform](https://developers.cloudflare.com/terraform/) y sus [buenas prácticas](https://developers.cloudflare.com/terraform/advanced-topics/best-practices/)
- Comunidad: [repositorios y guías revisados](../FUENTES.md#landing-zones-de-la-comunidad)

Todo comprobado el 08-12-2026.
