# Cómo elegir almacenamiento y base de datos

> **En una frase:** Qué guardar en R2, KV, D1, Durable Objects o una base externa con Hyperdrive, según cómo lees, cómo escribes y cuánto ocupa.

```mermaid
flowchart TD
    Q{"¿Qué guardas?"}
    Q -- "Ficheros, imágenes, copias" --> R2[("R2")]
    Q -- "Configuración o caché que se lee mucho" --> KV[("KV")]
    Q -- "Datos relacionales" --> S{"¿Más de 10 GB en una base o ya tienes Postgres?"}
    S -- "No" --> D1[("D1")]
    S -- "Sí" --> H[("Hyperdrive + Postgres o PlanetScale")]
    Q -- "Estado que coordinar en tiempo real" --> DO{{"Durable Objects"}}
```

**Lo esencial**

1. Ficheros, a R2. La salida no se cobra.
2. Lecturas masivas de datos que cambian poco, a KV.
3. Datos relacionales, a D1; reparte en muchas bases pequeñas antes que una grande.
4. Coordinación con consistencia fuerte (contadores, salas, carritos), a Durable Objects.
5. Si ya tienes Postgres o MySQL, o necesitas una base grande y central, Hyperdrive.

Comprobado en la documentación oficial el **08-12-2026**.

<details>
<summary><strong>Detalle</strong>: tabla comparativa, precios, límites, patrones y errores frecuentes</summary>

## Tabla comparativa

| | R2 | KV | D1 | Durable Objects (SQLite) | Hyperdrive + base externa |
| --- | --- | --- | --- | --- | --- |
| Para qué | Objetos y ficheros | Clave-valor de lectura masiva | SQL relacional | Estado por entidad con coordinación | Tu Postgres o MySQL desde Workers |
| Consistencia | Fuerte por objeto | Eventual: hasta ~60 s en verse en todas partes | Fuerte en la primaria; réplicas de lectura con sesiones | Fuerte dentro del objeto | La de tu base |
| Límite que encuentras primero | 5 GiB por subida simple | 1 escritura por segundo en la misma clave | 10 GB por base | ~1000 peticiones/s por objeto; 10 GB por objeto | El tamaño de tu base y su región |
| Precio de lo guardado | 0,015 $/GB-mes | 0,50 $/GB-mes | 0,75 $/GB-mes | 0,20 $/GB-mes | El de tu proveedor |
| Precio de leer | 0,36 $ por M operaciones B | 0,50 $ por M lecturas | 0,001 $ por M filas leídas | 0,001 $ por M filas leídas | Hyperdrive sin coste en Paid |
| Salida de datos | Gratis | Gratis | Gratis | Gratis | La de tu proveedor |

Precios de Workers Paid por encima de lo incluido, comprobados el 08-12-2026 en las páginas de precios de [R2](https://developers.cloudflare.com/r2/pricing/), [KV](https://developers.cloudflare.com/kv/platform/pricing/), [D1](https://developers.cloudflare.com/d1/platform/pricing/), [Durable Objects](https://developers.cloudflare.com/durable-objects/platform/pricing/) e [Hyperdrive](https://developers.cloudflare.com/hyperdrive/platform/pricing/). Límites de KV en [cómo funciona KV](https://developers.cloudflare.com/kv/concepts/how-kv-works/).

## Base de datos: D1, Hyperdrive con Postgres o PlanetScale

| Si… | Elige | Por qué |
| --- | --- | --- |
| Empiezas y los datos caben en bases de menos de 10 GB | **D1** | Sin servidor, sin conexiones que gestionar, 5 GB y 25 000 M de filas leídas incluidos en Workers Paid. |
| Cada cliente tiene sus datos ([13](../arquitecturas/13-saas-multiinquilino/)) | **D1 por cliente** | Aísla datos y carga; borrar o exportar un cliente es una operación. |
| Ya tienes Postgres o MySQL en otra parte | **Hyperdrive** | Pool de conexiones y caché de consultas sin coste en Workers Paid; mantienes tu ORM y tus herramientas. |
| Quieres Postgres gestionado y una sola factura | **PlanetScale vía Cloudflare** | Se crea desde el panel de Cloudflare y se factura en la cuenta de Cloudflare al precio de PlanetScale (desde 5 $/mes un nodo PS-5; 15 $/mes con alta disponibilidad, en us-east-1). Se cobra cada día mientras exista, se use o no. |
| Necesitas transacciones y escritura intensa sobre la misma tabla | **Postgres** (Hyperdrive) | D1 procesa las consultas de una en una por base. |
| Analítica sobre mucho volumen | **R2 con Iceberg + R2 SQL** ([18](../arquitecturas/18-analitica-logs/)) | No mezcles analítica con la base transaccional. |

Fuentes: [PlanetScale con Hyperdrive](https://developers.cloudflare.com/hyperdrive/planetscale/), [anuncio del 18-06-2026](https://developers.cloudflare.com/changelog/post/2026-06-18-planetscale-databases-cloudflare-billing/) y [precios de PlanetScale](https://planetscale.com/pricing) (consultados el 08-12-2026).

## Patrones que funcionan

- **KV delante de D1:** D1 es la verdad, KV la copia de lectura (catálogo, configuración). Invalida al escribir.
- **Durable Object delante de KV:** si muchas escrituras van a la misma clave, serialízalas en un objeto y publica en KV el resultado.
- **R2 + D1:** el fichero en R2 y sus metadatos (dueño, estado) en D1.
- **Una base por entorno:** staging y producción nunca comparten base.

## Errores frecuentes

- Usar KV como base de datos con escrituras frecuentes en la misma clave (error 429).
- Una sola D1 para todo un SaaS grande en vez de repartir.
- Abrir conexiones directas a Postgres desde cada petición sin Hyperdrive.
- Pasar ficheros por el Worker en lugar de URLs firmadas a R2.

</details>
