# 01. Cuentas y organización

> **En una frase:** Cómo repartir tus dominios y servicios en cuentas de Cloudflare para separar permisos, entornos y facturas.

```mermaid
flowchart TB
    O["Organización · Enterprise"] --> P["Cuenta de producción"]
    O --> S["Cuenta de staging"]
    P --> ZP["Dominios de producción"]
    P --> WP["Workers de producción"]
    S --> ZS["Dominios de prueba"]
    S --> WS["Workers de prueba"]
```

**Qué es y para qué sirve.** En Cloudflare la [cuenta](../CONCEPTOS.md#cuenta-frente-a-zona) agrupa personas, facturas y servicios, y cada dominio es una [zona](../CONCEPTOS.md#zona) dentro de ella. Decidir cuántas cuentas tener (una, una por entorno, una por equipo) es lo primero, porque los permisos y los Workers no cruzan cuentas fácilmente.

**Lo esencial**

1. Separa al menos producción y staging en cuentas distintas.
2. Con Enterprise, agrúpalas en una organización.
3. Acuerda un esquema de nombres antes de crear nada.
4. No multipliques cuentas sin motivo: cada una se administra aparte.

Fase: **día 0**. Comprobado en la documentación oficial el **08-12-2026**. Disponibilidad por plan en el [anexo](anexo-planes.md).

<details>
<summary><strong>Detalle</strong>: cómo hacerlo, cuándo no aplica y cómo comprobarlo</summary>

**Qué consigues:** una estructura de cuentas que separa lo que tiene que estar separado (producción de pruebas, un negocio de otro) sin multiplicar el trabajo de administración.

## Conceptos

- **Cuenta**: contiene zonas (dominios), Workers, R2, D1, Zero Trust, miembros, tokens y facturación. Es la frontera natural de permisos y de facturación.
- **Zona**: un dominio dentro de una cuenta. Su plan (Free, Pro, Business, Enterprise) es independiente del de otras zonas.
- **Organización** · *Enterprise*: agrupa cuentas bajo una administración común. Disponible de forma general desde el **07-10-2026** para clientes Enterprise y distribuidores ([changelog del 07-10-2026](https://developers.cloudflare.com/changelog/post/2026-10-07-organizations-generally-available/)). Admite hasta **20 000 cuentas y 200 000 zonas** por organización ([límites](https://developers.cloudflare.com/fundamentals/organizations/limitations/), 03-11-2026; ampliable con el equipo de cuenta).

## Organizations, si tienes Enterprise

Lo que aporta (documentación de [Organizations](https://developers.cloudflare.com/fundamentals/organizations/), 08-12-2026):

- Hace falta una cuenta Enterprise para crearla, pero luego puedes **añadir cuentas de cualquier plan** en las que seas Super Administrator.
- Los **Super Administrators de la organización** tienen acceso implícito a todas sus cuentas. Trátalos como las credenciales más sensibles que tienes: pocos, con SSO y llave de seguridad.
- **Reglas compartidas**: reglas personalizadas del WAF y políticas de Gateway definidas una vez y aplicadas a varias cuentas. En las cuentas que las reciben son de solo lectura, que es justo lo que quieres para una línea base.
- **Analítica unificada** y **registros de auditoría** a nivel de organización (por API).
- **Federación del IdP**: configuras el proveedor de identidad de Access una vez en una cuenta y lo compartes con las demás de la organización; las conexiones de las cuentas receptoras son de solo lectura ([IdP federation](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/idp-federation/)).
- Recurso de Terraform `cloudflare_organization`.
- Antes de aceptar una invitación, los miembros necesitan **2FA o SSO**.
- Los **roles de organización** siguen en **beta**.

**Límite que conviene saber:** varias operaciones de organización todavía necesitan la Global API Key, porque los tokens de usuario no pueden recibir algunos permisos de organización ([limitaciones](https://developers.cloudflare.com/fundamentals/organizations/limitations/)). Úsala solo para eso, desde una persona concreta, nunca en CI.

## Sin Enterprise: cuentas separadas

No hay organización, pero el patrón funciona igual con cuentas independientes:

- Puedes crear **hasta 5 cuentas Free adicionales** desde el panel (**Accounts** › **Create Account**) o por API con un token **de usuario**: los tokens de cuenta no pueden crear cuentas. Requisitos: usuario con al menos 7 días de antigüedad y Super Administrator de alguna cuenta ([crear cuenta](https://developers.cloudflare.com/fundamentals/account/create-account/), changelogs del 04-08-2026 y del 15-09-2026).
- Los mismos miembros, con roles distintos en cada cuenta.
- La línea base se replica con Terraform en lugar de con reglas compartidas ([07 IaC](07-infraestructura-como-codigo.md)).

## Cuándo separar cuentas y cuándo no

| Separa en otra cuenta cuando… | Mantén en la misma cuenta cuando… |
| --- | --- |
| Producción y pruebas tienen personas distintas con permisos de escritura | El mismo equipo lleva todo y los permisos son iguales |
| Un negocio o cliente factura aparte | Es el mismo negocio con varios dominios |
| Quieres que un token de CI de pruebas **no pueda** tocar producción ni por error | Te basta con limitar el token a una zona concreta |
| Hay requisitos de cumplimiento que piden aislamiento | Solo quieres orden visual (usa nombres y grupos de dominios) |

Nuestra recomendación de partida:

- **Una cuenta de producción** y **una de staging o sandbox** desde el primer día. Es barato y evita el error más caro: un despliegue de pruebas sobre producción.
- Separar más (por unidad de negocio, por cliente) solo cuando haya una razón de la tabla.
- **No** una cuenta por desarrollador: complica el SSO, la auditoría y la facturación sin aportar aislamiento real.

Ojo con partir Workers entre cuentas: la página de [RPC](https://developers.cloudflare.com/workers/runtime-apis/rpc/) dice que los métodos se pueden llamar desde otros Workers **de la misma cuenta**. Si dos Workers tienen que hablar por service binding, recomendamos que vivan en la misma cuenta ([Workers que se llaman](../buenas-practicas/workers-que-se-llaman.md)). Otra página oficial menciona bindings hacia Workers de otra cuenta; lo dejamos como [sin confirmar](README.md#sin-confirmar).

## Nombres

Un esquema predecible ayuda en el panel, en los registros y en Terraform. Propuesta:

| Recurso | Patrón | Ejemplo |
| --- | --- | --- |
| Cuenta | `<empresa>-<entorno>` | `acme-prod`, `acme-staging` |
| Worker | `<servicio>-<entorno>` | `api-pedidos-prod` |
| Bucket R2 / base D1 | `<servicio>-<uso>-<entorno>` | `pedidos-adjuntos-prod` |
| Token de API | `<consumidor>-<ámbito>-<permiso>` | `ci-github-zona-example-dns-edit` |
| Túnel | `<sitio>-<servicio>` | `madrid-erp` |

- El nombre del entorno puede acabar en certificados públicos (los subdominios de Workers lo llevan): no pongas en él nada que no quieras publicar.
- Nada de nombres de clientes en recursos visibles desde fuera.

## Cómo comprobarlo

- Cada persona con acceso de escritura a producción tiene acceso **solo** a las cuentas que necesita (**Manage account** › **Members**).
- Ningún token de CI de staging aparece con permisos sobre la cuenta de producción.

</details>

## Fuentes

- [Organizations](https://developers.cloudflare.com/fundamentals/organizations/) y [limitaciones](https://developers.cloudflare.com/fundamentals/organizations/limitations/)
- [Cuentas y zonas](https://developers.cloudflare.com/fundamentals/concepts/accounts-and-zones/)
- [Changelog de Cloudflare](https://developers.cloudflare.com/changelog/) (Organizations GA, 07-10-2026; creación de cuentas Free, 04-08-2026)

Todo comprobado el 08-12-2026.
