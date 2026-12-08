[Inicio](../../README.md) › [Arquitecturas](../README.md) › [Seguridad y acceso](../README.md#seguridad-y-acceso) · [← 07](../07-panel-interno-access/)

# 21. Application security completa

<img src="../../img/iconos/naranja/ddos-protection.svg" width="24" height="24" alt="DDoS Protection" title="DDoS Protection"> <img src="../../img/iconos/naranja/waf.svg" width="24" height="24" alt="WAF" title="WAF"> <img src="../../img/iconos/naranja/bots.svg" width="24" height="24" alt="Bots" title="Bots"> <img src="../../img/iconos/naranja/api-shield.svg" width="24" height="24" alt="API Shield" title="API Shield">

> **En una frase:** Todas las capas de protección de una aplicación web o API en orden, desde el DDoS hasta los scripts que carga el navegador, y qué activar en cada plan sin tocar tu código.

![Diagrama de la arquitectura 21: Application security completa. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. Pon la aplicación detrás de una zona con proxy y cierra cualquier otro camino al origen.
2. Activa las reglas gestionadas del WAF primero en registro y luego en bloqueo.
3. Rate limiting en login, búsqueda y endpoints caros; Turnstile en formularios.
4. Bots: Bot Fight Mode o Super Bot Fight Mode, y Bot Management si hay negocio en juego.
5. APIs: inventario y validación de esquema con API Shield; navegador: client-side security.

**Familia:** seguridad y acceso  
**Nivel:** intermedio  
**Piezas:** DDoS Protection, WAF (custom rules, Managed Rules, rate limiting), Bots, Turnstile, API Shield, Client-side security, Tunnel o Authenticated Origin Pulls  
**Framework recomendado:** cualquiera: la protección se configura en la zona  
**Precio orientativo:** 0 $ (Free) / 20 $ (Pro) / 200 $ (Business) al mes por zona; Enterprise con Bot Management, Advanced Rate Limiting, API Shield completo y Client-Side Security Advanced, a medida  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>


El orden real de ejecución entre fases está en [Feature interoperability](https://developers.cloudflare.com/waf/feature-interoperability/); este diagrama es una simplificación.

## Cómo funciona

1. **Red.** La mitigación de DDoS está activa en todos los planes, sin configuración ni coste por ataque.
2. **Reglas propias.** Las custom rules bloquean lo que sabes que sobra (países, rutas de administración, métodos) y dejan pasar lo que sabes que es legítimo antes de que actúe nada más.
3. **Rate limiting.** Cuenta peticiones por IP (o por otras características en Enterprise) y frena fuerza bruta y *scraping*.
4. **Reglas gestionadas.** Firmas de Cloudflare y OWASP contra inyecciones, XSS y vulnerabilidades conocidas; se actualizan solas.
5. **Bots.** Desde un interruptor (Bot Fight Mode) hasta una puntuación por petición para tus reglas (Bot Management). Turnstile protege formularios sin CAPTCHA molestos.
6. **APIs.** API Shield descubre endpoints, valida contra tu esquema OpenAPI y verifica JWT o certificados de cliente.
7. **Origen.** Tunnel (sin puertos abiertos) o Authenticated Origin Pulls para que nadie se salte la zona. Con Workers, desactiva `workers.dev` y las URLs de versión públicas.
8. **Navegador.** Client-side security vigila los scripts y conexiones que cargan tus páginas y permite listas blancas con CSP.

## Cuándo usarla y cuándo no

Siempre que algo esté publicado en Internet. Lo que cambia es la profundidad:

| Situación | Mínimo recomendable |
| --- | --- |
| Web de contenidos | Free Managed Ruleset, Bot Fight Mode, Turnstile en formularios |
| Web con login o pagos | Pro: reglas gestionadas completas, Super Bot Fight Mode, rate limiting en login |
| API pública | Pro o Business + API Shield (Endpoint Management) + rate limiting ([06](../06-api-publica-api-shield/)) |
| Negocio con fraude, *scalping* o *credential stuffing* | Enterprise con Bot Management y Advanced Rate Limiting |
| Herramientas internas | No las publiques: Access ([07](../07-panel-interno-access/)) |

## Cómo escala y sus límites

- Las protecciones de la zona no tienen límite de tráfico ni se cobran por petición: escalan con la red.
- Lo que escala con el plan es el número de reglas: custom rules (5 / 20 / 100 / 1000), rate limiting rules (1 / 2 / 5 / 100) y listas (1 / 10 / 10 / 1000), de Free a Enterprise.
- Cada fase tiene acciones y campos distintos según el plan; el detalle está en el [anexo de planes](../../buenas-practicas/anexo-planes.md).
- Los cambios de reglas se propagan en segundos; mantenlas en Terraform ([landing zone](../../landing-zone/07-infraestructura-como-codigo.md)).

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Plan de la zona | Pro | Business si necesitas más reglas, regex o SLA del 100 %; Enterprise si hay fraude o APIs críticas. |
| Bots | Super Bot Fight Mode | Bot Management · *Enterprise* si los bots cuestan dinero (stock, cuentas, precios). |
| Origen | Tunnel | Authenticated Origin Pulls si el origen debe seguir siendo público por otros motivos. |
| Almacenamiento y base de datos | — | No aplica: es configuración de zona. |
| IA y modelos | — | Si tu app expone un modelo, añade la capa de IA: [AI Security for Apps](https://developers.cloudflare.com/reference-architecture/architectures/ai-security-for-apps/) y la arquitectura [20](../20-inferencia-ai-gateway/). |

## Application security

| Capa | Qué hace | Plan |
| --- | --- | --- |
| DDoS | Red y aplicación, siempre activo | Todos |
| Custom rules | Reglas propias en el lenguaje de reglas | Todos; acción *Log* · *Enterprise* |
| Managed Rules | Free Managed Ruleset; Cloudflare Managed y OWASP | Free en todos; completas desde Pro; detección de datos sensibles · *Enterprise* |
| Rate limiting | Por IP; por cabecera, cookie o clave de API | Todos; Advanced Rate Limiting · *Enterprise* |
| Bots | Bot Fight Mode; Super Bot Fight Mode; Bot Management | BFM en Free; SBFM desde Pro; Bot Management · *Enterprise* |
| Turnstile | Sustituto de CAPTCHA en formularios | Todos, sin coste |
| API Shield | Endpoint Management; validación de esquema; JWT Validation | Endpoint Management en todos; JWT Validation · *Enterprise* |
| mTLS | Certificados de cliente con CA de Cloudflare | Todos; CA propia · *Enterprise* |
| Client-side security | Monitor de scripts; conexiones y cookies; detección de maliciosos y reglas CSP | Monitor en todos; conexiones desde Business; Advanced · *Enterprise* |

## Precio: MVP, crecimiento y escala

<!-- costes:21 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Zona | Una aplicación en una zona |
| Capas | DDoS, WAF, reglas gestionadas, rate limiting, bots, Turnstile, API Shield y client-side security |
| Plan | Pro / Business / Enterprise |

| Escenario | Total al mes |
| --- | --- |
| MVP | **20,00 $** |
| Crecimiento | **200,00 $** |
| Escala | **a medida** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Plan Pro | Plan Pro | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **20,00 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Plan Business | Plan Business | 200,00 $ / zona/mes (anual) | 200,00 $ |
| **Total** | | | **200,00 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Plan Enterprise con Bot Management, Advanced Rate Limiting, API Shield completo y Client-Side Security Advanced | | | a medida |
| **Total** | | | **a medida** |

Turnstile y la mitigación de DDoS no tienen coste adicional en ningún plan.

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:21 -->

## Código mínimo

```txt
# Custom rule: el panel de administración solo desde la VPN corporativa o con Access
(http.request.uri.path wildcard "/admin*" and not ip.src in $ips_oficina)
# Acción: Block

# Rate limiting rule: login
(http.request.uri.path eq "/api/login" and http.request.method eq "POST")
# Características: IP · 10 peticiones por minuto · Acción: Block 10 minutos
```

</details>

## Enlaces oficiales

- [Design guide: Securely deliver applications with Cloudflare](https://developers.cloudflare.com/reference-architecture/design-guides/secure-application-delivery/)
- [Design guide: Streamlined WAF deployment across zones and applications](https://developers.cloudflare.com/reference-architecture/design-guides/streamlined-waf-deployment-across-zones-and-applications/)
- [Reference Architecture: Identity-gated edge](https://developers.cloudflare.com/reference-architecture/architectures/identity-gated-edge/)
- [Client-side security: disponibilidad](https://developers.cloudflare.com/client-side-security/)
- [Guías de seguridad de este repositorio](../../buenas-practicas/seguridad/README.md)
