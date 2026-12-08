# Decisiones clave

> **En una frase:** Las doce decisiones que tienes que tomar al montar la landing zone, cada una con nuestra recomendación y el porqué.

```mermaid
flowchart LR
    D1["D1-D2<br/>cuentas"] --> D3["D3-D6<br/>identidad y tokens"]
    D3 --> D7["D7-D9<br/>código"]
    D7 --> D10["D10-D12<br/>zona y registros"]
```

**Qué es y para qué sirve.** Cada decisión dice qué recomendamos, por qué y cuándo cambiarla. Si vas con prisa, acepta las recomendaciones y vuelve aquí cuando algo no encaje. Son opinión de quienes contribuyen, apoyada en la documentación oficial; no son la posición de Cloudflare.

**Lo esencial**

1. Producción y staging en **cuentas separadas**.
2. **SSO del panel** con MFA en el IdP, dos Super Administrators y **tokens de cuenta** para CI.
3. **Terraform para la línea base**, Wrangler para el código de los Workers, y nunca los dos sobre lo mismo.
4. **WAF en Log** la primera semana y **registros en R2** con borrado automático.

Comprobado el **08-12-2026**.

<details>
<summary><strong>Detalle</strong>: las doce decisiones</summary>

## D1. Cuántas cuentas

**Recomendación:** una cuenta para producción y otra para staging o pruebas; una tercera de *sandbox* si hay gente probando cosas.
**Por qué:** la [guía oficial de Terraform](https://developers.cloudflare.com/terraform/advanced-topics/best-practices/) recomienda cuentas separadas por entorno, y la cuenta es el límite natural de miembros, tokens y Workers. Un error en staging no toca producción.
**Cámbiala si:** eres una persona con un proyecto: una cuenta basta ([01](01-cuentas-y-organizacion.md#cuándo-separar-cuentas-y-cuándo-no)).

## D2. Organizations o cuentas sueltas

**Recomendación:** con Enterprise, **Organizations** para ver y administrar todas las cuentas juntas. Sin Enterprise, cuentas sueltas con los mismos miembros, el mismo SSO y el mismo `terraform/`.
**Por qué:** Organizations está en GA desde el 07-10-2026, pero los *Organization roles* siguen en beta y algunas operaciones necesitan la Global API Key, que no queremos en un pipeline ([limitaciones](https://developers.cloudflare.com/fundamentals/organizations/limitations/)).
**Cámbiala si:** tienes más de cinco o seis cuentas y Enterprise: entonces compensa.

## D3. Cómo entra la gente

**Recomendación:** **Dashboard SSO** con tu IdP y MFA exigida en el IdP; **2FA Enforcement** para quien no entre por SSO. Antes de activar el SSO, crea un **Account API token** con el permiso *SSO Connector Edit* y guárdalo como llave de emergencia.
**Por qué:** el SSO del panel está en todos los planes desde el 28-10-2026; con él, dar de baja a alguien en el IdP le quita el acceso. Sin el token de respaldo, un fallo del IdP te deja fuera.
**Cámbiala si:** no tienes IdP: entonces 2FA obligatoria y llaves de seguridad.

## D4. Cuántos Super Administrators

**Recomendación:** dos, con nombre y apellidos, y nadie más.
**Por qué:** no hay nada por encima del Super Administrator que limite lo que hace (no existe un «denegar» por encima del Super Administrator). Uno es un punto único de fallo; tres o más, demasiada superficie.

## D5. Qué tokens usar

**Recomendación:** **tokens de cuenta** (*Account API tokens*) para CI y scripts, uno por consumidor y uso, con filtro de IP y caducidad. Tokens de usuario solo para lo que un token de cuenta no puede hacer (por ejemplo, crear cuentas por API). **Nunca** la Global API Key.
**Por qué:** un token de cuenta no depende de una persona: no se rompe cuando alguien se va. Algunos productos todavía no los admiten (Page Rules, Registrar, Super Bot Fight Mode, Turnstile, entre otros): para esos, token de usuario de una cuenta de servicio.

## D6. Terraform o el panel

**Recomendación:** el panel para aprender y explorar; **Terraform para la línea base** desde el primer día. Lo que crees en el panel y quieras conservar, impórtalo con cf-terraforming.
**Por qué:** la línea base tiene que ser igual en todas las cuentas y revisable en un PR. Un recurso gestionado a la vez por Terraform y por el panel acaba en deriva.
**Cámbiala si:** sois una o dos personas sin pipeline: sigue la [checklist](08-checklist-arranque.md) a mano y pasa a Terraform cuando llegue la segunda cuenta.

## D7. Un estado o varios, y módulos o no

**Recomendación:** al principio, **una carpeta raíz por cuenta y entorno** (un `tfvars` y un estado cada una) que llama a módulos **finos y planos**, como [`terraform/`](terraform/). Cuando un equipo distinto se encargue de un producto (por ejemplo, seguridad del WAF), mueve esa llamada a su propia carpeta y estado.
**Por qué:** la [guía oficial](https://developers.cloudflare.com/terraform/advanced-topics/best-practices/) recomienda carpetas por cuenta › zona › producto, cada una con su estado, y «evitar los módulos o usarlos con moderación». Para quien empieza, un fichero de variables único es más fácil; los módulos planos se pueden copiar a otra carpeta sin reescribirlos. La propia Cloudflare usa un monorepo con propietarios por carpeta y estado por fichero ([blog, 09-12-2025](https://blog.cloudflare.com/shift-left-enterprise-scale/)).
**Cámbiala si:** tienes muchas zonas: trátalas como datos (`for_each` sobre un mapa de zonas), como propone la landing zone de la comunidad [CloudflareLandingZone](https://github.com/itsharryshelton/CloudflareLandingZone).

## D8. ¿Quién manda en los Workers: Terraform o Wrangler?

**Recomendación:** **Wrangler** despliega el código, las versiones, los *bindings* y los secretos de cada Worker desde CI. **Terraform** crea lo que los rodea: el token de despliegue, la zona, las rutas de Access, el bucket de registros y, si la usas, la tienda de Secrets Store.
**Por qué:** la guía oficial pide no gestionar un recurso con dos herramientas. `wrangler.jsonc` vive con el código y lo cambian los developers; si Terraform declarase también el Worker, cada `apply` desharía un despliegue.

## D9. Miembros en Terraform o en el panel

**Recomendación:** con SSO, **las personas en el panel** (o en el IdP) y en Terraform solo los roles estables de toda la cuenta (por ejemplo, finanzas en *Billing* o auditoría en *Administrator Read Only*).
**Por qué:** las altas y bajas de personas son frecuentes y urgentes; esperar a un PR para dar de baja a alguien es mala idea. Los roles limitados a dominios necesitan grupos de recursos que hoy es más claro crear en el panel.

## D10. Cómo arranca el WAF

**Recomendación:** Cloudflare Managed Ruleset en **Log** una semana (Pro o superior), revisar los eventos en *Security › Analytics*, añadir excepciones y pasar a la acción por defecto. Rate limiting en el login desde el primer día.
**Por qué:** bloquear desde el minuto uno rompe formularios y APIs legítimas; una semana en *Log* da datos para las excepciones ([guía](../buenas-practicas/seguridad/activar-managed-rules.md)).

## D11. Dónde guardar los registros

**Recomendación:** `audit_logs_v2` y `firewall_events` a un **bucket de R2 privado** con una regla que borre lo de más de 365 días. Si ya tienes SIEM, envía allí directamente.
**Por qué:** Logpush hacia R2 incluye 25 GB al mes y luego cuesta 0,03 $/GB, frente a 0,10 $/GB hacia destinos externos. Audit Logs guarda 18 meses por sí solo; Logpush sirve para guardarlos más tiempo y para cruzarlos con otros registros.
**Coste:** vigila `http_requests`: es el conjunto más voluminoso.

## D12. Qué plan para cada zona

**Recomendación:** Free para empezar; **Pro** en cuanto la zona tenga clientes, para el Cloudflare Managed Ruleset y las reglas de WAF del plan. Lo exclusivo de Enterprise está marcado en cada página y la comparativa completa, en el [anexo de planes](anexo-planes.md).
**Por qué:** la diferencia más importante para una startup entre Free y Pro es el Cloudflare Managed Ruleset.

</details>

## Fuentes

- [Buenas prácticas de Terraform](https://developers.cloudflare.com/terraform/advanced-topics/best-practices/), [Organizations: limitaciones](https://developers.cloudflare.com/fundamentals/organizations/limitations/), [Dashboard SSO](https://developers.cloudflare.com/fundamentals/manage-members/dashboard-sso/), [tokens de cuenta](https://developers.cloudflare.com/fundamentals/api/get-started/account-owned-tokens/), [precios de Logpush](https://developers.cloudflare.com/logs/logpush/pricing/), [Managed Rules](https://developers.cloudflare.com/waf/managed-rules/)
- [Shifting left at enterprise scale](https://blog.cloudflare.com/shift-left-enterprise-scale/), blog de Cloudflare, 09-12-2025
- [itsharryshelton/CloudflareLandingZone](https://github.com/itsharryshelton/CloudflareLandingZone), Apache-2.0, consultado el 08-12-2026

Todo consultado el 08-12-2026.
