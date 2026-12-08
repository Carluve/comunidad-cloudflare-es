[Inicio](../../README.md) › [Arquitecturas](../README.md) › [Web y contenidos](../README.md#web-y-contenidos) · [← 01](../01-web-estatica-workers-assets/) · [09 →](../09-wordpress-apo/)

# 08. Gestor de contenidos con EmDash

<img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers"> <img src="../../img/iconos/naranja/d1.svg" width="24" height="24" alt="D1" title="D1"> <img src="../../img/iconos/naranja/r2.svg" width="24" height="24" alt="R2" title="R2"> <img src="../../img/iconos/naranja/images.svg" width="24" height="24" alt="Images" title="Images">

> **En una frase:** Un CMS completo (panel, editor, medios y publicación programada) que corre entero en Cloudflare, sin servidor ni PHP que mantener.

![Diagrama de la arquitectura 08: Gestor de contenidos con EmDash. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. EmDash es un CMS de código abierto sobre Astro que se despliega como un Worker.
2. El contenido, los usuarios y los ajustes van en D1; los medios, en R2.
3. Un Cron Trigger publica lo programado; Images redimensiona las fotos.
4. Pon el panel `/_emdash/admin/` detrás de Access y termina el asistente nada más desplegar.

**Familia:** web y contenidos  
**Nivel:** básico  
**Piezas:** Workers, Static Assets, D1, R2, KV, Images, Cron Triggers, Dynamic Workers (opcional)  
**Framework recomendado:** [EmDash](../../guias/frameworks.md#emdash) (sobre [Astro](../../guias/frameworks.md#astro))  
**Precio orientativo:** de 5 $/mes (MVP) a unos 350 $/mes (100 M de peticiones)  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>


## Cómo funciona

1. Creas el sitio con la plantilla de EmDash para Cloudflare y despliegas: Wrangler crea la base D1, el bucket R2 y el espacio KV en el primer despliegue.
2. El Worker renderiza las páginas con Astro; el front y el panel compilados se sirven como Static Assets, que no se cobran.
3. El panel guarda entradas, usuarios y ajustes en D1 y sube los medios a R2; Images los redimensiona al servirlos.
4. Un Cron Trigger llama al `scheduled()` del Worker para publicar lo programado, lanzar tareas de plugins y copias.
5. Opcional: los plugins se ejecutan aislados en Dynamic Workers, sin acceso a variables de entorno ni al sistema de ficheros.
6. Cada sitio trae un servidor MCP para que un agente redacte, edite y programe contenido.

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| Marketing quiere editar sin tocar código y tú no quieres mantener servidores. | Dependes de plugins concretos de WordPress que no tienen equivalente: [09 WordPress con APO](../09-wordpress-apo/). |
| Vienes de WordPress y quieres salir: EmDash importa entradas, páginas y medios. | La web no cambia casi nunca: [01 Web estática](../01-web-estatica-workers-assets/) con el contenido en el repositorio. |
| Quieres que un agente de IA gestione contenido por MCP. | Necesitas un CMS headless para varias apps a la vez: sirve, pero valora exponer la API de EmDash como [02](../02-api-workers-d1/). |

## Cómo escala y sus límites

- **Lectura:** el Worker escala solo. Activa la caché del Worker o reglas de caché para las páginas públicas: las peticiones servidas desde caché de Workers se cobran como peticiones pero no gastan CPU.
- **Contenido:** una base D1 admite hasta **10 GB**; un sitio de contenidos rara vez pasa de unos pocos GB. EmDash activa sesiones de D1 (`session: "auto"`) para leer de réplicas.
- **Medios:** R2 no cobra la salida; lo que crece son el almacenamiento y las transformaciones únicas de Images (5000 incluidas al mes).
- **Cron:** el de la plantilla corre cada minuto. No cuesta aparte del tiempo de CPU de cada ejecución.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | R2 para medios, KV para sesiones | No cambies: es lo que espera EmDash. |
| Base de datos | D1 | Solo si el sitio supera 10 GB de contenido, algo raro; antes, limpia revisiones antiguas. |
| IA y modelos | Ninguno | Añade Workers AI para textos alternativos o resúmenes, o conecta tu asistente por el MCP del sitio. |
| Plugins | Sin aislar | Aíslalos con Dynamic Workers (requiere Workers Paid) si instalas plugins de terceros. |

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| DDoS | Mitigación automática en la zona | Todos |
| WAF: reglas gestionadas | Bloquea ataques conocidos contra formularios y el panel | Free Managed Ruleset en todos; conjunto completo desde Pro |
| Access | El panel `/_emdash/admin/` solo para el equipo | Free hasta 50 usuarios |
| Rate limiting | Limita el login y los formularios | Todos (número de reglas según plan) |
| Turnstile | Formularios de contacto y comentarios | Todos, sin coste |
| Client-side security | Vigila los scripts de terceros que cargan las páginas | Monitor en todos; detección de scripts maliciosos con Client-Side Security Advanced · *Enterprise* |

## Precio: MVP, crecimiento y escala

<!-- costes:08 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Peticiones/mes | 500 000 / 10 M / 100 M |
| CPU media | 5 ms (con la caché del Worker activa, menos) |
| Medios | 5 / 50 / 500 GB en R2; transformaciones de Images 2000 / 20 000 / 200 000 únicas al mes |

| Escenario | Total al mes |
| --- | --- |
| MVP | **5,00 $** |
| Crecimiento | **33,50 $** |
| Escala | **353,45 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 0,5 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 5 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| R2: almacenamiento | 5 GB de medios | dentro de lo incluido (10 GB-mes) | 0,00 $ |
| Images: transformaciones | 2000 transformaciones | dentro de lo incluido (5 000 transformaciones únicas) | 0,00 $ |
| **Total** | | | **5,00 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 10 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 5 ms de CPU por petición | (50 − 30) × 0,02 $ / M ms de CPU | 0,40 $ |
| R2: almacenamiento | 50 GB | (50 − 10) × 0,015 $ / GB-mes | 0,60 $ |
| Images: transformaciones | 20 000 transformaciones | (20 − 5) × 0,50 $ / 1000 transformaciones únicas | 7,50 $ |
| D1: almacenamiento | 2 GB de contenido | dentro de lo incluido (5 GB-mes) | 0,00 $ |
| Plan Pro | Plan Pro | 20,00 $ / zona/mes (anual) | 20,00 $ |
| **Total** | | | **33,50 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 100 M peticiones | (100 − 10) × 0,30 $ / M peticiones | 27,00 $ |
| CPU de Workers | 5 ms de CPU por petición | (500 − 30) × 0,02 $ / M ms de CPU | 9,40 $ |
| R2: almacenamiento | 500 GB | (500 − 10) × 0,015 $ / GB-mes | 7,35 $ |
| R2: lecturas (clase B) | 30 M lecturas de medios | (30 − 10) × 0,36 $ / M operaciones clase B | 7,20 $ |
| Images: transformaciones | 200 000 transformaciones | (200 − 5) × 0,50 $ / 1000 transformaciones únicas | 97,50 $ |
| D1: filas leídas | 5000 M filas leídas | dentro de lo incluido (25 000 M filas leídas) | 0,00 $ |
| D1: almacenamiento | 4 GB | dentro de lo incluido (5 GB-mes) | 0,00 $ |
| Plan Business | Plan Business | 200,00 $ / zona/mes (anual) | 200,00 $ |
| **Total** | | | **353,45 $** |

EmDash necesita Workers Paid si usas plugins aislados (Dynamic Workers).

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:08 -->

## Código mínimo

```js
// astro.config.mjs: EmDash con D1, R2 y plugins aislados
import cloudflare from "@astrojs/cloudflare";
import { defineConfig } from "astro/config";
import emdash from "emdash/astro";
import { d1, r2, sandbox } from "@emdash-cms/cloudflare";

export default defineConfig({
  output: "server",
  adapter: cloudflare(),
  integrations: [
    emdash({
      database: d1({ binding: "DB", session: "auto", coalesce: true }),
      storage: r2({ binding: "MEDIA" }),
      sandboxRunner: sandbox(), // requiere el binding LOADER y Workers Paid
    }),
  ],
});
```

</details>

## Enlaces oficiales

- [EmDash en Workers](https://developers.cloudflare.com/workers/framework-guides/web-apps/emdash/)
- [Astro en Workers](https://developers.cloudflare.com/workers/framework-guides/web-apps/astro/)
- [Dynamic Workers](https://developers.cloudflare.com/dynamic-workers/)
- [Reference Architecture: Fullstack applications](https://developers.cloudflare.com/reference-architecture/diagrams/serverless/fullstack-application/)
