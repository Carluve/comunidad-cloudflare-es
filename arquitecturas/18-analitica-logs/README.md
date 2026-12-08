[Inicio](../../README.md) › [Arquitecturas](../README.md) › [Datos y almacenamiento](../README.md#datos-y-almacenamiento) · [← 17](../17-imagenes-video/) · [03 →](../03-sala-tiempo-real-durable-objects/)

# 18. Analítica de eventos y logs

<img src="../../img/iconos/naranja/pipelines.svg" width="24" height="24" alt="Pipelines" title="Pipelines"> <img src="../../img/iconos/naranja/r2-data-catalog.svg" width="24" height="24" alt="R2 Data Catalog" title="R2 Data Catalog"> <img src="../../img/iconos/naranja/r2-sql.svg" width="24" height="24" alt="R2 SQL" title="R2 SQL">

> **En una frase:** Recoger eventos de producto, métricas y logs a cualquier volumen, guardarlos en R2 en formato abierto (Iceberg) y consultarlos con SQL, sin un almacén de datos que mantener.

![Diagrama de la arquitectura 18: Analítica de eventos y logs. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. Los eventos entran en una *stream* de Pipelines por HTTP o con un binding desde un Worker.
2. Una transformación SQL filtra y da forma; el resultado se escribe en R2 como Parquet o Iceberg.
3. R2 Data Catalog expone las tablas a R2 SQL, Spark, DuckDB o Snowflake.
4. Para métricas de producto con consultas rápidas, Workers Analytics Engine.
5. Los logs de la zona y de Workers salen por Logpush al mismo bucket.

**Familia:** datos y almacenamiento  
**Nivel:** intermedio  
**Piezas:** Pipelines, R2, R2 Data Catalog, R2 SQL, Workers Analytics Engine, Logpush, Workers  
**Framework recomendado:** [Hono](../../guias/frameworks.md#hono)  
**Precio orientativo:** de unos 5 $/mes (10 GB de eventos) a unos 520 $/mes (3 TB al mes con un año de histórico)  
**Comprobado en la documentación oficial el:** 08-12-2026

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>

## Cómo funciona

1. Defines una *stream* (la entrada), una transformación SQL y un *sink* (el destino en R2). La entrada no se cobra.
2. Tu Worker envía eventos con `env.EVENTOS.send([...])`; también se pueden enviar por HTTP desde fuera.
3. Pipelines escribe ficheros Parquet en tablas Iceberg, registradas en R2 Data Catalog. Con compactación automática, los ficheros pequeños se juntan.
4. Consultas con R2 SQL (se paga por datos escaneados) o conectas cualquier motor compatible con Iceberg al catálogo.
5. Para paneles en tiempo casi real (uso por cliente, latencias), el Worker escribe puntos en Workers Analytics Engine y consultas con su API SQL.
6. Logpush lleva los logs HTTP, de firewall o de Workers a R2 para guardarlos y consultarlos igual.

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| Analítica de producto, auditoría, logs de seguridad, datos para entrenar o evaluar modelos. | Solo necesitas ver errores y trazas de tus Workers: Workers Logs (Observability) ya lo hace. |
| Quieres los datos en formato abierto y sin cuota por salida. | Necesitas consultas transaccionales sobre los mismos datos: D1 o Postgres. |
| Volúmenes grandes que no quieres pagar por ingesta en una herramienta de terceros. | Tu equipo ya trabaja en un almacén de datos y solo quieres llevar los datos allí: Logpush o Pipelines con *sink* a R2 y que el almacén lea de R2. |

## Cómo escala y sus límites

- **Entrada:** la *stream* no se cobra ni tiene cuota de ingesta en el precio; se paga la transformación SQL y la escritura (50 GB incluidos de cada una al mes en Workers Paid).
- **Almacenamiento:** R2 a 0,015 $/GB-mes y sin coste de salida, para que otro motor lea los datos sin pagar transferencia.
- **Consultas:** R2 SQL cobra 0,0025 $ por GB comprimido escaneado (10 GB incluidos), con un mínimo de 10 MB por consulta. Particiona por fecha para escanear menos.
- **Catálogo:** 1 M de operaciones y 10 GB de compactación incluidos al mes; luego 9 $ por millón de operaciones.
- **Analytics Engine:** hoy no se cobra; tiene precio publicado (10 M de puntos escritos y 1 M de consultas incluidos), así que diseña como si se cobrara.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento | R2 con Iceberg | R2 con JSON (0,03 $/GB de escritura en vez de 0,06 $) si nadie va a consultarlo con SQL y solo lo archivas. |
| Base de datos | R2 SQL para consultas ad hoc | Workers Analytics Engine para métricas con muchas consultas pequeñas; tu motor (DuckDB, Spark) para trabajos pesados. |
| IA y modelos | Ninguno | Workers AI en el Worker para clasificar o enriquecer eventos antes de enviarlos; los datos en R2 sirven para evaluar modelos. |

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| Tokens de R2 Data Catalog de solo lectura | Los motores que consultan no pueden escribir | Todos |
| Datos personales | Filtra o seudonimiza en la transformación SQL antes de guardar | Todos |
| Ubicación de datos | Buckets con jurisdicción si la norma lo exige | Todos |
| Logpush de eventos de seguridad | Lleva los eventos del WAF y de bots al mismo lago | Logpush según plan (ver [anexo](../../buenas-practicas/anexo-planes.md)) |

## Precio: MVP, crecimiento y escala

<!-- costes:18 -->
**Supuestos**

| Supuesto | Valor |
| --- | --- |
| Eventos | 10 GB / 300 GB / 3 TB al mes sin comprimir |
| Destino | Pipelines → R2 en Iceberg (R2 Data Catalog) |
| Consultas | R2 SQL: 20 GB / 500 GB / 5 TB escaneados al mes |
| Datos guardados | Comprimidos ≈ 1/5: 2 GB / 60 GB / 600 GB al mes, con 12 meses de retención en escala |

| Escenario | Total al mes |
| --- | --- |
| MVP | **5,03 $** |
| Crecimiento | **43,08 $** |
| Escala | **518,73 $** |

**MVP**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 1 M peticiones | dentro de lo incluido (10 M peticiones) | 0,00 $ |
| CPU de Workers | 2 ms de CPU por petición | dentro de lo incluido (30 M ms de CPU) | 0,00 $ |
| Pipelines: transformación SQL | 10 GB | dentro de lo incluido (50 GB) | 0,00 $ |
| Pipelines: escritura en Parquet o Iceberg | 10 GB | dentro de lo incluido (50 GB) | 0,00 $ |
| R2: almacenamiento | 2 GB | dentro de lo incluido (10 GB-mes) | 0,00 $ |
| R2 SQL: datos escaneados | 20 GB escaneados | (20 − 10) × 0,0025 $ / GB escaneado | 0,03 $ |
| **Total** | | | **5,03 $** |

**Crecimiento**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 30 M peticiones | (30 − 10) × 0,30 $ / M peticiones | 6,00 $ |
| CPU de Workers | 2 ms de CPU por petición | (60 − 30) × 0,02 $ / M ms de CPU | 0,60 $ |
| Pipelines: transformación SQL | 300 GB | (300 − 50) × 0,04 $ / GB | 10,00 $ |
| Pipelines: escritura en Parquet o Iceberg | 300 GB | (300 − 50) × 0,06 $ / GB | 15,00 $ |
| R2: almacenamiento | 6 meses × 60 GB | (360 − 10) × 0,015 $ / GB-mes | 5,25 $ |
| R2 SQL: datos escaneados | 500 GB escaneados | (500 − 10) × 0,0025 $ / GB escaneado | 1,23 $ |
| **Total** | | | **43,08 $** |

**Escala**

| Concepto | Uso | Cálculo | Coste |
| --- | --- | --- | --- |
| Cuota de Workers Paid | Workers Paid | 5,00 $ / mes | 5,00 $ |
| Peticiones de Workers | 300 M peticiones | (300 − 10) × 0,30 $ / M peticiones | 87,00 $ |
| CPU de Workers | 2 ms de CPU por petición | (600 − 30) × 0,02 $ / M ms de CPU | 11,40 $ |
| Pipelines: transformación SQL | 3 TB | (3 000 − 50) × 0,04 $ / GB | 118,00 $ |
| Pipelines: escritura en Parquet o Iceberg | 3 TB | (3 000 − 50) × 0,06 $ / GB | 177,00 $ |
| R2: almacenamiento | 12 meses × 600 GB | (7 200 − 10) × 0,015 $ / GB-mes | 107,85 $ |
| R2 SQL: datos escaneados | 5 TB escaneados | (5 000 − 10) × 0,0025 $ / GB escaneado | 12,47 $ |
| **Total** | | | **518,73 $** |

R2 Data Catalog cobra aparte operaciones de catálogo y compactación (1 M operaciones y 10 GB incluidos). Workers Analytics Engine no se cobra todavía.

Precios de lista comprobados el 08-12-2026 en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.
<!-- /costes:18 -->

## Código mínimo

```ts
// Enviar eventos desde un Worker a Pipelines
export default {
  async fetch(req, env, ctx): Promise<Response> {
    const evento = { ts: Date.now(), ruta: new URL(req.url).pathname, pais: req.cf?.country ?? null };
    ctx.waitUntil(env.EVENTOS.send([evento]));
    env.METRICAS.writeDataPoint({ blobs: [evento.ruta], doubles: [1], indexes: [String(evento.pais)] });
    return new Response("ok");
  },
} satisfies ExportedHandler<Env>;
```

```sql
-- Consulta con R2 SQL (sintaxis orientativa: revisa la referencia oficial)
SELECT ruta, COUNT(*) AS visitas
FROM analitica.eventos
WHERE ts >= '2026-12-01'
GROUP BY ruta ORDER BY visitas DESC LIMIT 20;
```

</details>

## Enlaces oficiales

- [Pipelines: precios](https://developers.cloudflare.com/pipelines/platform/pricing/)
- [R2 Data Catalog: activación de la facturación](https://developers.cloudflare.com/changelog/post/2026-08-03-r2-data-catalog-billing-enabled/)
- [R2 SQL: activación de la facturación](https://developers.cloudflare.com/changelog/post/2026-08-03-r2-sql-billing-enabled/)
- [Workers Analytics Engine: precios](https://developers.cloudflare.com/analytics/analytics-engine/pricing/)
- [Reference Architecture: Serverless ETL pipelines](https://developers.cloudflare.com/reference-architecture/diagrams/serverless/serverless-etl/)
