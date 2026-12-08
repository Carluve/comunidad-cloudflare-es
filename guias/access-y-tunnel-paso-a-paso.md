[Inicio](../README.md) › [Guías](README.md) › Access y Tunnel paso a paso

# Access y Tunnel paso a paso

> **En una frase:** Cómo crear una política de Access, protegerle una aplicación y publicar un servicio, o conectar una red privada, con Cloudflare Tunnel sin abrir puertos.

```mermaid
flowchart LR
    U["Persona del equipo"] --> AC["Access: política"]
    AC --> T["Tunnel: ruta pública"]
    T --> S["Servicio en tu red"]
    W["Cloudflare One Client"] -.-> R["Tunnel: ruta CIDR privada"]
    R -.-> P["Red privada"]
```

**Lo esencial**

1. Access deniega por defecto: solo entra quien cumple una política *Allow*.
2. Crea políticas reutilizables (equipo, contratistas, máquinas) y asígnalas a varias aplicaciones.
3. Tunnel conecta tu servidor con Cloudflare desde dentro, por conexiones salientes al puerto 7844: no hay puertos de entrada abiertos.
4. Ruta **pública** (*published application*) para publicar una web en un hostname; ruta **CIDR** o de hostname privado para llegar a una red con el Cloudflare One Client.
5. Una ruta pública sin aplicación de Access queda abierta a todo Internet.

Comprobado en la documentación oficial el **08-12-2026**. Rutas del panel tal como aparecen en la documentación en esa fecha; el panel cambia de nombres con frecuencia.

<details>
<summary><strong>Detalle</strong>: políticas, aplicación, túnel público, red privada, Workers, y comprobaciones</summary>

## 1. Crear una política de Access

Ruta del panel: **Zero Trust › Access controls › Policies › Add a policy**.

Una política tiene una **acción** y unas **reglas**:

| Acción | Para qué |
| --- | --- |
| **Allow** | Deja pasar a quien cumple las reglas. Es la normal. |
| **Block** | Excepciones dentro de una aplicación con varias políticas. Access ya deniega por defecto. |
| **Service Auth** | Máquinas con *service token* o certificado mTLS, sin inicio de sesión. |
| **Bypass** | Quita Access para ese tráfico y no lo registra. Úsala solo para rutas que deben ser públicas y pruébala antes. |

| Regla | Cómo combina |
| --- | --- |
| **Include** | Basta con cumplir una de las condiciones (O). |
| **Require** | Hay que cumplirlas todas (Y). |
| **Exclude** | Quien la cumpla no entra por esta política. |

Ejemplo, «Equipo con MFA»: acción *Allow*; *Include* «Emails ending in `@empresa.com`»; *Require* «Authentication method: mfa» (o el grupo de tu IdP).

## 2. Proteger una aplicación pública

Ruta: **Zero Trust › Access controls › Applications › Create new application › Self-hosted and private › Add public hostname**.

1. Elige el dominio y el subdominio (por ejemplo `admin.empresa.com`).
2. En **Access policies**, añade la política del paso 1.
3. Elige los proveedores de identidad. Con uno solo, activa **Apply instant authentication**.
4. Ajusta **Session Duration**.
5. **Create**.

En tu aplicación, valida el JWT de la cabecera `Cf-Access-Jwt-Assertion` (firma, `aud` e `iss`): es la defensa por si alguien llega por otra ruta. Ejemplo en la [arquitectura 07](../arquitecturas/07-panel-interno-access/).

![Panel de Cloudflare: Zero Trust, Access controls, Applications, con varias aplicaciones de ejemplo y sus políticas](../img/capturas/dash-access-apps.png)

## 3. Proteger Workers, workers.dev y vistas previas

Ruta: **Workers & Pages › tu Worker › pestaña Access**. Protege de una vez todos los hostnames del Worker: rutas, Custom Domains, `workers.dev` y vistas previas. Para todas las cuentas: tarjeta **Protect all Workers** en **Workers & Pages**, con la opción **Previews only** o **All traffic**. Requiere tener Zero Trust activado en la cuenta ([documentación](https://developers.cloudflare.com/workers/configuration/cloudflare-access/)).

## 4. Publicar un servicio con Tunnel

Ruta: **Networking › Tunnels › Create a tunnel**.

1. Pon un nombre que diga qué conecta (`oficina-madrid`, `k8s-prod`).
2. Elige el sistema operativo, copia el comando de instalación de `cloudflared` y ejecútalo en un servidor de esa red. El comando lleva el token del túnel: trátalo como un secreto.
3. Espera a que aparezca como conectado y pulsa **Continue**.
4. En la pestaña **Routes**: **Add route › Published application**. Subdominio, dominio y **Service URL** (por ejemplo `http://localhost:8080`).
5. **Add route**. Desde ese momento el hostname es público: crea antes la aplicación de Access del paso 2 si no debe serlo.

Notas de la documentación:
- Un subdominio de más de un nivel (`a.b.empresa.com`) necesita un certificado avanzado.
- La ruta por ruta (*path*) no reescribe la URL: el servicio recibe la ruta completa.
- Alta disponibilidad: el mismo túnel puede correr en varios servidores (hasta 25 réplicas). Las réplicas son para disponibilidad, no reparten carga.

## 5. Conectar una red privada

1. Ruta: **Networking › Routes › Create route › Tunnel CIDR**. Elige el túnel e indica la IP o el rango (`10.0.0.0/24`).
2. Las personas se conectan con el **Cloudflare One Client** inscrito en tu organización.
3. Controla quién llega a qué con políticas de Gateway (red) o con una aplicación de Access para destinos privados.
4. Si prefieres nombres a IPs, usa una ruta de **hostname privado**.

## 6. Comprobaciones

- `curl -I https://admin.empresa.com` sin sesión: debe redirigir al inicio de sesión de Access, no responder 200.
- En **Networking › Tunnels**, el túnel aparece como sano y con sus réplicas.
- En los registros de Access aparecen los inicios de sesión permitidos y denegados.
- Desde fuera, el servidor no tiene puertos de entrada abiertos.

## Fuentes

- [Access policies](https://developers.cloudflare.com/cloudflare-one/access-controls/policies/) (página del 17-11-2026)
- [Self-hosted public application](https://developers.cloudflare.com/cloudflare-one/access-controls/applications/http-apps/self-hosted-public-app/) (07-12-2026)
- [Create a remotely-managed tunnel](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/get-started/create-remote-tunnel/) (23-06-2026)
- [Deploy cloudflared replicas](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/configure-tunnels/tunnel-availability/deploy-replicas/) (17-04-2026)
- [Cloudflare Access para Workers](https://developers.cloudflare.com/workers/configuration/cloudflare-access/)
- Más contexto en la [landing zone: Zero Trust](../landing-zone/05-zero-trust.md).

</details>
