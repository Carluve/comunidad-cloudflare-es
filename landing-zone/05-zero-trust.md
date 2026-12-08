# 05. Zero Trust base

> **En una frase:** Acceso a tus herramientas internas por identidad, sin VPN y sin abrir puertos.

```mermaid
flowchart LR
    P[Persona del equipo] -->|Cloudflare One Client| GW[Gateway: políticas DNS]
    P -->|navegador| AC[Access: aplicación + política]
    IDP(Proveedor de identidad) --- AC
    M[Máquina o CI] -->|service token| AC
    AC --> TUN[Tunnel]
    TUN --> APP[Panel interno u origen<br/>sin puertos de entrada]
    GW --> INET(Internet)
```

**Qué es y para qué sirve.** [Zero Trust](../CONCEPTOS.md#zero-trust) sustituye a la VPN: [Access](../CONCEPTOS.md#access) pide identidad por aplicación y [Tunnel](../CONCEPTOS.md#tunnel) publica tus servicios internos sin abrir puertos. Tiene su propio plan, gratis hasta 50 usuarios.

**Lo esencial**

1. Crea la organización de Zero Trust y conecta tu proveedor de identidad.
2. Conecta los servidores con Tunnel: sin puertos de entrada.
3. Pon los paneles internos detrás de Access.
4. Si proteges los equipos del personal, usa el cliente de Cloudflare One y Gateway.

Fase: **día 1**. Comprobado en la documentación oficial el **08-12-2026**. Disponibilidad por plan en el [anexo](anexo-planes.md).

<details>
<summary><strong>Detalle</strong>: cómo hacerlo, cuándo no aplica y cómo comprobarlo</summary>

**Qué consigues:** que las herramientas internas no estén abiertas a internet, que los orígenes no tengan puertos de entrada y que los equipos del personal resuelvan DNS con una protección mínima.

## 1. Organización de Zero Trust, IdP y políticas por defecto

1. Entra en **Zero Trust** y elige el **nombre del equipo** (*team name*). Es un identificador interno y el subdominio de `<equipo>.cloudflareaccess.com`. Incluso con el plan gratuito hay que completar el alta ([crear la organización](https://developers.cloudflare.com/cloudflare-one/setup/)).
2. Conecta el **mismo IdP** que usas para el SSO del panel ([02](02-identidad-y-acceso.md)). Con Organizations · *Enterprise*, configúralo una vez y compártelo con la [federación del IdP](https://developers.cloudflare.com/cloudflare-one/integrations/identity-providers/idp-federation/).
3. Deja **One-time PIN** solo como respaldo, no como método principal.
4. Crea **políticas reutilizables** para no repetirlas en cada aplicación (opinión): «Equipo» (grupo del IdP), «Administradores» (grupo del IdP + MFA) y «Máquinas» (*service tokens*, acción *Service Auth*).
5. Duración de sesión corta para lo sensible (horas, no semanas).

**Plan:** el plan Free de Zero Trust admite hasta 50 usuarios; por encima, *Pay-as-you-go* cuesta 7 $ por usuario y mes, y *Contract* (Enterprise) va por contrato ([planes de SASE / Zero Trust](https://www.cloudflare.com/plans/zero-trust-services/), 08-12-2026). Los *service tokens* no consumen plazas ([gestión de plazas](https://developers.cloudflare.com/cloudflare-one/team-and-resources/users/seat-management/)).

## 2. Tunnel en lugar de puertos abiertos

**Cloudflare Tunnel** conecta tu origen con Cloudflare desde dentro: `cloudflared` abre conexiones **solo de salida** (puerto 7844, TCP/UDP, HTTP/2 o QUIC), así que el firewall puede **bloquear toda entrada** ([Tunnel](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/), [opciones de conectividad](https://developers.cloudflare.com/cloudflare-one/networks/connectivity-options/)).

- Ejecuta **al menos dos réplicas** de `cloudflared` por túnel, en máquinas distintas (opinión, alineada con la responsabilidad que la documentación deja en tu lado: «operar conectores redundantes»).
- Crea los túneles **gestionados desde el panel o Terraform** (`cloudflare_zero_trust_tunnel_cloudflared`), no con ficheros locales sueltos.
- El origen ve la IP de `cloudflared`, no la del cliente: en HTTP, usa la cabecera `CF-Connecting-IP`.
- No soporta protocolos iniciados por el servidor (VoIP, SIP).
- Authenticated Origin Pulls no aplica a hostnames servidos por Tunnel: el túnel ya autentica el tráfico.

Si no puedes instalar `cloudflared`, la alternativa es un origen público restringido: Full (strict) + AOP con certificado propio + firewall ([04](04-linea-base-por-zona.md#el-origen-solo-detrás-de-cloudflare)).

## 3. Paneles internos detrás de Access

Todo lo que no sea para el público (paneles de administración, Grafana, staging, *previews*) va detrás de **Access**:

- Para Workers, la opción más directa es **Access a nivel de Worker** (**Workers & Pages** › tu Worker › **Access**), que protege rutas, dominios propios, `workers.dev` y *previews*.
- Valida siempre el JWT de Access en tu aplicación (cabecera `Cf-Access-Jwt-Assertion`): si alguien llega al origen por otro camino, sin JWT no entra.
- Para máquinas y CI, **service tokens** con política *Service Auth*, uno por consumidor, con caducidad y rotación.

Paso a paso y código: [Panel de administración detrás de Access](../buenas-practicas/seguridad/access-panel-admin.md) y la arquitectura [07: Panel interno con Access](../arquitecturas/07-panel-interno-access/).

## 4. Cloudflare One Client (antes WARP) con perfiles de dispositivo

Solo si quieres proteger también la navegación o el acceso a redes privadas de los equipos del personal.

- Un **perfil por defecto** para la mayoría, y perfiles específicos por grupo del IdP, sistema operativo o red (por ejemplo, la oficina como *managed network*) ([perfiles](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/configure/device-profiles/)).
- Despliega con tu MDM y deja en el fichero de MDM solo el nombre de la organización: los parámetros del MDM **mandan sobre** lo que configures en el panel ([despliegue con MDM](https://developers.cloudflare.com/learning-paths/secure-internet-traffic/connect-devices-networks/mdm/)).
- Define quién puede inscribir dispositivos (**permisos de inscripción**) con el mismo grupo del IdP.
- Revisa el **split tunnel** antes de extenderlo: un rango mal excluido deja tráfico fuera de Gateway.

## 5. Gateway con políticas DNS mínimas

La forma más sencilla de empezar es el filtrado DNS: poco esfuerzo y protección inmediata ([fases recomendadas](https://developers.cloudflare.com/cloudflare-one/traffic-controls/get-started/)).

Política mínima recomendada por la documentación: **bloquear todas las categorías de seguridad** (malware, phishing, mando y control, etc.).

| Selector | Operador | Valor | Acción |
| --- | --- | --- | --- |
| Security Categories | in | *All security risks* | Block |

```hcl
resource "cloudflare_zero_trust_gateway_policy" "bloquear_amenazas" {
  account_id  = var.cloudflare_account_id
  name        = "DNS: bloquear categorías de seguridad"
  description = "Gestionado con Terraform"
  precedence  = 20
  enabled     = true
  action      = "block"
  filters     = ["dns"]
  traffic     = "any(dns.security_category[*] in {68 178 80 83 176 175 117 131 134 151 153})"
}
```

Los números son los identificadores de las categorías de seguridad según la [guía de políticas DNS recomendadas](https://developers.cloudflare.com/learning-paths/secure-internet-traffic/build-dns-policies/recommended-dns-policies/) (08-12-2026). Para no depender de ellos, puedes leerlos con la fuente de datos `cloudflare_zero_trust_gateway_categories_list`.

Después, opcional:

- Una **lista de dominios corporativos permitidos** con precedencia alta, para que no los bloquee una categoría.
- Categorías de contenido según tu política de uso, **primero en *Allow* con registro** para ver falsos positivos y luego en *Block*.

## Cuándo no aplica

- **Sin herramientas internas ni personal que proteger** (por ejemplo, una API pública sin panel): puedes saltarte los puntos 4 y 5. El 2 (Tunnel) sigue siendo recomendable si tienes un origen propio.
- **Todo en Workers, sin origen propio:** Tunnel no hace falta; Access a nivel de Worker sí.
- Si ya tienes otro proveedor de ZTNA o de filtrado DNS, no dupliques: usa Access solo donde aporte.

## Cómo comprobarlo

1. Abre la URL del panel interno en una ventana privada: debe aparecer la pantalla de Access.
2. `curl -s -o /dev/null -w "%{http_code}\n" https://admin.example.com` sin credenciales: no debe devolver `200`.
3. Desde fuera, un escaneo de puertos al origen no debe mostrar nada abierto (solo en tus máquinas).
4. En un equipo inscrito, un dominio de prueba de malware debe resolverse a la página de bloqueo, y aparecer en los registros de Gateway.

</details>

## Fuentes

- [Crear la organización de Zero Trust](https://developers.cloudflare.com/cloudflare-one/setup/)
- [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/), [opciones de conectividad](https://developers.cloudflare.com/cloudflare-one/networks/connectivity-options/)
- [Access para Workers](https://developers.cloudflare.com/workers/configuration/cloudflare-access/), [service tokens](https://developers.cloudflare.com/cloudflare-one/access-controls/service-credentials/service-tokens/)
- [Perfiles de dispositivo](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/configure/device-profiles/)
- [Gateway: primeros pasos](https://developers.cloudflare.com/cloudflare-one/traffic-controls/get-started/), [políticas DNS recomendadas](https://developers.cloudflare.com/learning-paths/secure-internet-traffic/build-dns-policies/recommended-dns-policies/)
- [Arquitectura de referencia: Identity-gated edge](https://developers.cloudflare.com/reference-architecture/architectures/identity-gated-edge/)

Todo comprobado el 08-12-2026.
