# Anexo: disponibilidad por plan

En el cuerpo de las guías solo marcamos lo que es **exclusivo de Enterprise**. Aquí va la comparativa completa de lo que se cita en el repositorio, por plan de la zona.

Comprobado en la documentación oficial el **07-12-2026** (WAF y Workers) y el **08-12-2026** (bots, Turnstile, Access y API Shield). La disponibilidad cambia: comprueba siempre el enlace.

## Precio de los planes de zona

| Plan | Precio |
| --- | --- |
| Free | 0 $ |
| Pro | 20 $/mes con pago anual o 25 $/mes con pago mensual |
| Business | 200 $/mes con pago anual o 250 $/mes con pago mensual |
| Enterprise («Contract») | A medida, facturación anual |

Es el precio por **zona** (por dominio). Los planes de Workers y de Zero Trust se pagan aparte. Fuente: [Network & CDN pricing](https://www.cloudflare.com/plans/), consultada el 08-12-2026.

## WAF

| Función | Free | Pro | Business | Enterprise |
| --- | --- | --- | --- | --- |
| Free Managed Ruleset | Sí (activo por defecto) | Sí | Sí | Sí |
| Cloudflare Managed Ruleset | No | Sí | Sí | Sí |
| OWASP Core Ruleset | No | Sí | Sí | Sí |
| Sensitive Data Detection | No | No | No | Sí |
| Payload logging | No | No | No | Sí |
| Attack score | No | No | Sí (un campo) | Sí |
| Leaked credentials detection | Sí (un campo) | Sí | Sí | Sí |
| Custom rules (número) | 5 | 20 | 100 | 1000 |
| Acción *Log* en custom rules | No | No | No | Sí |
| Rate limiting rules (número) | 1 | 2 | 5 | 100* |
| Periodo de conteo de rate limiting | 10 s | hasta 1 min | hasta 10 min | hasta 65 535 s |
| Advanced Rate Limiting | No | No | No | Complemento de pago |
| Custom lists | 1 | 10 | 10 | 1000 |

\* En Enterprise, el rate limiting requiere tener seguridad de aplicaciones en el contrato; el número de reglas depende del contrato.

Fuentes: [WAF](https://developers.cloudflare.com/waf/), [Managed Rules](https://developers.cloudflare.com/waf/managed-rules/), [Custom rules](https://developers.cloudflare.com/waf/custom-rules/), [Rate limiting rules](https://developers.cloudflare.com/waf/rate-limiting-rules/), [Lists](https://developers.cloudflare.com/waf/tools/lists/).

## Workers (planes de la plataforma de desarrollo)

Workers tiene sus propios planes (Workers Free y Workers Paid), independientes del plan de la zona. Ver [límites](limites.md) y [costes](costes.md).

## Bots

| Función | Free | Pro | Business | Enterprise |
| --- | --- | --- | --- | --- |
| Bot Fight Mode | Sí | Ver nota | Ver nota | Ver nota |
| Super Bot Fight Mode | No | Sí | Sí (con *Likely automated*) | Sí, sin el complemento de Bot Management |
| Excepciones (custom rule *Skip*) | No con BFM | Sí | Sí | Sí |
| Bot Management (puntuación 1-99) | No | No | No | Complemento |

Nota: unas páginas oficiales presentan BFM como la opción de Free y otras como disponible en todos los planes. Detalle en la [guía de Bot Fight Mode](seguridad/bot-fight-mode.md#anexo-disponibilidad-por-plan). Fuentes: [Bot Fight Mode](https://developers.cloudflare.com/bots/get-started/bot-fight-mode/), [Super Bot Fight Mode](https://developers.cloudflare.com/bots/get-started/super-bot-fight-mode/), [planes de bots](https://developers.cloudflare.com/bots/plans/). Comprobado el 08-12-2026.

## Turnstile (planes propios)

| Función | Free | Enterprise |
| --- | --- | --- |
| Desafíos | Ilimitados | Ilimitados |
| Widgets | Hasta 20 | Ilimitados |
| Hostnames por widget | 10 | Hasta 200 |
| Ephemeral IDs, *Offlabel*, *Any hostname* | No | Sí |
| Analítica | 7 días | 30 días |

Fuente: [Turnstile: planes](https://developers.cloudflare.com/turnstile/plans/) (01-12-2026). Comprobado el 08-12-2026.

## Cloudflare Access (planes de Cloudflare One)

Access tiene planes propios, independientes del plan de la zona.

| | Free | Pay-as-you-go | Contract |
| --- | --- | --- | --- |
| Precio | 0 $ | 7 $ por usuario y mes | Por contrato (anual, por usuario) |
| Usuarios | Hasta 50 | Sin límite | Sin límite |
| Retención de registros | Hasta 24 h | Hasta 30 días | Hasta 6 meses + Logpush |

Una plaza se ocupa cuando una persona se autentica en tu organización de Zero Trust; los *service tokens* **no** ocupan plaza. Fuentes: [planes de SASE / Zero Trust](https://www.cloudflare.com/plans/zero-trust-services/) y [gestión de plazas](https://developers.cloudflare.com/cloudflare-one/team-and-resources/users/seat-management/), consultadas el 08-12-2026. Detalle en la [guía de Access](seguridad/access-panel-admin.md#anexo-disponibilidad-por-plan).

## API Shield

Regla general de la documentación: salvo que la página de la función diga otra cosa, las funciones de API Shield requieren el complemento de pago de API Shield sobre Enterprise.

| Función | Free | Pro | Business | Enterprise sin API Shield | Enterprise con API Shield |
| --- | --- | --- | --- | --- | --- |
| Endpoint Management (operaciones guardadas) | 100 | 250 | 500 | 3000 | 10 000 |
| Schema Validation: esquemas activos | 5 | 5 | 10 | 10 | 10 |
| Schema Validation: tamaño total | 200 KiB | 500 KiB | 2 MiB | 5 MiB | 10+ MiB |
| Acción de Schema Validation | Solo Block | Solo Block | Solo Block | Log o Block | Log o Block |
| mTLS con CA gestionada por Cloudflare | Sí | Sí | Sí | Sí | Sí |
| mTLS con CA propia (hasta 5) | No | No | No | Sí | Sí |
| API Discovery, JWT Validation, Sequence, abuso volumétrico | No | No | No | No | Sí (regla general) |

Fuentes: [API Shield: planes](https://developers.cloudflare.com/api-shield/plans/) (11-11-2026), [Endpoint Management](https://developers.cloudflare.com/api-shield/management-and-monitoring/endpoint-management/) («Available on all plans»), [mTLS](https://developers.cloudflare.com/api-shield/security/mtls/) (06-05-2026). Para API Discovery, JWT Validation y Sequence aplicamos la regla general; no lo hemos visto confirmado función a función. Comprobado el 08-12-2026.
