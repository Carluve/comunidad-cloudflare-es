# 02. Identidad y acceso

> **En una frase:** Quién entra al panel de Cloudflare, con qué permisos, y cómo se conectan las máquinas.

```mermaid
flowchart LR
    P["Personas"] -->|"inicio de sesión único y MFA"| C["Cuenta de Cloudflare"]
    C --> R["Roles con el mínimo permiso"]
    CI["CI y scripts"] -->|"token de cuenta"| C
    CI -.-x G["Clave global: nunca"]
```

**Qué es y para qué sirve.** Aquí se decide quién entra al panel (SSO, 2FA), qué puede tocar cada persona (roles con ámbito) y cómo se conectan los programas ([tokens de API](../CONCEPTOS.md#token-de-api)). Es la base de todo lo demás: un permiso de más o un token filtrado anulan cualquier otra protección.

**Lo esencial**

1. Inicio de sesión único con tu proveedor de identidad.
2. 2FA obligatoria para quien no use el inicio de sesión único.
3. Solo dos superadministradores; el resto, roles limitados.
4. Tokens de cuenta para CI: un token por pipeline, con IP y caducidad.

Fase: **día 0**. Comprobado en la documentación oficial el **08-12-2026**. Disponibilidad por plan en el [anexo](anexo-planes.md).

<details>
<summary><strong>Detalle</strong>: cómo hacerlo, cuándo no aplica y cómo comprobarlo</summary>

**Qué consigues:** que al panel y a la API solo entre quien debe, con el mínimo permiso necesario, y que una credencial filtrada haga el menor daño posible.

## 1. SSO del panel con tu proveedor de identidad

El inicio de sesión único en el panel de Cloudflare está **disponible en todos los planes** ([Dashboard SSO](https://developers.cloudflare.com/fundamentals/manage-members/dashboard-sso/), página del 28-10-2026).

Requisitos:

- Un **dominio de correo propio**, verificado con un registro TXT. No valen dominios de correo públicos ni de universidades.
- Ser **Super Administrator** de la cuenta.
- Una **organización de Zero Trust** (el plan gratuito sirve), porque el SSO del panel se apoya en Access.

Cómo hacerlo, en resumen:

1. **Manage account** › **Members** › **Settings** › SSO del panel.
2. Conecta tu IdP (Okta, Entra ID, Google Workspace u otro compatible) y verifica el dominio.
3. **Antes de activarlo**, crea un **token de cuenta** (*Account API token*) con el permiso **SSO Connector Edit** y guárdalo en el gestor de secretos: la documentación lo pide como plan B para desactivar el SSO por API si te quedas fuera. Ten preparado también el alta por API de un **IdP de respaldo** (por ejemplo, One-time PIN) para el día que falle el IdP principal.
4. Activa el SSO. A partir de ese momento se aplica **a todos los usuarios de ese dominio de correo**.

Cuidado con:

- **No borres** la política «allow email domain» que se crea sola en Access: es la que deja entrar al panel.
- Las direcciones con «+» (*plus addressing*) no están soportadas.
- Quien entra por SSO **no puede** configurar la 2FA de Cloudflare: la MFA la pone tu IdP. Exígela allí, mejor con llave de seguridad o *passkey*.
- La provisión automática de usuarios en el panel (SCIM) es una integración aparte.

## 2. 2FA obligatoria para quien no entre por SSO

- Un Super Administrator puede activar **2FA Enforcement** en **Manage account** › **Members**.
- Factores admitidos: llave de seguridad, TOTP y correo electrónico (desde el 30-10-2025). Recomendamos al menos **dos factores** por persona más los **códigos de respaldo** guardados en el gestor de contraseñas del equipo.
- Desde el 23-01-2026, quien no tenga 2FA recibe al entrar la petición de activar la 2FA por correo. No te conformes con eso: el correo es el factor más débil de los tres.
- La sesión del panel caduca tras **72 horas** de inactividad.

Fuente: [Seguridad de la cuenta](https://developers.cloudflare.com/fundamentals/user-profiles/2fa/).

## 3. Roles con mínimo privilegio

Una política de acceso es **actor + rol + ámbito** ([roles](https://developers.cloudflare.com/fundamentals/manage-members/roles/), [ámbitos](https://developers.cloudflare.com/fundamentals/manage-members/scope/)):

- **Ámbitos posibles:** toda la cuenta, dominios concretos, **grupos de dominios** (los crea un Super Administrator en **Settings** › **Lists** › **Domain Group Manager**) o recursos concretos (beta: políticas de Gateway, túneles, Mesh y recursos de Access).
- **Super Administrator:** dos personas, no más. Una sola es un riesgo de continuidad; muchas, un riesgo de seguridad.
- **Por equipo:** roles de producto (DNS, Firewall, Workers…) limitados a los dominios que lleva cada equipo. Prefiere grupos de dominios a listas de dominios sueltos: cuando entra un dominio nuevo, lo añades al grupo y no a cada persona.
- **Solo lectura** para quien solo necesita mirar (soporte, finanzas, auditoría).
- **API Token Provisioning** (desde el 01-10-2026): permite a un miembro crear tokens de cuenta sin darle permisos de administración. Útil para el equipo de plataforma.

![Panel de Cloudflare: Manage Account, Members, con un único miembro Super admin y 2FA activada](../img/capturas/dash-members-roles.png)

*Manage Account › Members (08-12-2026). Mira las columnas **Super admin** y **2FA**: aquí hay un solo Super Administrator (recomendamos dos) y con 2FA activada. La pestaña **Groups** sirve para dar roles por grupo en lugar de persona a persona.*

Revisa los miembros **cada trimestre** y da de baja en el mismo día a quien se va. Quítale también la membresía en Cloudflare y revisa los tokens de usuario que creó: el SSO controla el inicio de sesión en el panel, y no hemos comprobado qué pasa con sus tokens de API si solo lo desactivas en el IdP. Por eso los de CI tienen que ser tokens de cuenta (punto 5).

## 4. Política de tokens de API

| Regla | Por qué |
| --- | --- |
| **Nunca la Global API Key** para automatizar | Tiene acceso a todos los recursos del usuario con todos sus permisos, solo hay una por usuario y no se puede limitar por IP ni caducidad. La documentación la llama «legado» y no la recomienda ([Global API Key](https://developers.cloudflare.com/fundamentals/api/get-started/keys/)) |
| **Un token por consumidor y por uso** | Si se filtra, revocas uno y no rompes todo |
| **Permisos mínimos y recursos concretos** | Una zona, no todas; *Read* si no tiene que escribir |
| **Filtro de IP** (`request.ip` con `in` / `not_in`) | Un token de CI solo funciona desde tus *runners* |
| **Caducidad** (`not_before`, `expires_on`) | Los tokens personales y temporales caducan solos; los de CI se rotan con fecha |
| **El secreto se ve una sola vez** | Guárdalo directamente en el gestor de secretos del CI, nunca en el repositorio |
| **La plantilla «Create additional tokens»** sin más permisos | Es un token que crea tokens: aíslalo |

Fuentes: [crear token](https://developers.cloudflare.com/fundamentals/api/get-started/create-token/), [restringir tokens](https://developers.cloudflare.com/fundamentals/api/how-to/restrict-tokens/).

![Panel de Cloudflare: User settings, API tokens, Create token, con la lista de plantillas y el número de permisos de cada una](../img/capturas/dash-api-tokens.png)

*User settings › API credentials › API tokens › Create token (08-12-2026). Mira el número de permisos a la derecha de cada plantilla: «Edit zone DNS» lleva 1 y «Read all resources», 179. Empieza por la plantilla más pequeña que te sirva, o por **Start from scratch**. Esta pantalla crea tokens **de usuario**; los de CI van en la cuenta (punto 5).*

Dos detalles recientes:

- **Formatos escaneables.** Los tokens nuevos llevan prefijo (`cfut_` de usuario, `cfat_` de cuenta, `cfk_` la Global API Key) y un *checksum*, y Cloudflare colabora con proveedores de escaneo de secretos para detectar y revocar los que se filtran ([formatos](https://developers.cloudflare.com/fundamentals/api/get-started/token-formats/)). Ayuda, pero no sustituye a no filtrarlos.
- **Service Keys** quedaron obsoletas el 19-03-2026, con fin de vida el 30-09-2026. Si algún script antiguo las usa, cámbialo a token.

## 5. Cuentas de servicio para CI: tokens de cuenta

Los **tokens de cuenta** (*account API tokens*) pertenecen a la cuenta, no a una persona: no desaparecen cuando alguien deja la empresa ([account API tokens](https://developers.cloudflare.com/fundamentals/api/get-started/account-owned-tokens/)). Son la opción natural para CI/CD.

- En el panel: **Manage account** › **Account API tokens** › **Create Token** (en la vista nueva de ajustes, **Manage account** › **Settings** › **Account settings** › **Account API tokens**). Para un pipeline de Wrangler, la plantilla oficial es **Edit Cloudflare Workers** ([GitHub Actions](https://developers.cloudflare.com/workers/ci-cd/external-cicd/github-actions/)).
- No todos los productos aceptan tokens de cuenta. A 08-12-2026 la matriz de compatibilidad marca como **no compatibles** Intel Data Platform, Page Rules, Registrar, Super Bot Fight Mode, Turnstile y Zero Trust Client Platform: para esos, token de usuario con caducidad.
- Un token por pipeline y por entorno: `ci-github-staging-workers-edit` no puede tocar producción.
- Con Terraform: recurso `cloudflare_account_token` (ejemplo en [`terraform/`](terraform/)).
- Para Wrangler en CI, el token necesita los permisos de Workers de la cuenta; para Terraform, los de los recursos que gestiona y nada más.

## Cuándo no aplica

- Si eres una sola persona con una cuenta, el SSO del panel aporta poco: 2FA con llave de seguridad y tokens con caducidad son suficientes.
- Si tu IdP no es compatible (SAML u OIDC), quédate con 2FA obligatoria y revisiones de miembros más frecuentes.

## Cómo comprobarlo

1. **Manage account** › **Members**: todos con 2FA o SSO; solo dos Super Administrators.
2. **API Tokens**: ningún token sin caducidad ni filtro de IP en uso desde CI; ninguna integración con la Global API Key.
3. **Audit Logs**: filtra por creación de tokens y cambios de miembros del último mes ([03](03-auditoria-y-registros.md)).

</details>

## Fuentes

- [Dashboard SSO](https://developers.cloudflare.com/fundamentals/manage-members/dashboard-sso/)
- [2FA](https://developers.cloudflare.com/fundamentals/user-profiles/2fa/)
- [Roles](https://developers.cloudflare.com/fundamentals/manage-members/roles/) y [ámbitos](https://developers.cloudflare.com/fundamentals/manage-members/scope/)
- [Crear tokens](https://developers.cloudflare.com/fundamentals/api/get-started/create-token/), [restringir tokens](https://developers.cloudflare.com/fundamentals/api/how-to/restrict-tokens/), [tokens de cuenta](https://developers.cloudflare.com/fundamentals/api/get-started/account-owned-tokens/), [formatos](https://developers.cloudflare.com/fundamentals/api/get-started/token-formats/)
- [Global API Key (legado)](https://developers.cloudflare.com/fundamentals/api/get-started/keys/)

Todo comprobado el 08-12-2026.
