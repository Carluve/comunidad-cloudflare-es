# Comunidad Cloudflare en español

Buenas prácticas, arquitecturas y una *landing zone* para construir sobre Cloudflare, explicadas en español y con diagramas.

> **Aviso importante.** Este es un proyecto **de la comunidad**. Lo mantiene Carlos Luengo, que trabaja en Cloudflare, **a título personal**. **No es documentación oficial de Cloudflare** ni está revisado ni respaldado por Cloudflare. Las recomendaciones son opiniones personales de quienes contribuyen. La fuente oficial y vigente es siempre [developers.cloudflare.com](https://developers.cloudflare.com/). Si algo de aquí contradice la documentación oficial, manda la documentación oficial (y abre un issue para corregirlo).

## Qué es y para quién

22 arquitecturas de referencia con diagrama y precio, guías para decidir y para migrar, y una *landing zone* con Terraform para dejar una organización bien montada. Todo comprobado en la documentación oficial, con fecha y enlace.

Para **developers** que empiezan con Workers o ya tienen algo en producción, para **startups** que tienen que decidir rápido qué piezas usar y cuánto cuestan, y para cualquiera que prefiera leer arquitectura en español.

## Índice

| Sección | Qué encontrarás |
| --- | --- |
| <img src="img/iconos/naranja/workers.svg" width="24" height="24" alt="" align="absmiddle"> [Arquitecturas de referencia](arquitecturas/README.md) | 22 casos de uso con diagrama, funcionamiento, escala, decisiones, seguridad y precio de MVP a escala |
| <img src="img/iconos/naranja/cache.svg" width="24" height="24" alt="" align="absmiddle"> [Web y contenidos](arquitecturas/README.md#web-y-contenidos) | Web estática, EmDash, WordPress con APO, tienda headless, [landing pages y CMS](guias/landing-y-cms.md) |
| <img src="img/iconos/naranja/api-shield.svg" width="24" height="24" alt="" align="absmiddle"> [APIs y backend](arquitecturas/README.md#apis-y-backend) | API con D1, API pública, webhooks, cron, [gateway con service bindings](arquitecturas/22-gateway-api-service-bindings/) |
| <img src="img/iconos/naranja/cloudflare-for-platforms.svg" width="24" height="24" alt="" align="absmiddle"> [SaaS](arquitecturas/README.md#saas) | Multiinquilino, dominios de cliente, Workers for Platforms, app móvil |
| <img src="img/iconos/naranja/r2.svg" width="24" height="24" alt="" align="absmiddle"> [Datos y almacenamiento](arquitecturas/README.md#datos-y-almacenamiento) | Subidas, imágenes y vídeo, analítica; [cómo elegir base de datos](guias/elegir-almacenamiento-y-base-de-datos.md) |
| <img src="img/iconos/naranja/durable-objects.svg" width="24" height="24" alt="" align="absmiddle"> [Tiempo real](arquitecturas/README.md#tiempo-real) | Chat y colaboración con Durable Objects |
| <img src="img/iconos/naranja/workers-ai.svg" width="24" height="24" alt="" align="absmiddle"> [IA](arquitecturas/README.md#ia) | RAG, agentes, AI Gateway; [cómo elegir modelos](guias/elegir-modelos-de-ia.md) |
| <img src="img/iconos/naranja/access.svg" width="24" height="24" alt="" align="absmiddle"> [Seguridad y acceso](arquitecturas/README.md#seguridad-y-acceso) | Panel interno con Access, application security completa, [Access y Tunnel paso a paso](guias/access-y-tunnel-paso-a-paso.md) |
| <img src="img/iconos/naranja/containers.svg" width="24" height="24" alt="" align="absmiddle"> [Containers y Kubernetes](guias/containers-y-kubernetes.md) | Cuándo usar Containers frente a Workers y cómo conectar un clúster existente |
| <img src="img/iconos/naranja/g-code-xml.svg" width="24" height="24" alt="" align="absmiddle"> [Frameworks](guias/frameworks.md) | Astro, Next.js, React Router, Hono, Agents SDK, Workflows… |
| <img src="img/iconos/naranja/g-server.svg" width="24" height="24" alt="" align="absmiddle"> [Guías de migración](guias/migraciones/) | Pages, otro hosting, buckets, bases de datos, CDN y WAF, VPN |
| <img src="img/iconos/naranja/security.svg" width="24" height="24" alt="" align="absmiddle"> [Landing zone](landing-zone/) | Cuentas, permisos, auditoría, Zero Trust y [Terraform mínimo](guias/terraform-minimo.md) |
| <img src="img/iconos/naranja/g-users.svg" width="24" height="24" alt="" align="absmiddle"> [Empezar con Cloudflare](guias/empezar.md) | Lo que hay que saber el primer día: workers.dev, dominios, cuentas, roles, túneles |

Iconos de producto © Cloudflare, Inc., de [cloudflare/cloudflare-docs](https://github.com/cloudflare/cloudflare-docs), CC BY 4.0 · iconos genéricos de [Lucide](https://lucide.dev) (ISC). Qué es cada producto: [fichas de servicio](guias/servicios.md).

## Por dónde empezar

| Si… | Empieza por | Y después |
| --- | --- | --- |
| **Es mi primer día** | [Empezar con Cloudflare](guias/empezar.md) | [Landing zone](landing-zone/) |
| **Tengo una web** | [01 Web estática](arquitecturas/01-web-estatica-workers-assets/) | [Checklist de producción](buenas-practicas/worker-en-produccion.md) y [seguridad](buenas-practicas/seguridad/README.md) |
| **Tengo una API** | [02 API con D1](arquitecturas/02-api-workers-d1/) o [06 API pública](arquitecturas/06-api-publica-api-shield/) | [APIs en Workers](buenas-practicas/apis.md) y [rate limiting](buenas-practicas/seguridad/rate-limiting.md) |
| **Construyo un SaaS** | [13 SaaS multiinquilino](arquitecturas/13-saas-multiinquilino/) | [Plataforma SaaS](guias/plataforma-saas.md) y [14 dominios de cliente](arquitecturas/14-cloudflare-for-saas/) |
| **Añado IA** | [19 RAG](arquitecturas/19-rag-ai-search/), [04 agente](arquitecturas/04-agente-ia-agents-sdk/) o [20 AI Gateway](arquitecturas/20-inferencia-ai-gateway/) | [Cómo elegir modelos](guias/elegir-modelos-de-ia.md) |
| **Monto una empresa** | [Landing zone](landing-zone/) | [Checklist de arranque](landing-zone/08-checklist-arranque.md) |
| **Quiero ver todo** | [Catálogo de 22 arquitecturas](arquitecturas/README.md) | [Qué aporta Cloudflare, por familia](guias/propuesta-de-valor.md) |

¿Te suena raro algún término (zona, proxy naranja, binding, WAF, Access…)? Está explicado en llano en **[Conceptos](CONCEPTOS.md)**.

Precios y límites con fecha y fuente oficial. Solo marcamos lo que es exclusivo de *Enterprise*; el resto de planes va en los [anexos](buenas-practicas/anexo-planes.md).

## Contribuir

Las contribuciones son bienvenidas: correcciones de precios o enlaces, arquitecturas nuevas, guías «cómo hacer». Lee [CONTRIBUTING.md](CONTRIBUTING.md) y usa las [plantillas de issue](.github/ISSUE_TEMPLATE/). Quien participa acepta el [Código de conducta](CODE_OF_CONDUCT.md).

## Licencias

- **Documentos** (texto, tablas y diagramas): [CC BY 4.0](LICENSE-DOCS.md).
- **Código** (fragmentos, configuraciones, Terraform y herramientas): [MIT](LICENSE).
- **Iconos:** iconos de producto © Cloudflare, Inc., de [cloudflare/cloudflare-docs](https://github.com/cloudflare/cloudflare-docs), CC BY 4.0; iconos genéricos de [Lucide](https://lucide.dev), ISC.
- **Capturas del panel** (`img/capturas/dash-*.png`): © Cloudflare, Inc., usadas con fines ilustrativos y fuera de la licencia CC BY; las de la documentación (`doc-*.png`), CC BY 4.0 con atribución. En todas se ha tapado el logotipo.

No se usa el logotipo corporativo de Cloudflare.

Proyecto de la comunidad, no oficial ni respaldado por Cloudflare, Inc.

<details>
<summary><strong>Más</strong>: mapa de carpetas, arquitecturas, cifras, licencias y fuentes</summary>

## Cómo navegarlo

| Carpeta | Qué hay | Empieza por |
| --- | --- | --- |
| [`CONCEPTOS.md`](CONCEPTOS.md) | Glosario: cada término en una frase, con una analogía y enlaces | [Cuenta frente a zona](CONCEPTOS.md#cuenta-frente-a-zona) |
| [`landing-zone/`](landing-zone/) | La configuración de arranque de una cuenta de Cloudflare: identidad, auditoría, línea base por zona, Zero Trust, plataforma e IaC | [Checklist de arranque](landing-zone/08-checklist-arranque.md) |
| [`buenas-practicas/`](buenas-practicas/) | Workers, seguridad, observabilidad, costes y límites | [Lo que tiene que tener un Worker en producción](buenas-practicas/worker-en-produccion.md) |
| [`buenas-practicas/workers.md`](buenas-practicas/workers.md) y [`apis.md`](buenas-practicas/apis.md) | Configuración inicial, CI/CD, Worker a Worker, APIs | [Antipatrones](buenas-practicas/antipatrones.md) |
| [`buenas-practicas/seguridad/`](buenas-practicas/seguridad/) | Guías «cómo hacer» paso a paso | [Activar las WAF Managed Rules](buenas-practicas/seguridad/activar-managed-rules.md) |
| [`arquitecturas/`](arquitecturas/) | 22 casos de uso en siete familias: diagrama, funcionamiento, escala, decisiones, application security y precio en tres escenarios | [Catálogo](arquitecturas/README.md) |
| [`guias/`](guias/) | Guías transversales: empezar, servicios, frameworks, almacenamiento y base de datos, modelos de IA, application security, plataforma SaaS, Containers, Access y Tunnel, Terraform mínimo, migraciones y propuesta de valor | [Índice de guías](guias/README.md) |
| [`img/iconos/`](img/iconos/) | Iconos de producto (CC BY 4.0) y genéricos (ISC) | [Iconos](FUENTES.md#iconos) |
| [`herramientas/`](herramientas/) | Calculadora de costes y generador de diagramas | [`costes.py`](herramientas/costes.py), [`diagramas.py`](herramientas/diagramas.py) |
| [`plantillas/`](plantillas/) | Plantillas para proponer una arquitectura o una guía | [Plantilla de arquitectura](plantillas/arquitectura.md) |
| [`diagramas/`](diagramas/) | Convenciones de los diagramas y mapa general | [Convenciones](diagramas/README.md) |

Recorrido recomendado si es tu primera vez:

1. Si vas a montar o a ordenar una cuenta, empieza por la [Landing Zone de Cloudflare](landing-zone/) y su [checklist de arranque](landing-zone/08-checklist-arranque.md).
2. Lee [Lo que tiene que tener un Worker en producción](buenas-practicas/worker-en-produccion.md).
3. Elige la arquitectura que más se parece a lo que quieres construir en el [índice](arquitecturas/README.md).
4. Antes de lanzar, repasa [costes](buenas-practicas/costes.md), [límites](buenas-practicas/limites.md) y la [seguridad](buenas-practicas/seguridad/README.md).

## Arquitecturas de referencia

22 casos de uso en siete familias. El [catálogo](arquitecturas/README.md) tiene la tabla completa con el precio de cada uno en MVP, crecimiento y escala.

| Familia | Arquitecturas |
| --- | --- |
| Web y contenidos | [01 Web estática](arquitecturas/01-web-estatica-workers-assets/), [08 EmDash](arquitecturas/08-cms-emdash/), [09 WordPress con APO](arquitecturas/09-wordpress-apo/), [10 Tienda headless](arquitecturas/10-ecommerce-headless/) |
| APIs y backend | [02 API REST con D1](arquitecturas/02-api-workers-d1/), [06 API pública](arquitecturas/06-api-publica-api-shield/), [11 Webhooks y colas](arquitecturas/11-webhooks-colas/), [12 Cron y trabajos largos](arquitecturas/12-cron-jobs-workflows/), [22 Gateway con service bindings](arquitecturas/22-gateway-api-service-bindings/) |
| SaaS | [13 Multiinquilino](arquitecturas/13-saas-multiinquilino/), [14 Cloudflare for SaaS](arquitecturas/14-cloudflare-for-saas/), [15 Workers for Platforms](arquitecturas/15-workers-for-platforms/), [16 App móvil](arquitecturas/16-backend-app-movil/) |
| Datos y almacenamiento | [05 Subida de ficheros](arquitecturas/05-subida-ficheros-r2-queues/), [17 Imágenes y vídeo](arquitecturas/17-imagenes-video/), [18 Analítica y logs](arquitecturas/18-analitica-logs/) |
| Tiempo real | [03 Chat y colaboración](arquitecturas/03-sala-tiempo-real-durable-objects/) |
| IA | [19 RAG con AI Search](arquitecturas/19-rag-ai-search/), [04 Agente](arquitecturas/04-agente-ia-agents-sdk/), [20 Inferencia y AI Gateway](arquitecturas/20-inferencia-ai-gateway/) |
| Seguridad y acceso | [07 Panel interno con Access](arquitecturas/07-panel-interno-access/), [21 Application security completa](arquitecturas/21-application-security-completa/) |

## Cifras, precios y fechas

- Los precios y límites de cada página llevan **fecha de comprobación** y enlace a la página oficial de la que salen. Los precios cambian: compruébalos siempre antes de decidir.
- Los costes son **orientativos**, en dólares estadounidenses, sin impuestos y sin descuentos ni créditos.
- En el cuerpo de las guías solo se marca lo que es **exclusivo de Enterprise**. La comparativa completa por planes va en el [anexo de planes](buenas-practicas/anexo-planes.md), al final.

## Licencias en detalle

Este repositorio usa dos licencias:

- **Documentación** (todo el texto, diagramas y tablas): [Creative Commons Atribución 4.0 Internacional (CC BY 4.0)](LICENSE-DOCS.md). Puedes copiarla, adaptarla y usarla, también con fines comerciales, citando la fuente.
- **Código** (fragmentos de código, configuraciones y ejemplos): [MIT](LICENSE).

Los iconos de producto son © Cloudflare, Inc., de [cloudflare/cloudflare-docs](https://github.com/cloudflare/cloudflare-docs), con licencia CC BY 4.0, y se usan solo para identificar cada producto; los genéricos son de [Lucide](https://lucide.dev) (ISC). Las capturas del panel son © Cloudflare, Inc. y se usan con fines ilustrativos, fuera de la licencia CC BY ([detalle](LICENSE-DOCS.md#qué-no-cubre)). El proyecto no usa el logotipo corporativo de Cloudflare: en las capturas está tapado. Las marcas no están cubiertas por estas licencias ([detalle](FUENTES.md#marcas-y-logotipos)). Cloudflare, Cloudflare Workers y los demás nombres de productos de Cloudflare son marcas comerciales o marcas registradas de Cloudflare, Inc. en Estados Unidos y otras jurisdicciones. Este es un proyecto de la comunidad, no patrocinado ni respaldado por Cloudflare, Inc.

## Fuentes y agradecimientos

- Documentación oficial: [developers.cloudflare.com](https://developers.cloudflare.com/) y [Reference Architecture](https://developers.cloudflare.com/reference-architecture/).
- Publicaciones de Carlos Luengo en [carlosluengo.com](https://carlosluengo.com/blog/). Todo el contenido está redactado para este repositorio y apoyado en documentación pública. Ver [FUENTES.md](FUENTES.md).

</details>
