# Conceptos

> **En una frase:** Los términos de Cloudflare que salen en este repositorio, explicados en llano, con una analogía y dónde leer más.

```mermaid
flowchart TD
    C["Cuenta"] --> Z["Zona: tu dominio"]
    C --> W["Workers y datos: D1, R2, KV, Durable Objects, Queues"]
    C --> ZT["Zero Trust: Access y Tunnel"]
    Z --> P["Proxy naranja"]
    P --> S["Seguridad: WAF, managed rules, rate limiting, bots"]
    S --> W
```

**Lo esencial**

1. La **cuenta** es la empresa; la **zona** es cada dominio. Cada una tiene su plan.
2. Si el registro DNS no está en **proxy naranja**, la seguridad de la zona no ve ese tráfico.
3. Los **bindings** son la forma de que un Worker use D1, R2, KV y el resto sin claves ni URL.

Cada entrada tiene una frase llana, una analogía (que simplifica, no es exacta), la página del repositorio donde se usa y la documentación oficial. Comprobado el **08-12-2026**.

## Organización y planes

### Cuenta frente a zona

La **cuenta** agrupa a las personas, la facturación, los Workers, los datos y Zero Trust. Una **zona** es un dominio (`ejemplo.com`) dentro de una cuenta, con su DNS, su seguridad y sus reglas. Una cuenta puede tener muchas zonas.

