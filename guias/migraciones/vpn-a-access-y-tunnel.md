[Inicio](../../README.md) › [Guías](../README.md) › [Migraciones](README.md) › VPN a Access y Tunnel

# De una VPN de acceso remoto a Access y Tunnel

> **En una frase:** Conectas la red con Cloudflare Tunnel, das acceso por aplicación y por persona con Access y, si hace falta llegar a IPs privadas, usas el Cloudflare One Client. La VPN se apaga cuando nadie la usa.

## Cuándo tiene sentido

- La VPN da acceso a toda la red cuando la gente solo necesita unas pocas aplicaciones.
- El concentrador VPN es caro de mantener o tiene vulnerabilidades pendientes.
- Hay personas de fuera (proveedores, auditores) que necesitan una sola aplicación.

## Requisitos

- Zero Trust activado en la cuenta y un proveedor de identidad conectado (o códigos de un solo uso por correo para empezar).
- Un servidor o máquina virtual dentro de cada red para ejecutar `cloudflared`, con salida al puerto 7844.
- El inventario de lo que se usa por la VPN: aplicaciones web, SSH, RDP, bases de datos y rangos de IP.

## Pasos, por fases

**Fase 1. Aplicaciones web, sin instalar nada en los equipos**

1. Crea el túnel: **Networking › Tunnels › Create a tunnel**, instala `cloudflared` con el comando que te da el panel.
2. Por cada aplicación web, una ruta pública: **Routes › Add route › Published application**.
3. **Antes** de dar la URL a nadie, protégela con una aplicación de Access y una política (paso a paso en [Access y Tunnel](../access-y-tunnel-paso-a-paso.md)).
4. SSH y VNC también pueden ir sin cliente, renderizados en el navegador.

**Fase 2. Red privada con el Cloudflare One Client**

1. Ruta de red privada: **Networking › Routes › Create route › Tunnel CIDR**, con el rango interno.
2. Despliega el Cloudflare One Client (antes WARP) en los equipos e inscríbelos en tu organización.
3. Revisa el *split tunnel* para que el rango privado vaya por Cloudflare.
4. Por defecto, cualquier equipo inscrito llega a toda la red conectada: añade políticas de red de Gateway por identidad y postura del dispositivo.

**Fase 3. Apagar la VPN**

- Mira en los registros de Access y Gateway que el tráfico ha pasado a Cloudflare y en los de la VPN que nadie entra.
- Mientras convivan, el cliente y la VPN deben repartirse rutas y DNS: el tráfico de cada uno excluido del otro y el filtrado DNS activo solo en uno de los dos.

## Probar sin cortar el servicio

- Empieza con un grupo piloto y una o dos aplicaciones, con la VPN todavía activa.
- Prueba desde fuera de la oficina, sin VPN, con una persona que tenga acceso y otra que no.
- Comprueba en los registros de Access del panel de Zero Trust que las denegaciones son las que esperas.

## Marcha atrás

La VPN sigue funcionando durante toda la migración: si algo falla, la gente vuelve a conectarse por ella. Para retirar una aplicación publicada, quita su ruta del túnel.

## Coste y riesgos

- **Coste:** Zero Trust tiene un plan sin coste para equipos pequeños; a partir de ahí, por usuario. Detalle y límites en el [anexo de planes de la landing zone](../../landing-zone/anexo-planes.md). En Enterprise, a medida.
- **Riesgos:** una ruta pública sin aplicación de Access queda abierta a Internet; políticas *Bypass* mal puestas; un único `cloudflared` como punto de fallo (ejecuta réplicas); conflictos de rutas y DNS mientras conviven cliente y VPN.

**Arquitectura relacionada:** [07. Panel interno con Access](../../arquitecturas/07-panel-interno-access/). Guía completa: [landing zone, Zero Trust](../../landing-zone/05-zero-trust.md).

Fuentes: [Replace your VPN](https://developers.cloudflare.com/cloudflare-one/setup/replace-vpn/) (17-04-2026), [Cloudflare One Client con VPN heredadas](https://developers.cloudflare.com/cloudflare-one/team-and-resources/devices/cloudflare-one-client/deployment/vpn/) (17-04-2026), [migración de concentradores VPN por fases](https://developers.cloudflare.com/reference-architecture/design-guides/network-vpn-migration/) (12-10-2026), [conectar un CIDR privado](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/private-net/cloudflared/connect-cidr/).
