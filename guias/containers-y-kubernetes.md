[Inicio](../README.md) › [Guías](README.md) › Containers y Kubernetes

# Containers y Kubernetes

> **En una frase:** Cloudflare Containers ejecuta tus imágenes de contenedor bajo demanda, controladas desde un Worker; para un clúster de Kubernetes que ya tienes, Cloudflare no ofrece Kubernetes gestionado: lo conectas con Cloudflare Tunnel.

```mermaid
flowchart TD
    Q{"¿Qué necesitas ejecutar?"}
    Q -- "Lógica HTTP, APIs, front" --> W["Workers"]
    Q -- "Un binario, otro lenguaje, Linux completo" --> C["Containers"]
    Q -- "Código no fiable o de agentes" --> S["Sandbox"]
    Q -- "Ya tengo un clúster de Kubernetes" --> T["Tunnel hacia el clúster"]
```

**Lo esencial**

1. **Containers** está disponible para producción (GA desde el 13-04-2026) en el plan Workers Paid.
2. Arranca bajo demanda, se para al quedar inactivo y cobra por cada 10 ms en marcha. La CPU se cobra por uso real; memoria y disco, por lo aprovisionado.
3. Úsalo cuando un Worker no basta: binarios nativos, lenguajes sin soporte en Workers, herramientas de línea de comandos o más memoria.
4. **Kubernetes:** no hay oferta gestionada de Kubernetes en Cloudflare. Un clúster existente se conecta con `cloudflared` desplegado dentro del clúster.

Comprobado en la documentación oficial el **08-12-2026**.

<details>
<summary><strong>Detalle</strong>: Workers o Containers, límites, precio, cómo se despliega y cómo conectar Kubernetes</summary>

## Workers o Containers

| Usa Workers si… | Usa Containers si… |
| --- | --- |
| Tu código es JavaScript, TypeScript, Python o WebAssembly. | Necesitas un binario nativo, otro lenguaje o un sistema de ficheros Linux completo. |
| Las peticiones son cortas y quieres arranque casi instantáneo. | Aceptas que el primer arranque tarde más mientras el contenedor se inicia. |
| Te basta con la memoria de un Worker. | Necesitas hasta 12 GiB de memoria y 4 vCPU por instancia. |

Lo habitual es combinarlos: un Worker recibe la petición y la envía al contenedor adecuado (cada contenedor está asociado a un Durable Object que decide qué instancia atiende).

## Tipos de instancia y límites

| Tipo | vCPU | Memoria | Disco |
| --- | --- | --- | --- |
| lite | 1/16 | 256 MiB | 2 GB |
| basic | 1/4 | 1 GiB | 4 GB |
| standard-1 | 1/2 | 4 GiB | 8 GB |
| standard-2 | 1 | 6 GiB | 12 GB |
| standard-3 | 2 | 8 GiB | 16 GB |
| standard-4 | 4 | 12 GiB | 20 GB |

También hay tipos a medida (desde 1 vCPU, con el máximo de standard-4). Por cuenta: hasta 15 000 vCPU, 60 TiB de memoria y 300 TB de disco en instancias simultáneas, y 50 GB de imágenes guardadas. Fuente: [límites](https://developers.cloudflare.com/containers/platform/limits/) (página del 03-12-2026).

## Precio

Incluido en Workers Paid (5 $/mes): 25 GiB-hora de memoria, 375 vCPU-minuto y 200 GB-hora de disco al mes. Después: 0,0000025 $ por GiB-segundo, 0,000020 $ por vCPU-segundo y 0,00000007 $ por GB-segundo. Salida de datos: 0,025 $/GB en Norteamérica y Europa, con 1 TB incluido. Fuente: [precios](https://developers.cloudflare.com/containers/platform/pricing/) (07-12-2026).

Ejemplo orientativo: una instancia `basic` (1 GiB) despierta 4 horas al día, 30 días, son 120 GiB-hora de memoria: 95 por encima de lo incluido, unos 0,86 $ de memoria al mes, más la CPU que use de verdad y el disco.

## Cómo se despliega

1. Proyecto nuevo: `npm create cloudflare@latest -- --template=cloudflare/templates/containers-template`.
2. En `wrangler.jsonc`, el bloque `containers` apunta a tu `Dockerfile` (o a una imagen de un registro, también Docker Hub) y fija `instance_type`.
3. `npx wrangler deploy` construye la imagen, la sube y despliega el Worker que la controla. Necesitas Docker en local para construir.

## Kubernetes: qué hay y qué no

- **No hay** Kubernetes gestionado en Cloudflare: Containers no expone la API de Kubernetes ni acepta manifiestos de Kubernetes.
- **Sí hay** una guía oficial para conectar un clúster existente: `cloudflared` como *Deployment* propio dentro del clúster, con el token del túnel en un *Secret* y varias réplicas para alta disponibilidad ([guía de Kubernetes](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/deployment-guides/kubernetes/), 12-11-2026).
- Los servicios del clúster se quedan como `ClusterIP`: no hace falta `LoadBalancer` ni `NodePort`. Desde el túnel publicas unos (con Access delante) y dejas otros solo para el equipo con el Cloudflare One Client.
- La documentación desaconseja el autoescalado de `cloudflared`: al quitar réplicas se cortan las conexiones abiertas. Las réplicas sirven para disponibilidad, no reparten carga.
- Para `kubectl` a través del túnel hay un [tutorial oficial](https://developers.cloudflare.com/cloudflare-one/tutorials/tunnel-kubectl/).
- Desde un Worker puedes llegar a servicios privados del clúster con Workers VPC y un binding al túnel.

## Fuentes

- [Containers](https://developers.cloudflare.com/containers/) (03-12-2026) y [GA de Containers y Sandboxes](https://developers.cloudflare.com/changelog/post/2026-04-13-containers-sandbox-ga/) (13-04-2026)
- [Límites](https://developers.cloudflare.com/containers/platform/limits/) y [precios](https://developers.cloudflare.com/containers/platform/pricing/)
- [Tunnel en Kubernetes](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/deployment-guides/kubernetes/)

</details>
