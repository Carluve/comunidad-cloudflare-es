[Inicio](../../README.md) › [Arquitecturas](../README.md) › [Web y contenidos](../README.md#web-y-contenidos) · [← 08](../08-cms-emdash/) · [10 →](../10-ecommerce-headless/)

# 09. WordPress con APO

<img src="../../img/iconos/naranja/automatic-platform-optimization.svg" width="24" height="24" alt="APO" title="APO"> <img src="../../img/iconos/naranja/waf.svg" width="24" height="24" alt="WAF" title="WAF"> <img src="../../img/iconos/naranja/access.svg" width="24" height="24" alt="Access" title="Access">

> **En una frase:** Tu WordPress de siempre, en tu hosting de siempre, con Cloudflare delante sirviendo el HTML desde la caché y frenando ataques antes de que lleguen al servidor.

![Diagrama de la arquitectura 09: WordPress con APO. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. La zona usa los servidores de nombres de Cloudflare (configuración completa).
2. Instalas el plugin oficial de Cloudflare en WordPress y activas APO.
3. APO cachea el HTML en la red y lo purga cuando publicas.
4. Protege `/wp-admin` y `wp-login.php` con Access o con rate limiting.

**Familia:** web y contenidos  
**Nivel:** básico  
**Piezas:** DNS, CDN, APO, WAF, Bots, Access, Turnstile  
**Framework recomendado:** no aplica: WordPress sigue en tu hosting  
**Precio orientativo:** de 5 $/mes (Free + APO) a 200 $/mes (Business); · *Enterprise* a medida. El hosting va aparte.  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>

## Cómo funciona

1. El visitante llega a la zona; DDoS, WAF y bots filtran antes de nada.
2. APO busca el HTML de la página en la caché de Cloudflare. Si está, responde sin tocar el hosting.
3. Si no está (primera visita, usuario con sesión, carrito), la petición va al origen y la respuesta se cachea si se puede.
4. Al publicar o editar, el plugin purga la caché de las páginas afectadas.
5. El panel de WordPress queda detrás de Access, así que un bot no puede ni ver el formulario de login.

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| Ya tienes WordPress y quieres que vaya rápido y aguante picos sin cambiar de hosting. | Empiezas de cero: [08 EmDash](../08-cms-emdash/) no tiene servidor que mantener. |
| El hosting se cae con las visitas o con los bots. | Tu sitio es casi todo contenido con sesión (intranet, campus): APO apenas cachea; usa Access y caché de estáticos. |
| Quieres proteger el login sin plugins de seguridad pesados. | La zona no puede usar los servidores de nombres de Cloudflare: APO exige configuración completa. |

## Cómo escala y sus límites

- **Visitas anónimas:** escalan con la caché; el hosting solo ve los fallos de caché y el tráfico con sesión.
- **Tráfico con sesión o comercio:** APO no cachea páginas personalizadas; el cuello de botella vuelve a ser el hosting y su base de datos.
- **Requisitos:** configuración completa de DNS y plugin de Cloudflare para WordPress (3.8.2 o superior en WordPress.com).

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | Medios en el hosting | Pásalos a R2 con un plugin compatible con S3 si el disco o el ancho de banda del hosting son el problema. |
| Base de datos | MySQL del hosting | No hay cambio razonable dentro de esta arquitectura; si quieres salir, migra a [08](../08-cms-emdash/). |
| IA y modelos | Ninguno | Si un plugin llama a modelos externos, pásalo por AI Gateway ([20](../20-inferencia-ai-gateway/)) para ver coste y cachear. |
| Plan | Free + APO | Pro incluye APO y el conjunto completo de reglas gestionadas; Business añade más reglas y SLA. |

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| DDoS | Absorbe picos y ataques antes del hosting | Todos |
| WAF: reglas gestionadas | Reglas específicas de WordPress dentro del conjunto gestionado de Cloudflare | Conjunto completo desde Pro |
| Rate limiting | Limita `wp-login.php` y `xmlrpc.php` | Todos (número de reglas según plan) |
| Bots | Bot Fight Mode o Super Bot Fight Mode contra el *scraping* y los ataques de login | Todos; Bot Management · *Enterprise* |
| Access | `/wp-admin` solo para el equipo | Free hasta 50 usuarios |
| Turnstile | Formularios y comentarios | Todos, sin coste |

## Precio: MVP, crecimiento y escala

<!-- costes:09 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Hosting de WordPress | Fuera de Cloudflare y fuera de la cuenta |
| Plan | Free + APO / Pro (incluye APO) / Business (incluye APO) |

| Escenario | Total al mes |
| --- | --- |
| MVP | **5,00 $** |
| Crecimiento | **20,00 $** |
| Escala | **200,00 $ + a medida** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| APO sobre el plan Free | APO sobre el plan Free | 5,00 $ / zona/mes | 5,00 $ |
| **Total** | | | **5,00 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Plan Pro | Plan Pro, con APO incluido | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **20,00 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Plan Business | Plan Business, con APO incluido | 200,00 $ / zona/mes (anual) | 200,00 $ |
| Bot Management y Enterprise si hay ataques de bots o necesitas SLA contractual | | | a medida |
| **Total** | | | **200,00 $ + a medida** |

El coste del hosting de WordPress no está incluido; con APO suele bajar porque el HTML se sirve desde la caché.

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:09 -->

## Código mínimo

```txt
# Regla de rate limiting (expresión) para el login
(http.request.uri.path eq "/wp-login.php" and http.request.method eq "POST")
# Acción: bloquear 10 minutos a partir de 5 peticiones por minuto y por IP
```

</details>

## Enlaces oficiales

- [Automatic Platform Optimization](https://developers.cloudflare.com/automatic-platform-optimization/)
- [APO para WordPress.com: requisitos y precio](https://developers.cloudflare.com/support/third-party-software/content-management-system-cms/wordpresscom-and-cloudflare/)
- [Reference Architecture: CDN](https://developers.cloudflare.com/reference-architecture/architectures/cdn/)
- [Guía de rate limiting de este repositorio](../../buenas-practicas/seguridad/rate-limiting.md)
