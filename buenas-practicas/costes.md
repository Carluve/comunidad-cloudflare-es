# Costes

> **En una frase:** Los precios de referencia de cada pieza y cómo estimar cuánto te va a costar.

```mermaid
flowchart LR
    T["Tu tráfico al mes"] --> W["Workers: peticiones y CPU"]
    T --> D["Datos: D1, R2, Durable Objects"]
    W --> S["Suma menos lo incluido"]
    D --> S
    S --> C["Coste al mes"]
```

**Qué es y para qué sirve.** En Cloudflare pagas por [planes](../CONCEPTOS.md#plan) separados: el de cada zona, el de Workers en la cuenta y el de Zero Trust. Los productos de desarrollo (Workers, D1, R2, Durable Objects, Queues) cobran por uso por encima de lo incluido. Aquí están los precios con su fuente y cómo hacer la cuenta.

**Lo esencial**

1. Workers Paid: 5 $/mes por cuenta con mucho uso incluido.
2. Estima peticiones, CPU y datos al mes.
3. Resta lo incluido y multiplica por el precio.
4. Pon alertas de uso.

Comprobado en la documentación oficial el **07-12-2026**. Precios en dólares estadounidenses, sin impuestos, sin descuentos ni créditos. **Los precios cambian**: comprueba siempre la página enlazada.

<details>
<summary><strong>Detalle</strong>: paso a paso, API, Terraform, excepciones y casos límite</summary>

Precios de referencia de las piezas que usan las arquitecturas de este repositorio, y cómo estimar.

## Workers (plan Workers Paid)

![Panel de Cloudflare: Compute, Workers plans, con Free a 0 dólares, Paid a 5 dólares al mes más uso y Enterprise a medida](../img/capturas/dash-workers-plans.png)

*Compute › Workers plans en el panel (08-12-2026). Es un plan **de cuenta**, aparte del plan de cada zona. Mira lo que cambia de Free a Paid: de 100 000 peticiones al día a 10 millones al mes incluidas, y de 10 ms a hasta 5 minutos de CPU por petición.*

| Concepto | Incluido | Por encima |
| --- | --- | --- |
| Cuota mensual | 5 $/mes por cuenta (es un mínimo: incluye lo de abajo) | — |
| Peticiones | 10 millones/mes | 0,30 $/millón |
| Tiempo de CPU | 30 millones de ms de CPU/mes | 0,02 $/millón de ms de CPU |
| Duración (tiempo de pared) | No se cobra | — |
| Subrequests | No se cobran | — |
| Peticiones a Static Assets | Gratis e ilimitadas | Se cobran como peticiones solo si activas la caché de Workers |
| WebSocket hacia un Worker | Cuenta como 1 petición (el upgrade); los mensajes no cuentan | — |

Ejemplo oficial: 15 millones de peticiones a 7 ms de CPU de media → **8 $/mes**.

Si activas **Workers Cache**, todas las peticiones se facturan (también las de Static Assets), pero los aciertos no consumen CPU. Ejemplo oficial: 100 millones de peticiones con un 80 % de aciertos → **34,20 $/mes**.

En **Workers Free** no pagas nada, pero tienes un techo: 100 000 peticiones al día y 10 ms de CPU por invocación; si lo pasas, las peticiones fallan en lugar de cobrarse.

Fuente: [Workers pricing](https://developers.cloudflare.com/workers/platform/pricing/), página del 03-12-2026, y [Compute & Storage pricing](https://www.cloudflare.com/plans/), consultadas el 08-12-2026.

![Tabla de precios de Workers en la documentación oficial: plan Free con 100 000 peticiones al día y plan Standard con 10 millones incluidas y 0,30 $ por millón adicional](../img/capturas/doc-workers-pricing.png)

*Captura de la página oficial de precios de Workers (08-12-2026). Mira la fila **Standard** (el nombre de la tarifa de Workers Paid): 10 millones de peticiones y 30 millones de ms de CPU incluidos al mes, y el precio por encima. © Cloudflare, Inc., [developers.cloudflare.com/workers/platform/pricing/](https://developers.cloudflare.com/workers/platform/pricing/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), recortada.*

## D1

| Concepto | Incluido (Paid) | Por encima |
| --- | --- | --- |
| Filas leídas | 25 000 millones/mes | 0,001 $/millón |
| Filas escritas | 50 millones/mes | 1,00 $/millón |
| Almacenamiento | 5 GB | 0,75 $/GB-mes |
| Bases de datos | 100 000 | 0,10 $ cada una |

Sin coste de salida de datos; la replicación de lectura no tiene coste adicional (las filas leídas en réplicas se cobran igual). Workers Free: 5 millones de filas leídas y 100 000 escritas al día, 5 GB en total. Fuente: [D1 pricing](https://developers.cloudflare.com/d1/platform/pricing/), página del 30-10-2026.

![Tabla de precios de D1: filas leídas, filas escritas y almacenamiento en Workers Free y Workers Paid](../img/capturas/doc-d1-pricing.png)

*Captura de la página oficial de precios de D1 (08-12-2026). Fíjate en que D1 cobra por **filas** leídas y escritas, no por consultas: una consulta sin índice que recorre toda la tabla lee muchas filas. © Cloudflare, Inc., [developers.cloudflare.com/d1/platform/pricing/](https://developers.cloudflare.com/d1/platform/pricing/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), recortada.*

## Durable Objects

| Concepto | Incluido (Paid) | Por encima |
| --- | --- | --- |
| Peticiones | 1 millón/mes | 0,15 $/millón |
| Duración | 400 000 GB-s/mes | 12,50 $/millón de GB-s |
| Almacenamiento SQLite | 5 GB-mes | 0,20 $/GB-mes |

- Los mensajes de WebSocket **entrantes** se facturan a razón de 20:1 (20 mensajes = 1 petición); los salientes no se cobran.
- La duración se cobra por tiempo de pared mientras el objeto está activo. Con la **API de hibernación de WebSockets**, el tiempo inactivo no se cobra.
- Ejemplo oficial n.º 4 (100 objetos con 100 WebSockets cada uno, un mensaje por minuto, con hibernación): **20,65 $/mes**. Sin hibernación, ese mismo escenario tendría los 100 objetos despiertos todo el mes: 32 777 600 GB-s facturables × 12,50 $/M = 409,72 $ de duración, más 3,09 $ de peticiones y 5 $ de cuota, **≈ 417,81 $/mes** (cálculo nuestro; con el redondeo al alza al millón que aplica la página, como en el ejemplo oficial n.º 3, saldrían 412,50 $ de duración y 420,65 $ en total). Ojo: los ejemplos oficiales de 142,95 $ (n.º 2) y 419,30 $ (n.º 3) son **otros escenarios** (50 conexiones por objeto solo 8 horas al día, y una conexión por objeto con un mensaje por segundo), no la misma sala sin hibernación. Ver la [arquitectura 03](../arquitecturas/03-sala-tiempo-real-durable-objects/).

Fuente: [Durable Objects pricing](https://developers.cloudflare.com/durable-objects/platform/pricing/).

## R2

| Concepto | Standard | Infrequent Access |
| --- | --- | --- |
| Almacenamiento | 0,015 $/GB-mes | 0,01 $/GB-mes |
| Operaciones clase A (escrituras, listados) | 4,50 $/millón | 9,00 $/millón |
| Operaciones clase B (lecturas) | 0,36 $/millón | 0,90 $/millón |
| Recuperación de datos | Gratis | 0,01 $/GB |
| Salida a Internet (egress) | **Gratis** | **Gratis** |

Capa gratuita: 10 GB-mes, 1 millón de operaciones A y 10 millones de B al mes, **solo para Standard** (Infrequent Access no tiene capa gratuita). Borrar objetos es gratis. Infrequent Access tiene una duración mínima de 30 días: si borras antes, pagas los 30. Fuente: [R2 pricing](https://developers.cloudflare.com/r2/pricing/), página del 30-10-2026.

![Tabla de precios de R2: almacenamiento, operaciones de clase A y B y salida a Internet gratuita](../img/capturas/doc-r2-pricing.png)

*Captura de la página oficial de precios de R2 (08-12-2026). Lo que hay que mirar es la fila **Egress (data transfer to Internet)**: gratis en las dos clases de almacenamiento. © Cloudflare, Inc., [developers.cloudflare.com/r2/pricing/](https://developers.cloudflare.com/r2/pricing/), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), recortada.*

## Queues

| Concepto | Incluido (Paid) | Por encima |
| --- | --- | --- |
| Operaciones | 1 millón/mes | 0,40 $/millón |

Una operación por cada 64 KB escritos, leídos o borrados: un mensaje normal son unas **3 operaciones** (escribir, leer, borrar). Ejemplo oficial: 1 millón de mensajes al día → **35,60 $/mes**. Fuente: [Queues pricing](https://developers.cloudflare.com/queues/platform/pricing/).

## Workers AI

- **0,011 $ por cada 1000 neuronas**, con **10 000 neuronas diarias gratis**. Para pasar de esa cuota hace falta el plan Paid.
- Cada modelo publica su precio por millón de tokens. Ejemplo: `@cf/zai-org/glm-4.7-flash`, 0,060 $/M de entrada y 0,400 $/M de salida (la página lo deriva de 5500 y 36 400 neuronas por millón de tokens; a 0,011 $ por 1000 neuronas salen 0,0605 $ y 0,4004 $, que es lo que usamos en los cálculos).

Fuente: [Workers AI pricing](https://developers.cloudflare.com/workers-ai/platform/pricing/).

## Observabilidad

Ver [Observabilidad](observabilidad.md#precio-desde-el-01-12-2026).

## Cómo estimar

1. **Peticiones al mes** × (CPU media en ms) → compara con lo incluido.
2. **Por cada binding**, cuenta operaciones por petición (filas de D1 leídas, mensajes de cola, lecturas de R2).
3. Suma la cuota de 5 $ y lo que exceda.
4. Añade un 30 % de margen el primer mes y revisa la factura real en **Billing**.
5. Considera un [límite de gasto](https://developers.cloudflare.com/workers/platform/spend-management/) mientras validas.

Cada arquitectura de este repositorio trae su propio cálculo orientativo con estas cifras.

</details>
