[Inicio](../README.md) › [Guías](README.md) › Empezar con Cloudflare

# Empezar con Cloudflare: lo que hay que saber el primer día

> **En una frase:** Las siete cosas que más dudas y más sustos dan al empezar (workers.dev, dominios, Workers que se llaman entre sí, landing y CMS, Containers, Terraform, cuentas y permisos, Access y túneles), cada una resumida y enlazada a su guía completa.

```mermaid
flowchart LR
    A["1. Dominio propio"] --> B["2. Gateway y service bindings"]
    B --> C["3. Landing y CMS"]
    C --> D["4. Containers"]
    D --> E["5. Terraform"]
    E --> F["6. Cuentas y roles"]
    F --> G["7. Access y Tunnel"]
```

**Lo esencial**

1. En `<worker>.<subdominio>.workers.dev` no se aplican las reglas de tu zona: pon un dominio propio y cierra `workers.dev` y las URLs de versión, o protégelas con Access.
2. Un Worker público hace de puerta y llama a los demás por service binding; los internos no tienen URL.
3. Landing en Static Assets (0 $), CMS con EmDash o Payload, WordPress con APO.
4. Containers (GA) para lo que no cabe en un Worker; Kubernetes no se ofrece gestionado, se conecta con Tunnel.
5. Dos Super Administradores con 2FA; el resto, roles por dominio o por recurso.

Comprobado en la documentación oficial y el changelog el **08-12-2026**.

<details>
<summary><strong>Detalle</strong>: las siete cosas, una por una</summary>

## 1. workers.dev y dominio propio

Al desplegar un Worker, Cloudflare le da una URL en `<nombre>.<tu-subdominio>.workers.dev`. Es cómoda para probar, pero:

| | `workers.dev` | Custom Domain o ruta en tu zona |
| --- | --- | --- |
| Tus reglas de WAF, rate limiting de zona y bots | No se aplican: no está en tu zona | Sí |
| TLS y certificado | Los de `workers.dev` | Los de tu zona (versión mínima, HSTS…) |
| Browser Integrity Check | Siempre activo, no se puede desactivar | Configurable |
| Access | Sí, desde la pestaña **Access** del Worker | Sí |

Qué hacer en producción:

- Añade un **Custom Domain** (`routes: [{ "pattern": "app.empresa.com", "custom_domain": true }]`): Cloudflare crea el DNS y el certificado.
- Pon `"workers_dev": false` **y** `"preview_urls": false` en `wrangler.jsonc`. Desactivar `workers.dev` no desactiva las URLs de versión ni de vista previa.
- Si lo desactivas en el panel pero no en el fichero, el siguiente `wrangler deploy` lo vuelve a activar.
- Desde Wrangler 4.44, si no indicas `preview_urls`, las URLs de versión siguen al valor de `workers_dev`. Mejor explícito.
- ¿Necesitas las vistas previas? Déjalas activas y protégelas con Access: **Workers & Pages › tu Worker › Access**, o la tarjeta **Protect all Workers** para toda la cuenta.

Detalle: [checklist de producción](../buenas-practicas/worker-en-produccion.md). Fuentes: [workers.dev](https://developers.cloudflare.com/workers/configuration/routing/workers-dev/), [Version URLs](https://developers.cloudflare.com/workers/versions-and-deployments/version-urls/), [changelog del 23-10-2025](https://developers.cloudflare.com/changelog/post/2025-10-23-preview-url-default-behavior/).

## 2. Un gateway y Workers internos sin URL

Un único Worker con dominio propio recibe la API y llama a los demás por **service binding** con RPC. Los internos no tienen ruta, ni `workers.dev`, ni URLs de versión: desde Internet no existen. Las llamadas no salen a Internet y no cobran una petición extra.

Diagrama y `wrangler.jsonc` completos en la [arquitectura 22](../arquitecturas/22-gateway-api-service-bindings/). Por qué no usar `fetch()` a la URL de otro Worker tuyo (error 1042, WAF que no se aplica): [Workers que se llaman](../buenas-practicas/workers-que-se-llaman.md).

## 3. Landing pages y CMS

Astro en Static Assets para una landing (0 $ de cómputo), EmDash o Payload si marketing necesita un panel (desde 5 $), WordPress con APO si ya lo tenéis (5 $ sobre Free o incluido en Pro). Comparación, despliegue y coste: [Landing pages y CMS](landing-y-cms.md).

## 4. Containers y Kubernetes

Containers ejecuta imágenes bajo demanda desde un Worker, es GA desde el 13-04-2026 y se cobra por uso dentro de Workers Paid. No hay Kubernetes gestionado: un clúster existente se conecta con `cloudflared` dentro del clúster. Detalle, límites y precio: [Containers y Kubernetes](containers-y-kubernetes.md).

## 5. Terraform

Lo mínimo para dejar todas las zonas de varias cuentas con la misma línea base, en tres ficheros: [Terraform mínimo](terraform-minimo.md). Lo completo: [landing zone en Terraform](../landing-zone/terraform/).

## 6. Cuentas, Super Administrator y roles

- **Super Administrator:** quien crea la cuenta lo es. Solo un Super Administrator con el correo verificado puede gestionar miembros. Ten **dos**, no más.
- **2FA:** al menos dos factores por persona (llave de seguridad y TOTP) y los **códigos de respaldo** guardados en el gestor de contraseñas del equipo. Un Super Administrator puede exigir 2FA a todos los miembros (**2FA Enforcement**).
- **Acceso de emergencia:** el segundo Super Administrator es la vía de recuperación. Si usáis SCIM, la documentación explica cómo restaurar un Super Administrator con el token de cuenta de SCIM ([SCIM troubleshooting](https://developers.cloudflare.com/fundamentals/account/account-security/scim-setup/troubleshooting/)). Guarda ese token como secreto de emergencia.
- **Acceso solo a ciertas cosas:** cada permiso es **actor + rol + ámbito**. El ámbito puede ser toda la cuenta, **dominios concretos**, **grupos de dominios** (por ejemplo «producción») o **recursos concretos** (una aplicación de Access, un túnel, una política de Gateway). Desde el 19-08-2026, quien solo tiene roles de recursos concretos ve en las listas de Access solo esos recursos.
- **Grupos de usuarios:** asigna las políticas a grupos en lugar de a personas.

Paso a paso, con captura del panel: [landing zone, identidad y acceso](../landing-zone/02-identidad-y-acceso.md). Fuentes: [gestionar miembros](https://developers.cloudflare.com/fundamentals/manage-members/manage/) (15-10-2026), [ámbitos](https://developers.cloudflare.com/fundamentals/manage-members/scope/) (16-09-2026), [2FA](https://developers.cloudflare.com/fundamentals/user-profiles/2fa/) (04-12-2026), [changelog del 19-08-2026](https://developers.cloudflare.com/changelog/post/2026-08-19-granular-permissions-resource-lists/).

![Panel de Cloudflare: Manage Account, Members, con las columnas Super admin y 2FA](../img/capturas/dash-members-roles.png)

## 7. Políticas de Access y túneles

Cómo crear una política (Allow, Block, Service Auth, Bypass; Include, Require, Exclude), proteger una aplicación, publicar un servicio con Tunnel y conectar una red privada: [Access y Tunnel paso a paso](access-y-tunnel-paso-a-paso.md).

## Sin confirmar

- El término «token de emergencia» no aparece como tal en la documentación. Lo hemos interpretado como el segundo Super Administrator, los códigos de respaldo de la 2FA y, con SCIM, el token de cuenta que permite restaurar un Super Administrator.

</details>
