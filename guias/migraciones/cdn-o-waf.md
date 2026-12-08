[Inicio](../../README.md) › [Guías](../README.md) › [Migraciones](README.md) › CDN o WAF

# De otro CDN o WAF a Cloudflare

> **En una frase:** Primero decides cómo entra el tráfico (DNS completo o configuración CNAME), luego recreas reglas y certificados, pruebas con el nombre de Cloudflare y solo entonces cambias el DNS.

## Cuándo tiene sentido

- Quieres CDN, WAF, bots, rate limiting y Workers sobre el mismo dominio.
- **DNS completo** (*full setup*): Cloudflare pasa a ser tu DNS autoritativo. Disponible en todos los planes. Es lo más habitual.
- **CNAME** (*partial setup*): mantienes tu DNS actual y solo pasas por Cloudflare los subdominios que elijas. Solo planes Business y Enterprise, y no para dominios en Cloudflare Registrar.

## Requisitos

- Acceso al registrador (DNS completo) o al DNS actual (CNAME).
- Inventario del CDN o WAF actual: nombres, orígenes, reglas de caché, redirecciones, reglas de WAF, listas de IP, certificados y cabeceras.
- Un origen con certificado válido si vas a usar SSL/TLS en **Full (strict)**.

## Pasos: DNS completo

1. **Añade el dominio:** **Domains › Onboard a domain**. Cloudflare busca los registros existentes; revísalos o importa un fichero de zona desde **DNS › Records** (importar y exportar).
2. **Revisa cada registro:** proxy activado (nube naranja) solo para lo que sirve web; correo y verificaciones, *DNS only*.
3. **Desactiva DNSSEC en el proveedor actual** antes de cambiar los servidores de nombres, o el dominio dejará de resolver.
4. **Configura antes de activar:** SSL/TLS, reglas y caché (pasos comunes, abajo).
5. **Cambia los servidores de nombres** en el registrador por los dos que te asigna Cloudflare. Cuando la zona esté activa, activa DNSSEC en **DNS › Settings**.

## Pasos: CNAME (Business o Enterprise)

1. Añade el dominio con plan Business o Enterprise e ignora la indicación de cambiar los servidores de nombres.
2. Convierte la zona a configuración CNAME y añade en tu DNS actual el registro TXT de verificación (`cloudflare-verify...`). Tiene que quedarse ahí mientras uses la configuración CNAME.
3. Crea en Cloudflare los registros A, AAAA o CNAME de los subdominios que quieres pasar por Cloudflare, con proxy.
4. **Certificados:** con Universal SSL, el certificado de cada subdominio se emite cuando el registro está con proxy. Si no puedes tener ni un minuto de corte, usa un certificado avanzado con DCV delegado antes de cambiar el tráfico.
5. En tu DNS actual, apunta cada subdominio a `<subdominio>.cdn.cloudflare.net`. El dominio raíz solo si tu proveedor admite *CNAME flattening*.

## Pasos comunes: reglas, certificados y caché

- **SSL/TLS:** modo Full (strict), TLS mínimo 1.2, Always Use HTTPS ([línea base por zona](../../landing-zone/04-linea-base-por-zona.md)).
- **Reglas de WAF:** recrea a mano las reglas personalizadas con el lenguaje de reglas de Cloudflare y activa los conjuntos gestionados. Empieza las nuevas en **Log** y pásalas a **Block** cuando veas que no hay falsos positivos.
- **Caché y redirecciones:** Cache Rules, Redirect Rules y Transform Rules sustituyen a las reglas equivalentes del proveedor anterior.
- **Listas de IP permitidas en el origen:** añade los rangos de Cloudflare, o mejor, conecta el origen con [Tunnel](../access-y-tunnel-paso-a-paso.md) y cierra los puertos de entrada.

Detalle de seguridad por capas: [application security](../application-security.md).

## Probar sin cortar el servicio

- **DNS completo:** mientras la zona está pendiente, consulta los registros directamente a los servidores de Cloudflare (`dig www.empresa.com @<servidor-asignado>`) para comprobar que están bien antes de cambiar el registrador. No uses una zona pendiente para tráfico de producción.
- **CNAME:** antes de cambiar tu DNS, resuelve `<subdominio>.cdn.cloudflare.net` y prueba contra Cloudflare forzando la resolución en tu equipo, por ejemplo `curl --resolve www.empresa.com:443:<IP> https://www.empresa.com/`. Así pruebas certificado, reglas y caché sin que lo vean los usuarios.
- Baja el TTL de los registros que vas a cambiar uno o dos días antes, para que el cambio y la vuelta atrás sean rápidos.

## Marcha atrás

- **CNAME:** vuelve a apuntar el subdominio a su destino anterior en tu DNS. Es inmediato salvo por el TTL.
- **DNS completo:** pon de nuevo los servidores de nombres anteriores en el registrador (tarda lo que tarde la delegación en caducar) o, más rápido, desactiva el proxy de los registros afectados para que el tráfico vaya directo al origen.

## Coste y riesgos

- **Coste:** DNS completo funciona desde el plan Free; la configuración CNAME exige Business o Enterprise. Lo que añadas (WAF avanzado, bots, Workers) se cobra según su plan ([anexo de planes](../../buenas-practicas/anexo-planes.md)).
- **Riesgos:** DNSSEC sin desactivar antes del cambio; registros de correo con proxy; certificados de subdominios en CNAME que se emiten después de activar el proxy; reglas del WAF anterior que no se trasladan. La protección DDoS del propio DNS solo aplica con DNS completo.

**Arquitectura relacionada:** [21. Application security completa](../../arquitecturas/21-application-security-completa/).

Fuentes: [CNAME setup (partial)](https://developers.cloudflare.com/dns/zone-setups/partial-setup/) (15-10-2026), [configurar CNAME](https://developers.cloudflare.com/dns/zone-setups/partial-setup/setup/) (29-07-2026), [actualizar servidores de nombres](https://developers.cloudflare.com/dns/nameservers/update-nameservers/), [estados de la zona](https://developers.cloudflare.com/dns/zone-setups/reference/domain-status/), [problemas de DNS](https://developers.cloudflare.com/dns/troubleshooting/dns-issues/).
