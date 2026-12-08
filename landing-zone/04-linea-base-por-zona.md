# 04. Línea base por zona

> **En una frase:** La configuración mínima que todo dominio debería tener antes de recibir tráfico real.

```mermaid
flowchart LR
    V["Visitante"] --> D["DNS con DNSSEC"]
    D --> T["HTTPS con TLS 1.2 o más"]
    T --> S["WAF, rate limiting y bots"]
    S --> O["Origen protegido o Worker"]
```

**Qué es y para qué sirve.** Cada [zona](../CONCEPTOS.md#zona) (dominio) tiene ajustes que conviene fijar antes de recibir tráfico: el modo [SSL](../CONCEPTOS.md#ssl-flexible-full-y-full-strict), el [proxy naranja](../CONCEPTOS.md#proxy-naranja) en los registros, el [WAF](../CONCEPTOS.md#waf) y los bots. Es la lista mínima que aplicamos a todos los dominios por igual.

**Lo esencial**

1. DNS con proxy activado y DNSSEC.
2. Cifrado Full (strict), TLS mínimo 1.2 y siempre HTTPS.
3. WAF primero en modo registro y luego en bloqueo; rate limiting en el login.
4. Que el origen solo acepte tráfico de Cloudflare (por ejemplo, con Tunnel).
5. HSTS al final, cuando todo lleve semanas estable.

Fase: **día 1**. Comprobado en la documentación oficial el **08-12-2026**. Disponibilidad por plan en el [anexo](anexo-planes.md). La versión en Terraform de lo esencial está en [`terraform/`](terraform/).

<details>
<summary><strong>Detalle</strong>: cómo hacerlo, cuándo no aplica y cómo comprobarlo</summary>

**Qué consigues:** que cada dominio que entra en Cloudflare nazca con la misma protección mínima: DNS firmado, TLS de extremo a extremo, WAF, límites de peticiones, bots y el origen escondido.

## Resumen

| Área | Ajuste | Valor recomendado | Cuidado con |
| --- | --- | --- | --- |
| DNS | DNSSEC | Activado, con el registro DS en el registrador | Migraciones de DNS: desactívalo antes y reactívalo después |
| DNS | CAA | Solo si tienes certificados de otra CA | Bloquear sin querer la emisión de Cloudflare |
| DNS | Proxy | Activado (nube naranja) en todo lo que sea HTTP | Registros sin proxy que apuntan al mismo origen |
| DNS | Registros huérfanos | Revisión trimestral | Subdominios que apuntan a servicios dados de baja |
| SSL/TLS | Modo de cifrado | **Full (strict)** | Certificado válido en el origen |
| SSL/TLS | TLS mínimo | **1.2** | Clientes muy antiguos |
| SSL/TLS | Always Use HTTPS | Activado | Bucles de redirección con el origen |
| SSL/TLS | HSTS | Solo cuando todo lo anterior funcione | Es irreversible durante el `max-age` |
| Origen | Tunnel, o AOP con certificado propio | Uno de los dos | Que el origen siga aceptando conexiones directas |
| Seguridad | WAF Managed Rules | *Log* una semana, luego acción por defecto | Falsos positivos en tus formularios y APIs |
| Seguridad | Rate limiting | Una regla en el login | El límite de reglas de tu plan |
| Seguridad | Bots | BFM (Free) o SBFM (Pro y Business) | APIs y apps móviles |
| Seguridad | Under Attack | Apagado; solo durante un ataque | Rompe el tráfico de API |
| Seguridad | Client-side security | Monitor de scripts activado | — |
| Rendimiento | Tiered Cache | Smart Tiered Cache activado | — |

## DNS

### DNSSEC

Firma tus respuestas DNS para que nadie las suplante en el camino ([DNSSEC](https://developers.cloudflare.com/dns/dnssec/)).

1. **DNS** › **Settings** › **Enable DNSSEC**.
2. Copia el registro **DS** en tu registrador. Si no ofrece el algoritmo 13, puede aparecer como *ECDSA Curve P-256 with SHA-256*.
3. Si tu registrador soporta CDS/CDNSKEY (RFC 8078), actualiza el DS solo. Con Cloudflare Registrar, el DS se publica solo en uno o dos días.

**Cuidado al migrar:** activa DNSSEC solo cuando la resolución por Cloudflare funcione y los cambios de servidores de nombres se hayan propagado, al menos un TTL completo del DS después ([guía de buenas prácticas de DNS](https://developers.cloudflare.com/learning-paths/dns-best-practices/concepts/phase-4/)). Para desactivarlo, quita primero el DS en el registrador y mantén la firma en Cloudflare hasta que caduque el TTL del DS.

### CAA

Un registro CAA dice qué autoridades de certificación pueden emitir certificados para tu dominio ([CAA](https://developers.cloudflare.com/ssl/edge-certificates/caa-records/)).

- Si usas DNS de Cloudflare y Universal SSL, **Cloudflare añade solo los CAA que necesita** en cuanto creas cualquier CAA. No aparecen en el panel, pero sí con `dig example.com caa +short`.
- Crea CAA si **subes tus propios certificados** de otra CA, o para limitar quién puede emitir en tu organización.
- En organizaciones grandes, incluye todas las CA que se usen: un CAA restrictivo puede bloquear sin querer la emisión de otro equipo.
- Los CAA se heredan y siguen las cadenas CNAME: revisa también los del dominio padre y los de los destinos CNAME.

### Proxy activado

- Todo lo que sea HTTP(S) con **proxy** (nube naranja). Sin proxy no hay WAF, caché, DDoS de capa 7 ni TLS de Cloudflare.
- Un registro **sin proxy** que apunta al mismo servidor que uno con proxy publica la IP de tu origen. Es el error más común: un `ftp`, un `mail` o un `direct` que alguien dejó «para probar».

### Registros huérfanos (opinión)

Un CNAME que apunta a un servicio que ya diste de baja (un bucket, una app en otra nube) permite que otra persona reclame ese destino y sirva contenido en tu subdominio. Revísalos cada trimestre: exporta la zona, comprueba que cada destino sigue siendo tuyo y borra lo que no.

## SSL/TLS

### Modo de cifrado: Full (strict)

**Full (strict)** cifra los dos tramos (visitante-Cloudflare y Cloudflare-origen) y **valida** el certificado del origen: sin caducar, de una CA pública o de la [Origin CA de Cloudflare](https://developers.cloudflare.com/ssl/origin-configuration/origin-ca/) (gratuita) y con el nombre correcto ([Full (strict)](https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/full-strict/), página del 09-07-2026).

- **Flexible** deja el tramo al origen sin cifrar y provoca bucles de redirección si el origen fuerza HTTPS. Evítalo.
- El modo **Automatic SSL/TLS** (por defecto) nunca baja a un modo menos seguro: si el certificado del origen caduca, no pasa de Full (strict) a Full. Tú tienes que mantenerlo válido ([modos](https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/)).
- Strict (SSL-Only Origin Pull) · *Enterprise*: conecta siempre por HTTPS al origen aunque el visitante venga por HTTP.

![Panel de Cloudflare, SSL/TLS, Overview: modo de cifrado actual Full, con el modo automático desactivado](../img/capturas/dash-ssl-tls.png)

*SSL/TLS › Overview de una zona (08-12-2026). Mira la etiqueta **Current encryption mode: Full**: aquí **no** es Full (strict). Con Full, Cloudflare cifra hacia el origen pero **no comprueba** su certificado, así que un certificado caducado o autofirmado pasa sin aviso. Además pone «Automatic mode disabled». Lo que recomendamos es **Configure › Full (strict)**, después de tener en el origen un certificado válido (por ejemplo, de la Origin CA). El logotipo del diagrama está tapado.*

### TLS mínimo 1.2

El valor por defecto de Cloudflare es **TLS 1.0** ([protocolos](https://developers.cloudflare.com/ssl/reference/protocols/)). TLS 1.0 y 1.1 tienen vulnerabilidades conocidas; PCI exige 1.2. Sube el mínimo a **1.2** en **SSL/TLS** › **Edge Certificates** › **Minimum TLS Version**, y deja **TLS 1.3** activado. El mínimo por hostname requiere Advanced Certificate Manager.

### Always Use HTTPS

Redirige todas las peticiones HTTP a HTTPS en todos los subdominios. **Quita las redirecciones del origen** para no provocar bucles ([Always Use HTTPS](https://developers.cloudflare.com/ssl/edge-certificates/additional-options/always-use-https/)). Si solo parte de tu sitio soporta HTTPS, usa una redirección por ruta en su lugar.

### HSTS, con cuidado

HSTS hace que el navegador solo use HTTPS con tu dominio. Es una buena protección y **una trampa si te equivocas**: si después quitas HTTPS, el sitio queda inaccesible para quien lo visitó hasta que caduque el `max-age` ([HSTS](https://developers.cloudflare.com/ssl/edge-certificates/additional-options/http-strict-transport-security/), página del 15-10-2026).

Orden recomendado:

1. Activa HSTS solo cuando Full (strict) y Always Use HTTPS lleven un tiempo funcionando.
2. Empieza con **6 meses** de `max-age`; sube a 12 cuando todo esté estable.
3. **includeSubDomains** solo si **todos** los subdominios soportan HTTPS.
4. **Preload** solo con 12 meses de `max-age` y sabiendo que salir de la lista lleva tiempo.

Con HSTS activo, no pases registros a «sin proxy», no pauses Cloudflare y no cambies los servidores de nombres sin planearlo.

### El origen, solo detrás de Cloudflare

Sin esto, quien descubra la IP de tu origen se salta el WAF y todo lo demás ([proteger el origen](https://developers.cloudflare.com/fundamentals/security/protect-your-origin-server/)). Elige uno:

| Opción | Cómo | Cuándo |
| --- | --- | --- |
| **Cloudflare Tunnel** (recomendado) | `cloudflared` abre conexiones **solo de salida**; el firewall bloquea toda entrada | Siempre que puedas instalar `cloudflared` junto al origen. Ver [05](05-zero-trust.md#2-tunnel-en-lugar-de-puertos-abiertos) |
| **Authenticated Origin Pulls** con certificado **propio** (de zona o por hostname) | El origen exige un certificado de cliente que solo tu zona presenta | Si necesitas mantener un origen público (balanceador, CDN previa). Requiere Full o Full (strict) |
| Lista de IP de Cloudflare en el firewall | Solo aceptar los rangos publicados de Cloudflare | Complemento, no sustituto: esos rangos los comparten todos los clientes |

Dos matices de la documentación:

- El certificado de **AOP global** lo comparten todas las cuentas: solo prueba que la petición viene de Cloudflare, no de **tu** zona. Usa el de zona o el de hostname con tu propio certificado.
- **AOP no aplica con Tunnel**: el túnel ya autentica el tráfico con sus credenciales.
- Dedicated CDN Egress IPs · *Enterprise*: IP de salida propias para filtrar en el firewall del origen.

## Seguridad

### WAF Managed Rules: primero *Log*, luego bloqueo

Sigue la guía [Cómo activar las WAF Managed Rules](../buenas-practicas/seguridad/activar-managed-rules.md): el Cloudflare Managed Ruleset en *Log* una semana, excepciones estrechas para los falsos positivos y después la acción por defecto.

### Rate limiting básico

Una regla en el endpoint de login (o el más caro de tu API) desde el día 1. Guía: [Rate limiting](../buenas-practicas/seguridad/rate-limiting.md).

### Bots

- **Free:** Bot Fight Mode. No admite excepciones: si tienes API o app móvil, revisa la guía antes.
- **Pro y Business:** Super Bot Fight Mode, que sí admite excepciones con reglas *Skip*.
- Bot Management · *Enterprise*.

Guía: [Bot Fight Mode y Super Bot Fight Mode](../buenas-practicas/seguridad/bot-fight-mode.md).

### Security Level y Under Attack

El **Security Level** ya no se ajusta a mano: en el panel antiguo aparece como *Always protected* y la puntuación de amenaza se ha automatizado (siempre vale `0`) ([Security Level](https://developers.cloudflare.com/waf/tools/security-level/), [deprecaciones](https://developers.cloudflare.com/fundamentals/api/reference/deprecations/)). Lo que queda es **Under Attack mode**:

- Déjalo **apagado**. Es un último recurso durante un ataque de capa 7 y muestra una página intermedia a todos los visitantes.
- Afecta al tráfico de API: si lo necesitas, actívalo solo en rutas concretas con una **configuration rule**.
- No escribas reglas con la puntuación de amenaza: ya no se rellena.

### Client-side security (antes Page Shield)

Vigila los scripts de terceros que cargan tus páginas, por si alguno se compromete ([client-side security](https://developers.cloudflare.com/client-side-security/), página del 14-08-2026).

- **Security** › **Settings** › filtra por **Client-side abuse** › activa **Continuous script monitoring**. El monitor de scripts está en todos los planes.
- Revisa la lista en **Web assets** › **Client-side resources** y configura las alertas de scripts nuevos.
- Detección de scripts maliciosos y reglas de contenido que bloquean lo no permitido: Client-Side Security Advanced · *Enterprise*.

## Rendimiento y exposición

- **Tiered Cache** con **Smart Tiered Cache**: en todos los planes y sin coste ([Tiered Cache](https://developers.cloudflare.com/cache/how-to/tiered-cache/)). Reduce las peticiones que llegan al origen. Si tu origen está en una nube pública, indica su proveedor y región para que elija mejor el nivel superior (desde el 17-04-2026).
- Topologías Generic Global, Regional y Custom · *Enterprise*.
- **Argo Smart Routing**: complemento de pago por uso (el primer GB incluido), ahora dentro de los paquetes de **Smart Shield** ([Smart Shield](https://developers.cloudflare.com/smart-shield/get-started/), [facturación por uso](https://developers.cloudflare.com/billing/understand/usage-based-billing/)). Útil si tus usuarios están lejos del origen; no es parte de la línea base.
- **Caché**: define reglas de caché explícitas para lo estático y deja fuera lo personalizado. Cada `MISS` es una petición al origen.
- **Nunca expongas la IP del origen**: ni en registros sin proxy, ni en cabeceras de respuesta, ni en correos salientes desde el mismo servidor. Si ya se filtró, cámbiala al mover el origen detrás de Tunnel.

## Cuándo no aplica

- **Zonas solo de DNS** (sin proxy): DNSSEC y CAA sí; el resto no tiene efecto.
- **HSTS** en dominios que todavía mezclan HTTP y HTTPS: espera.
- **Tunnel** si el origen es un servicio gestionado al que no puedes acoplar `cloudflared` (por ejemplo, un SaaS): usa AOP si lo soporta, o acepta el riesgo y documéntalo.

## Cómo comprobarlo

```bash
# DNSSEC: debe aparecer la bandera "ad" con un resolvedor que valide
dig +dnssec example.com

# TLS 1.1 debe fallar
curl -sv --tls-max 1.1 https://example.com -o /dev/null

# HTTP debe redirigir a HTTPS (301)
curl -s -o /dev/null -w "%{http_code} %{redirect_url}\n" http://example.com
```

Y en el panel: **SSL/TLS** › **Overview** muestra Full (strict); **Security** › **Analytics** › **Events** muestra eventos de Managed Rules en *Log*.

</details>

## Fuentes

- [DNSSEC](https://developers.cloudflare.com/dns/dnssec/), [CAA](https://developers.cloudflare.com/ssl/edge-certificates/caa-records/), [estado del proxy](https://developers.cloudflare.com/dns/proxy-status/)
- [Modos de cifrado](https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/), [Full (strict)](https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/full-strict/), [protocolos TLS](https://developers.cloudflare.com/ssl/reference/protocols/), [Always Use HTTPS](https://developers.cloudflare.com/ssl/edge-certificates/additional-options/always-use-https/), [HSTS](https://developers.cloudflare.com/ssl/edge-certificates/additional-options/http-strict-transport-security/)
- [Authenticated Origin Pulls](https://developers.cloudflare.com/ssl/origin-configuration/authenticated-origin-pull/), [proteger el origen](https://developers.cloudflare.com/fundamentals/security/protect-your-origin-server/)
- [Security Level](https://developers.cloudflare.com/waf/tools/security-level/), [Under Attack mode](https://developers.cloudflare.com/fundamentals/reference/under-attack-mode/)
- [Client-side security](https://developers.cloudflare.com/client-side-security/)
- [Tiered Cache](https://developers.cloudflare.com/cache/how-to/tiered-cache/), [Smart Shield](https://developers.cloudflare.com/smart-shield/get-started/)

Todo comprobado el 08-12-2026.
