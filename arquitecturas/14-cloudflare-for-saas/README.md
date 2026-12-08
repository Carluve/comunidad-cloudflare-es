[Inicio](../../README.md) › [Arquitecturas](../README.md) › [SaaS](../README.md#saas) · [← 13](../13-saas-multiinquilino/) · [15 →](../15-workers-for-platforms/)

# 14. Dominios de cliente con Cloudflare for SaaS

<img src="../../img/iconos/naranja/cloudflare-for-platforms.svg" width="24" height="24" alt="Cloudflare for Platforms" title="Cloudflare for Platforms"> <img src="../../img/iconos/naranja/ssl.svg" width="24" height="24" alt="SSL/TLS" title="SSL/TLS"> <img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers">

> **En una frase:** Que cada cliente de tu SaaS use su propio dominio (`tienda.cliente.com`) con HTTPS automático y tus protecciones, sin que tengas que gestionar certificados a mano.

![Diagrama de la arquitectura 14: Dominios de cliente con Cloudflare for SaaS. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. Tu cliente crea un CNAME de su dominio hacia un hostname de tu zona SaaS.
2. Tú das de alta su dominio como *custom hostname* por API.
3. Cloudflare valida el dominio y emite y renueva el certificado solo.
4. El tráfico llega a tu Worker (o a tu origen) con el hostname del cliente.

**Familia:** SaaS  
**Nivel:** intermedio  
**Piezas:** Cloudflare for SaaS (custom hostnames), Workers, SSL/TLS, WAF  
**Framework recomendado:** [Hono](../../guias/frameworks.md#hono)  
**Precio orientativo:** 100 dominios incluidos; luego 0,10 $ por dominio al mes. De 20 $/mes (Pro, 50 dominios) a unos 2190 $/mes (20 000 dominios); más de 50 000, · *Enterprise* a medida  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>

## Cómo funciona

1. Tienes una zona propia para el SaaS (por ejemplo `example-saas.com`) con un *fallback origin*: puede ser tu Worker en una ruta de esa zona o tu servidor.
2. El cliente, en su DNS, apunta `tienda.cliente.com` con un CNAME a `clientes.example-saas.com`.
3. Tu backend crea el *custom hostname* por API. Cloudflare comprueba que el dominio apunta a ti (validación HTTP o TXT) y emite el certificado.
4. A partir de ahí, las peticiones a `tienda.cliente.com` pasan por tu zona: WAF, caché, reglas y Workers se aplican igual que a tus propios dominios.
5. Tu Worker lee el hostname de la petición y resuelve el cliente ([13](../13-saas-multiinquilino/)).

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| Tus clientes quieren su marca en la URL: tiendas, webs, portales, documentación. | Basta un subdominio tuyo por cliente (`acme.example-saas.com`): un registro comodín y tu Worker, sin custom hostnames. |
| Quieres que el certificado de cada cliente se renueve solo. | Cada cliente sube y ejecuta su propio código: combínala con [15 Workers for Platforms](../15-workers-for-platforms/). |

## Cómo escala y sus límites

- **Incluidos:** 100 custom hostnames en Free, Pro y Business; luego 0,10 $ por hostname al mes, hasta **50 000** en esos planes.
- **Por encima de 50 000** o con necesidades especiales: · *Enterprise*.
- **Solo Enterprise:** certificados propios del cliente, CSR, elegir la autoridad certificadora, hostnames comodín, mTLS, conjuntos de reglas WAF por cliente y, como complementos de pago, *apex proxying* (dominio raíz sin CNAME) y metadatos por hostname.
- **Dominio raíz del cliente:** sin *apex proxying*, el cliente necesita un proveedor DNS que admita CNAME en la raíz (*CNAME flattening*) o usar `www`.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Origen | Worker como *fallback origin* | Tu servidor detrás de Tunnel si la app no está en Workers. |
| Almacenamiento | KV con hostname → cliente | D1 si además guardas el estado de validación y lo consultas en el panel. |
| Base de datos | La de tu SaaS ([13](../13-saas-multiinquilino/)) | — |
| IA y modelos | — | No aplica. |

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| Certificados | Emisión y renovación automáticas por hostname | Todos |
| WAF | Las reglas de tu zona SaaS protegen todos los dominios de cliente | Según el plan de la zona; reglas por cliente · *Enterprise* |
| DDoS | Igual que en tus dominios | Todos |
| Rate limiting y bots | Por hostname de cliente si lo incluyes en la expresión | Todos; Bot Management · *Enterprise* |
| Validación de dominio | Evita que alguien dé de alta un dominio que no controla | Todos |

## Precio: MVP, crecimiento y escala

<!-- costes:14 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Dominios de cliente | 50 / 1000 / 20 000 hostnames |
| Tráfico | El de tu aplicación (ver 13); aquí solo el coste de los dominios |
| Plan de la zona SaaS | Pro / Pro / Business |

| Escenario | Total al mes |
| --- | --- |
| MVP | **20,00 $** |
| Crecimiento | **110,00 $** |
| Escala | **2 190,00 $ + a medida** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cloudflare for SaaS: hostnames de cliente | 50 hostnames | dentro de lo incluido (100 nombre de host) | 0,00 $ |
| Plan Pro | Plan Pro | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **20,00 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cloudflare for SaaS: hostnames de cliente | 1000 hostnames | (1 000 − 100) × 0,10 $ / nombre de host | 90,00 $ |
| Plan Pro | Plan Pro | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **110,00 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cloudflare for SaaS: hostnames de cliente | 20 000 hostnames | (20 000 − 100) × 0,10 $ / nombre de host | 1 990,00 $ |
| Plan Business | Plan Business | 200,00 $ / zona/mes (anual) | 200,00 $ |
| Más de 50 000 hostnames, certificados propios del cliente, hostnames comodín, apex proxying y reglas WAF por cliente · *Enterprise* | | | a medida |
| **Total** | | | **2 190,00 $ + a medida** |

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:14 -->

## Código mínimo

```bash
# Alta de un dominio de cliente (sin IDs reales)
curl "https://api.cloudflare.com/client/v4/zones/$ZONE_ID/custom_hostnames" \
  --request POST \
  --header "Authorization: Bearer $CLOUDFLARE_API_TOKEN" \
  --json '{ "hostname": "tienda.cliente.example", "ssl": { "method": "http", "type": "dv" } }'
```

</details>

## Enlaces oficiales

- [Cloudflare for SaaS](https://developers.cloudflare.com/cloudflare-for-platforms/cloudflare-for-saas/)
- [Cloudflare for SaaS: planes](https://developers.cloudflare.com/cloudflare-for-platforms/cloudflare-for-saas/plans/)
- [Design guide: Extend Cloudflare's benefits to SaaS providers' end-customers](https://developers.cloudflare.com/reference-architecture/design-guides/extending-cloudflares-benefits-to-saas-providers-end-customers/)
- [Design guide: Leveraging Cloudflare for your SaaS applications](https://developers.cloudflare.com/reference-architecture/design-guides/leveraging-cloudflare-for-your-saas-applications/)
