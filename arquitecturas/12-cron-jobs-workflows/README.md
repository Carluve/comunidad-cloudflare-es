[Inicio](../../README.md) › [Arquitecturas](../README.md) › [APIs y backend](../README.md#apis-y-backend) · [← 11](../11-webhooks-colas/) · [22 →](../22-gateway-api-service-bindings/)

# 12. Tareas programadas y trabajos largos

<img src="../../img/iconos/naranja/g-clock.svg" width="24" height="24" alt="Cron Triggers" title="Cron Triggers"> <img src="../../img/iconos/naranja/workflows.svg" width="24" height="24" alt="Workflows" title="Workflows"> <img src="../../img/iconos/naranja/queues.svg" width="24" height="24" alt="Queues" title="Queues">

> **En una frase:** Ejecutar trabajo a una hora fija o que dura minutos, horas o días (informes, sincronizaciones, cobros, recordatorios) sin servidores de colas ni máquinas encendidas.

![Diagrama de la arquitectura 12: Tareas programadas y trabajos largos. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. Un Cron Trigger despierta al Worker a la hora que digas (en UTC).
2. El Worker decide qué hay que hacer y lanza un Workflow por trabajo.
3. Cada paso del Workflow se reintenta solo y su resultado se guarda.
4. Si el trabajo espera (un día, una aprobación), duerme sin gastar CPU.

**Familia:** APIs y backend  
**Nivel:** intermedio  
**Piezas:** Workers, Cron Triggers, Workflows, Queues (opcional)  
**Framework recomendado:** [Workflows](../../guias/frameworks.md#workflows)  
**Precio orientativo:** de 5 $/mes (10 000 trabajos) a unos 88 $/mes (2 M de trabajos de 5 pasos)  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>

## Cómo funciona

1. Defines los horarios en `triggers.crons` del Worker, o directamente en el Workflow con `schedules`.
2. El `scheduled()` del Worker consulta qué toca (por ejemplo, clientes con factura hoy) y crea instancias con `env.TRABAJO.createBatch()`.
3. Cada instancia ejecuta pasos con `step.do()`; si un paso falla, se reintenta según su configuración sin repetir los que ya terminaron.
4. `step.sleep()` y `step.waitForEvent()` pausan el trabajo (hasta un año) sin consumir CPU.
5. Para trabajos cortos y muy numerosos, el Worker los reparte por una cola en vez de crear un Workflow por cada uno.

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| Informes nocturnos, sincronizaciones con APIs, recordatorios, facturación. | La tarea dura menos de unos segundos y no importa repetirla: basta el Cron Trigger. |
| Procesos de varios pasos que no pueden quedarse a medias. | Necesitas una máquina con disco y binarios propios (ffmpeg, un compilador): [Containers](https://developers.cloudflare.com/containers/) o Sandbox. |
| Esperas largas: «manda el correo de seguimiento a los 3 días». | Es tiempo real (segundos): Durable Objects con alarmas ([03](../03-sala-tiempo-real-durable-objects/)). |

## Cómo escala y sus límites

- **Workflows en Workers Paid:** hasta **50 000 instancias concurrentes** por cuenta (las que esperan o están pausadas no cuentan), **10 000 pasos** por instancia (ampliable a 25 000), **1 GB** de estado por instancia y esperas de hasta **365 días**.
- **Creación:** 300 instancias por segundo por cuenta y 100 por Workflow; por encima, error 429. Usa `createBatch()` y reparte.
- **Cron:** la CPU máxima por invocación es de 5 minutos, o 15 minutos en crons con intervalo de una hora o más. Los horarios en `schedules` de Workflows tienen un máximo de 100 por cuenta.
- **Concurrencia por Workflow:** limítala si el destino (una API, una base de datos) no aguanta.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | R2 para ficheros generados (informes, exportaciones) | KV si el resultado es pequeño y se lee mucho (un panel). |
| Base de datos | D1 | Hyperdrive con Postgres si el trabajo lee y escribe tu base principal. |
| IA y modelos | Ninguno | Workers AI dentro de un paso (resumir, clasificar); cada llamada en su `step.do()` para no repetirla si falla otro paso. |
| Orquestación | Workflows | Queues si son millones de tareas independientes de un solo paso. |

## Application security

No tiene superficie pública si el Worker no expone `fetch`: el riesgo está en los secretos y en lo que el trabajo toca.

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| Secrets | Claves de las APIs externas fuera del código | Todos |
| `workers_dev: false` y sin rutas | El planificador no se puede llamar desde fuera | Todos |
| Access con *service token* | Si expones un endpoint para lanzar trabajos a mano | Free hasta 50 usuarios |

## Precio: MVP, crecimiento y escala

<!-- costes:12 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Ejecuciones | Cron cada 5 min (≈ 8640 al mes) que lanza trabajos |
| Trabajos/mes | 10 000 / 200 000 / 2 M Workflows de 5 pasos |
| CPU | 20 ms por paso (100 ms por trabajo) |

| Escenario | Total al mes |
| --- | --- |
| MVP | **5,00 $** |
| Crecimiento | **9,20 $** |
| Escala | **88,20 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 0,06 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 20 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| Pasos de Workflows | 50 000 pasos | dentro de lo incluido (500 000 pasos) | 0,00 $ |
| **Total** | | | **5,00 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 1 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 20 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| Pasos de Workflows | 1 M pasos | (10 − 5) × 0,80 $ / 100 000 pasos | 4,00 $ |
| Estado de Workflows | 2 GB de estado | (2 − 1) × 0,20 $ / GB-mes | 0,20 $ |
| **Total** | | | **9,20 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 10 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 20 ms de CPU por petición | (200 − 30) × 0,02 $ / M ms de CPU | 3,40 $ |
| Pasos de Workflows | 10 M pasos | (100 − 5) × 0,80 $ / 100 000 pasos | 76,00 $ |
| Estado de Workflows | 10 GB de estado | (10 − 1) × 0,20 $ / GB-mes | 1,80 $ |
| Queues (3 operaciones por mensaje) | 2 M mensajes × 3 | (6 − 1) × 0,40 $ / M operaciones | 2,00 $ |
| **Total** | | | **88,20 $** |

Las peticiones y la CPU de los Workflows se facturan como las de Workers.

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:12 -->

## Código mínimo

```ts
import { WorkflowEntrypoint, type WorkflowEvent, type WorkflowStep } from "cloudflare:workers";

export class Informe extends WorkflowEntrypoint<Env, { cliente: string }> {
  async run(event: WorkflowEvent<{ cliente: string }>, step: WorkflowStep) {
    const datos = await step.do("leer", async () => leerDatos(this.env, event.payload.cliente));
    const clave = await step.do("generar", { retries: { limit: 3, delay: "30 seconds" } }, async () => {
      const k = `informes/${event.payload.cliente}.json`;
      await this.env.INFORMES.put(k, JSON.stringify(datos));
      return k;
    });
    await step.sleep("esperar al lunes", "2 days");
    await step.do("avisar", async () => avisar(this.env, event.payload.cliente, clave));
  }
}

export default {
  async scheduled(_c, env) {
    const { results } = await env.DB.prepare("SELECT id FROM clientes WHERE activo = 1").all();
    // createBatch admite lotes de instancias; trocea si hay muchos clientes
    await env.INFORME.createBatch(results.map((r) => ({ params: { cliente: String(r.id) } })));
  },
} satisfies ExportedHandler<Env>;
```

</details>

## Enlaces oficiales

- [Cron Triggers](https://developers.cloudflare.com/workers/configuration/cron-triggers/)
- [Workflows](https://developers.cloudflare.com/workflows/) y [límites](https://developers.cloudflare.com/workflows/reference/limits/)
- [Workflows: concurrencia](https://developers.cloudflare.com/workflows/build/concurrency-limits/)
- [Reference Architecture: Serverless ETL pipelines](https://developers.cloudflare.com/reference-architecture/diagrams/serverless/serverless-etl/)
