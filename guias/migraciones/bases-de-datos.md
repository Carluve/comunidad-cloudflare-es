[Inicio](../../README.md) › [Guías](../README.md) › [Migraciones](README.md) › Bases de datos

# Postgres o MySQL: Hyperdrive, D1 o PlanetScale

> **En una frase:** Lo más rápido es no mover la base: Hyperdrive conecta tus Workers a la base que ya tienes. Mover los datos a D1 o a PlanetScale es un segundo paso, solo si compensa.

## Qué opción elegir

| Situación | Opción | Se mueven los datos |
| --- | --- | --- |
| Tienes Postgres o MySQL y funciona | **Hyperdrive** delante de tu base | No |
| La base está en una red privada | Hyperdrive con un servicio de Workers VPC sobre Tunnel | No |
| Base pequeña, una por cliente o por proyecto, SQLite te sirve | **D1** | Sí |
| Necesitas Postgres o MySQL gestionado y grande | **PlanetScale** (con Hyperdrive) | Sí |

Más criterios en [elegir almacenamiento y base de datos](../elegir-almacenamiento-y-base-de-datos.md).

## Hyperdrive: pasos

1. Crea un usuario de base de datos solo para Hyperdrive, con los permisos mínimos.
2. Crea la configuración (Hyperdrive comprueba la conexión antes de guardarla):

   ```sh
   npx wrangler hyperdrive create mi-base --connection-string="postgres://USUARIO:CLAVE@HOST:5432/BASE"
   ```

   No dejes la cadena de conexión en el historial de la terminal ni en el repositorio.
3. Añade el binding que devuelve el comando a `wrangler.jsonc`, con `"compatibility_flags": ["nodejs_compat"]`:

   ```jsonc
   { "hyperdrive": [{ "binding": "HYPERDRIVE", "id": "<ID>" }] }
   ```

4. En el código, pasa `env.HYPERDRIVE.connectionString` a tu driver de siempre (por ejemplo `postgres` o `mysql2`). Crea el cliente dentro del *handler*, no en el ámbito global.
5. **Caché.** Hyperdrive guarda en caché las lecturas 60 segundos por defecto y **no** la invalida cuando escribes. Para lecturas que deben ver lo último que escribiste (sesiones, permisos), crea una segunda configuración con `--caching-disabled`.
6. Base en red privada: crea un servicio de Workers VPC sobre un túnel y usa `--service-id` en lugar de la cadena de conexión.

## D1: pasos

1. Exporta el esquema y los datos a SQL compatible con SQLite (tipos, `AUTOINCREMENT`, funciones de fecha cambian respecto a Postgres o MySQL).
2. `npx wrangler d1 create mi-base` y `npx wrangler d1 execute mi-base --remote --file=volcado.sql`.
3. Prueba con datos reales en una base de *staging* antes de producción.

## PlanetScale: pasos

Crea la base y migra con las herramientas de PlanetScale, crea un usuario para Hyperdrive y sigue los pasos de Hyperdrive. Fija la ubicación del Worker cerca de la base con una *placement hint* (`"placement": { "region": "aws:us-east-1" }`, con la región de tu base).

## Probar sin cortar el servicio

- Con Hyperdrive, la base no cambia: despliega el Worker nuevo en una URL de vista previa contra la misma base y compara respuestas.
- Si mueves datos a D1 o PlanetScale, haz al menos un ensayo completo de exportación e importación y mide cuánto tarda: ese es tu tiempo de corte.

## Marcha atrás

- **Hyperdrive:** vuelve a la versión anterior del Worker; la base no se ha tocado.
- **D1 o PlanetScale:** mantén la base original en solo lectura hasta estar seguro y ten listo el procedimiento inverso. Las escrituras hechas después del corte hay que copiarlas a mano.

## Coste y riesgos

- **Coste:** Hyperdrive no tiene coste en Workers Paid. D1 se cobra por filas leídas, escritas y almacenamiento; PlanetScale, según su plan.
- **Riesgos:** lecturas antiguas por la caché de Hyperdrive; diferencias de SQL al pasar a SQLite; conexiones totales a la base si usas varias configuraciones de Hyperdrive.

**Arquitecturas relacionadas:** [02. API con Workers y D1](../../arquitecturas/02-api-workers-d1/), [13. SaaS multiinquilino](../../arquitecturas/13-saas-multiinquilino/).

Fuentes: [Hyperdrive, primeros pasos](https://developers.cloudflare.com/hyperdrive/get-started/), [caché de consultas](https://developers.cloudflare.com/hyperdrive/concepts/query-caching/), [base privada con Workers VPC](https://developers.cloudflare.com/hyperdrive/configuration/connect-to-private-database-vpc/), [PlanetScale con Hyperdrive](https://developers.cloudflare.com/hyperdrive/examples/connect-to-mysql/mysql-database-providers/planetscale/) (21-04-2026).
