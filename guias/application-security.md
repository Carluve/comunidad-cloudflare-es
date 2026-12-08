# Application security de punta a punta

> **En una frase:** Qué capa de protección le toca a cada arquitectura, en qué orden activarlas y qué es exclusivo de Enterprise.

```mermaid
flowchart LR
    A["1. Cerrar el origen"] --> B["2. Reglas gestionadas"]
    B --> C["3. Rate limiting"]
    C --> D["4. Bots y Turnstile"]
    D --> E["5. API Shield"]
    E --> F["6. Client-side security"]
    F --> G["7. IA: Firewall for AI y AI Gateway"]
```

**Lo esencial**

1. Que no haya forma de llegar a la aplicación sin pasar por la zona.
2. Reglas gestionadas en registro una semana, luego en bloqueo.
3. Rate limiting en login, registro, búsqueda y endpoints caros.
4. Turnstile en formularios; bots según lo que te cuesten.
5. APIs con inventario y esquema; navegador con monitor de scripts; IA con sus propias capas.

Comprobado en la documentación oficial el **08-12-2026**. Solo marcamos lo que es exclusivo de *Enterprise*; la comparativa completa está en el [anexo de planes](../buenas-practicas/anexo-planes.md).

<details>
<summary><strong>Detalle</strong>: matriz por arquitectura, orden de activación y lo que es Enterprise</summary>

## Matriz por arquitectura

✓ = recomendado; ○ = si aplica; — = no aplica.

| # | Arquitectura | Reglas gestionadas | Rate limiting | Bots | Turnstile | API Shield | Client-side | Access | Capa de IA |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | Web estática | ○ | — | ✓ | ○ | — | ✓ | — | — |
| 02 | API REST | ✓ | ✓ | ○ | — | ✓ | — | — | — |
| 03 | Tiempo real | ✓ | ✓ | ○ | ✓ | — | — | — | — |
| 04 | Agente de IA | ✓ | ✓ | ✓ | ✓ | — | — | — | ✓ |
| 05 | Subida de ficheros | ✓ | ✓ | ○ | ○ | — | — | — | — |
| 06 | API pública | ✓ | ✓ | ○ | — | ✓ | — | — | — |
| 07 | Panel interno | ○ | — | — | — | — | — | ✓ | — |
| 08 | EmDash | ✓ | ✓ | ✓ | ✓ | — | ✓ | ✓ | — |
| 09 | WordPress | ✓ | ✓ | ✓ | ✓ | — | ✓ | ✓ | — |
| 10 | Tienda | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | — | — |
| 11 | Webhooks | ○ | ✓ | — | — | ○ | — | — | — |
| 12 | Cron y jobs | — | — | — | — | — | — | ○ | — |
| 13 | SaaS multiinquilino | ✓ | ✓ | ✓ | ✓ | ○ | ✓ | ✓ | ○ |
| 14 | Cloudflare for SaaS | ✓ | ✓ | ✓ | — | — | — | — | — |
| 15 | Workers for Platforms | ✓ | ✓ | ○ | — | — | — | — | ○ |
| 16 | App móvil | ✓ | ✓ | ○ | — | ✓ | — | — | — |
| 17 | Imágenes y vídeo | ✓ | ✓ | ✓ | — | — | — | — | — |
| 18 | Analítica | — | ✓ | — | — | — | — | — | — |
| 19 | RAG | ✓ | ✓ | ✓ | ✓ | — | — | ○ | ✓ |
| 20 | AI Gateway | — | ✓ | — | — | — | — | — | ✓ |
| 21 | Todo | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ○ | ○ |

## Orden de activación

1. **Cerrar el origen.** Con Workers: dominio propio, `workers_dev: false` y sin URLs de versión públicas. Con servidor: Tunnel o Authenticated Origin Pulls. Ver [checklist de producción](../buenas-practicas/worker-en-produccion.md).
2. **Reglas gestionadas.** Free Managed Ruleset en todos; Cloudflare Managed y OWASP desde Pro. Primero en registro para ver falsos positivos. Ver [guía](../buenas-practicas/seguridad/activar-managed-rules.md).
3. **Rate limiting.** Por IP en la zona y por usuario o clave con el binding de Workers. Ver [guía](../buenas-practicas/seguridad/rate-limiting.md).
4. **Bots y Turnstile.** Bot Fight Mode o Super Bot Fight Mode, exceptuando APIs y apps; Turnstile con validación en el servidor. Ver [bots](../buenas-practicas/seguridad/bot-fight-mode.md) y [Turnstile](../buenas-practicas/seguridad/turnstile-formulario.md).
5. **API Shield.** Endpoint Management y validación de esquema; mTLS para máquinas y dispositivos. Ver [06](../arquitecturas/06-api-publica-api-shield/).
6. **Client-side security.** Activa el monitor de scripts; desde Business, conexiones y cookies.
7. **IA.** Firewall for AI en la zona si expones un chat; Guardrails, DLP y límites de gasto en AI Gateway.

## Lo que es Enterprise

- Bot Management (puntuación por petición, huellas JA3/JA4, detecciones de robo de cuentas).
- Advanced Rate Limiting (contar por cabecera, cookie, clave de API o cuerpo).
- API Shield completo: JWT Validation y otras funciones del complemento.
- Client-Side Security Advanced (detección de scripts maliciosos y reglas de contenido).
- Acción *Log* en custom rules y detección de datos sensibles en Managed Rules.
- mTLS con CA propia; reglas WAF por cliente en Cloudflare for SaaS.

Fuentes: [Managed Rules](https://developers.cloudflare.com/waf/managed-rules/), [rate limiting](https://developers.cloudflare.com/waf/rate-limiting-rules/), [planes de bots](https://developers.cloudflare.com/bots/plans/), [API Shield](https://developers.cloudflare.com/api-shield/), [mTLS](https://developers.cloudflare.com/api-shield/security/mtls/), [client-side security](https://developers.cloudflare.com/client-side-security/), [Cloudflare for SaaS: planes](https://developers.cloudflare.com/cloudflare-for-platforms/cloudflare-for-saas/plans/) y [AI Security for Apps](https://developers.cloudflare.com/reference-architecture/architectures/ai-security-for-apps/).

</details>