- **Analogía:** la cuenta es el edificio de oficinas; cada zona, una oficina con su propia puerta y su propia alarma.
- **En el repo:** [landing zone, cuentas y organización](landing-zone/01-cuentas-y-organizacion.md).
- **Oficial:** [cuentas y zonas](https://developers.cloudflare.com/fundamentals/concepts/accounts-and-zones/).

### Zona

Un dominio que has añadido a Cloudflare y del que Cloudflare normalmente lleva el DNS (con la configuración parcial, por CNAME, el DNS sigue en tu proveedor). Las funciones de seguridad (WAF, bots, rate limiting, SSL) se configuran **por zona**.

- **Analogía:** la dirección postal de tu negocio; todo lo que llega a esa dirección pasa por la misma portería.
- **En el repo:** [línea base por zona](landing-zone/04-linea-base-por-zona.md).
- **Oficial:** [zonas](https://developers.cloudflare.com/fundamentals/concepts/accounts-and-zones/#zones).

### Proxy naranja

El icono de nube naranja de un registro DNS: el tráfico de ese nombre **pasa por Cloudflare** (*proxied*), que puede cachearlo, filtrarlo y protegerlo. Con la nube gris (*DNS only*) Cloudflare solo responde al DNS y el tráfico va directo a tu servidor, sin WAF ni nada.

- **Analogía:** naranja es que las visitas pasan por recepción; gris es darles la dirección de tu casa.
- **En el repo:** [checklist de producción](buenas-practicas/worker-en-produccion.md).
- **Oficial:** [estado del proxy](https://developers.cloudflare.com/dns/proxy-status/).

### Plan

Lo que pagas y lo que tienes. Hay **tres familias de planes independientes**: el de cada **zona** (Free, Pro, Business, Enterprise), el de **Workers** en la cuenta (Free o Paid, 5 $/mes) y el de **Zero Trust** (Free hasta 50 usuarios, *Pay-as-you-go* o *Contract*). Subir uno no sube los demás.

- **Analogía:** el abono del gimnasio, la tarifa del móvil y la de la luz: van por separado aunque los pague la misma persona.
- **En el repo:** [anexo de planes](buenas-practicas/anexo-planes.md) y [costes](buenas-practicas/costes.md).
- **Oficial:** [planes](https://www.cloudflare.com/plans/).

### Token de API

Una credencial para que un programa (CI, Terraform, un script) use la API de Cloudflare con **permisos concretos** sobre **recursos concretos**, con caducidad y filtro de IP opcionales. Puede ser de usuario o de cuenta. No confundir con la *Global API Key*, que lo puede todo y no se debe usar.

- **Analogía:** una llave que solo abre la sala de reuniones y caduca en diciembre, en lugar de la llave maestra.
- **En el repo:** [política de tokens](landing-zone/02-identidad-y-acceso.md#4-política-de-tokens-de-api).
- **Oficial:** [crear un token](https://developers.cloudflare.com/fundamentals/api/get-started/create-token/).

## Workers y datos

### Worker

Tu código (JavaScript, TypeScript, Python o WebAssembly) ejecutándose en la red de Cloudflare, cerca de quien hace la petición, sin servidores que gestionar. Se cobra por peticiones y por tiempo de CPU, no por tiempo encendido.

- **Analogía:** un empleado que aparece al instante en la ventanilla más cercana al cliente cuando hay trabajo, y no cobra mientras espera.
- **En el repo:** [Workers](buenas-practicas/workers.md).
- **Oficial:** [Workers](https://developers.cloudflare.com/workers/).

### Binding

La conexión declarada en la configuración del Worker (`wrangler.jsonc`) que le da acceso a otro recurso: una base D1, un bucket R2, un KV, una cola, otro Worker o un secreto. En el código aparece como `env.NOMBRE`. No hay URL ni claves que gestionar.

- **Analogía:** la extensión interna del teléfono: marcas «DB» y te contesta la base de datos, sin buscar su número.
- **En el repo:** [Workers que se llaman](buenas-practicas/workers-que-se-llaman.md).
- **Oficial:** [bindings](https://developers.cloudflare.com/workers/runtime-apis/bindings/).

### Durable Object

Un objeto con nombre único en todo el mundo, con su propio almacenamiento y que procesa las peticiones **de una en una**. Sirve para coordinar: una sala de chat, un documento compartido, un contador exacto, un agente con memoria.

- **Analogía:** la pizarra de una sala de reuniones: hay una sola, todos escriben en la misma y por turnos.
- **En el repo:** [arquitectura 03, sala en tiempo real](arquitecturas/03-sala-tiempo-real-durable-objects/).
- **Oficial:** [Durable Objects](https://developers.cloudflare.com/durable-objects/).

### D1

Base de datos SQL (SQLite) gestionada por Cloudflare, que usas desde un Worker con un binding. Se cobra por **filas** leídas y escritas y por almacenamiento. Hasta 10 GB por base de datos.

- **Analogía:** una hoja de cálculo con superpoderes y SQL, que Cloudflare guarda por ti.
- **En el repo:** [arquitectura 02, API con D1](arquitecturas/02-api-workers-d1/).
- **Oficial:** [D1](https://developers.cloudflare.com/d1/).

### R2

Almacenamiento de objetos (ficheros) compatible con S3, **sin coste de salida** a Internet. Pagas por lo guardado y por operaciones.

- **Analogía:** un trastero sin límite de tamaño en el que no te cobran por sacar cosas, solo por guardarlas y por abrir la puerta.
- **En el repo:** [arquitectura 05, subida de ficheros](arquitecturas/05-subida-ficheros-r2-queues/).
- **Oficial:** [R2](https://developers.cloudflare.com/r2/).

### KV

Almacén clave-valor replicado por toda la red, pensado para **leer mucho y escribir poco**. Los cambios tardan en verse en todas partes (consistencia eventual).

- **Analogía:** el tablón de anuncios de cada sucursal: se lee al instante, pero un cambio tarda un rato en llegar a todos los tablones.
- **En el repo:** [Workers](buenas-practicas/workers.md).
- **Oficial:** [KV](https://developers.cloudflare.com/kv/).

### Queues

Colas de mensajes: un Worker deja un trabajo en la cola y otro lo procesa después, con reintentos si falla. Sirve para no hacer esperar al usuario por tareas lentas.

- **Analogía:** la bandeja de «pendientes» de la oficina: dejas el papel y sigues; alguien lo procesa en orden.
- **En el repo:** [arquitectura 05](arquitecturas/05-subida-ficheros-r2-queues/).
- **Oficial:** [Queues](https://developers.cloudflare.com/queues/).

## Seguridad de la zona

### WAF

El *Web Application Firewall*: revisa cada petición HTTP que llega a tu zona (con proxy naranja) y la deja pasar, la desafía o la bloquea según reglas. Agrupa las managed rules, las reglas personalizadas y el rate limiting.

- **Analogía:** el control de seguridad del aeropuerto, antes de llegar a la puerta de embarque.
- **En el repo:** [guías de seguridad](buenas-practicas/seguridad/README.md).
- **Oficial:** [WAF](https://developers.cloudflare.com/waf/).

### Managed rules

Conjuntos de reglas del WAF que escribe y mantiene Cloudflare contra ataques conocidos (inyección SQL, XSS, CVE). En Free ya funciona el *Free Managed Ruleset* sin configurar nada; desde Pro puedes desplegar el *Cloudflare Managed Ruleset* completo y OWASP, y ajustarlos.

- **Analogía:** la lista de objetos prohibidos del aeropuerto: la actualiza la autoridad, no tú.
- **En el repo:** [activar managed rules](buenas-practicas/seguridad/activar-managed-rules.md).
- **Oficial:** [Managed Rules](https://developers.cloudflare.com/waf/managed-rules/).

### Regla personalizada

Una regla del WAF que escribes tú (*custom rule*) con una expresión, por ejemplo «si la ruta empieza por `/admin` y el país no es España, bloquea». Free tiene 5; Pro, 20; Business, 100.

- **Analogía:** una norma propia de tu oficina, como «a la sala de servidores solo entra el equipo de sistemas».
- **En el repo:** [APIs en Workers](buenas-practicas/apis.md).
- **Oficial:** [custom rules](https://developers.cloudflare.com/waf/custom-rules/).

### Rate limiting

Una regla que cuenta cuántas peticiones hace cada cliente (normalmente, cada IP) a una ruta y, si pasa del umbral en un periodo, lo desafía o bloquea durante un tiempo. Free tiene **una** regla.

- **Analogía:** el portero que no deja entrar a quien ha intentado abrir la puerta diez veces en un minuto.
- **En el repo:** [rate limiting](buenas-practicas/seguridad/rate-limiting.md).
- **Oficial:** [rate limiting rules](https://developers.cloudflare.com/waf/rate-limiting-rules/).

### Bot score

Una puntuación de 1 a 99 que Cloudflare da a cada petición según lo probable que sea que venga de un programa (1) o de una persona (99). Para usarla en tus reglas hace falta Bot Management · *Enterprise*; en Free hay Bot Fight Mode y en Pro y Business, Super Bot Fight Mode, que actúan sin que veas la puntuación.

- **Analogía:** la nota de confianza que pone el portero a cada visitante según cómo se comporta.
- **En el repo:** [bots](buenas-practicas/seguridad/bot-fight-mode.md).
- **Oficial:** [bot score](https://developers.cloudflare.com/bots/concepts/bot-score/).

### Turnstile

La alternativa de Cloudflare al CAPTCHA: un widget en tu formulario que comprueba que hay una persona, casi siempre sin pedirle nada. Tu servidor valida el token con `siteverify`. Gratis, y no necesita que la web pase por Cloudflare.

- **Analogía:** el vigilante que te mira al pasar y solo te para si algo no le cuadra, en lugar de pedirte el DNI a cada vez.
- **En el repo:** [Turnstile en un formulario](buenas-practicas/seguridad/turnstile-formulario.md).
- **Oficial:** [Turnstile](https://developers.cloudflare.com/turnstile/).

### SSL Flexible, Full y Full (strict)

El modo de cifrado entre Cloudflare y tu servidor (el visitante siempre va por HTTPS hasta Cloudflare):

- **Flexible:** de Cloudflare a tu servidor **sin cifrar**. Evítalo.
- **Full:** cifrado hasta tu servidor, pero **sin comprobar** su certificado (vale uno caducado o autofirmado).
- **Full (strict):** cifrado y **certificado comprobado**. Es el recomendado.
- **Analogía:** Flexible es mandar la carta certificada hasta Correos y desde ahí en postal; Full es certificada sin mirar a quién se entrega; Full (strict) es certificada y con DNI del destinatario.
- **En el repo:** [modo de cifrado](landing-zone/04-linea-base-por-zona.md#modo-de-cifrado-full-strict).
- **Oficial:** [modos de cifrado](https://developers.cloudflare.com/ssl/origin-configuration/ssl-modes/).

## Zero Trust

### Zero Trust

El enfoque de «no confiar por estar dentro de la red»: cada acceso se comprueba (quién eres, desde qué dispositivo) cada vez. En Cloudflare es la familia de productos **Cloudflare One** (Access, Tunnel, Gateway…), con su propio plan.

- **Analogía:** una oficina donde la tarjeta se pasa en cada puerta, no solo en la entrada del edificio.
- **En el repo:** [landing zone, Zero Trust](landing-zone/05-zero-trust.md).
- **Oficial:** [Cloudflare One](https://developers.cloudflare.com/cloudflare-one/).

### Access

Pone un inicio de sesión (con tu proveedor de identidad, MFA, correo de empresa) **delante** de una aplicación o una ruta, sin tocar su código. Las máquinas entran con *service tokens*.

- **Analogía:** el torno con tarjeta a la entrada del panel de administración.
- **En el repo:** [Access delante del panel de administración](buenas-practicas/seguridad/access-panel-admin.md).
- **Oficial:** [Access](https://developers.cloudflare.com/cloudflare-one/access-controls/).

### Tunnel

Un programa (`cloudflared`) que abre una conexión **de salida** desde tu servidor hacia Cloudflare, para publicar un servicio sin abrir puertos ni exponer su IP.

- **Analogía:** en lugar de abrir una puerta a la calle, tu casa llama a la centralita y deja la línea abierta para que te pasen las visitas.
- **En el repo:** [Tunnel en lugar de puertos abiertos](landing-zone/05-zero-trust.md#2-tunnel-en-lugar-de-puertos-abiertos).
- **Oficial:** [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/networks/connectors/cloudflare-tunnel/).
