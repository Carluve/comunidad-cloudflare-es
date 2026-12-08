[Inicio](../../README.md) › [Guías](../README.md) › [Migraciones](README.md) › Bucket S3 a R2

# De un bucket compatible con S3 a R2

> **En una frase:** Super Slurper copia todo el bucket de una vez y Sippy copia cada objeto la primera vez que se pide; combinados, migras sin parar la aplicación.

## Cuándo tiene sentido

- Sirves muchos datos hacia Internet: R2 no cobra la salida de datos.
- Ya usas la API de S3: R2 la implementa, y basta con cambiar el *endpoint* y las credenciales.
- Quieres leer los ficheros desde Workers con un binding.

## Requisitos

- Un bucket R2 creado (**R2 Object Storage › Create bucket**) y un token de API de R2 con escritura en ese bucket.
- Credenciales de **solo lectura** del bucket de origen (listar y leer objetos).
- Orígenes admitidos por Super Slurper: Amazon S3, Google Cloud Storage, otro bucket R2 y cualquier almacenamiento compatible con S3. Sippy admite además Azure Blob Storage desde el 24-07-2026.

## Las dos herramientas

| | Super Slurper | Sippy |
| --- | --- | --- |
| Qué hace | Copia todo (o un prefijo) en un trabajo | Copia cada objeto cuando la aplicación lo pide a R2 |
| Dónde | **R2 Object Storage › Data Migration › Migrate files** | `npx wrangler r2 bucket sippy enable <BUCKET>` |
| Para qué | Cargar el histórico | Empezar a usar R2 ya, sin esperar a la copia |
| Límite | 3 trabajos a la vez por cuenta; objetos de hasta 1 TB | Copia bajo demanda |

## Pasos (bucket con lecturas y escrituras activas)

1. Activa Sippy en el bucket R2 y apunta la aplicación a R2. Las subidas nuevas van a R2; lo que no esté se copia desde el origen al pedirlo.
2. Lanza Super Slurper para copiar el resto, con **Overwrite files?** en *Skip existing* para no pisar lo que ya copió Sippy o lo que se subió nuevo.
3. Cuando Super Slurper termine y revises su registro de migración, desactiva Sippy.

Si el bucket casi no se lee, al revés: primero Super Slurper y luego Sippy para recoger lo que se subió durante la copia.

## Probar sin cortar el servicio

- Copia un prefijo pequeño con **Bucket sub path** y compara número de objetos y tamaños con el origen.
- Prueba la aplicación contra R2 en un entorno de *staging* antes de cambiar producción.

## Marcha atrás

El origen no se toca: vuelve a apuntar la aplicación al bucket anterior. Lo subido solo a R2 durante la migración hay que copiarlo de vuelta (Super Slurper también admite R2 como origen, pero no como salida hacia otros proveedores: usa una herramienta S3 como rclone).

## Coste y riesgos

- **Coste:** almacenamiento y operaciones de R2 según su precio ([elegir almacenamiento](../elegir-almacenamiento-y-base-de-datos.md)). El proveedor de origen puede cobrar la salida de datos y las lecturas durante la copia.
- **Riesgos:** Super Slurper puede saltarse objetos subidos mientras lista el bucket (por eso Sippy). Revisa en el registro de migración los objetos que no se copiaron.

**Arquitecturas relacionadas:** [05. Subida de ficheros con R2 y Queues](../../arquitecturas/05-subida-ficheros-r2-queues/), [17. Imágenes y vídeo](../../arquitecturas/17-imagenes-video/).

Fuentes: [Super Slurper](https://developers.cloudflare.com/r2/data-migration/super-slurper/), [Migration strategies](https://developers.cloudflare.com/r2/data-migration/migration-strategies/) (21-04-2026), [changelog de Sippy del 24-07-2026](https://developers.cloudflare.com/changelog/post/2026-07-24-r2-sippy-azure-s3-compatible-support/), [notas de versión de R2](https://developers.cloudflare.com/r2/platform/release-notes/).
