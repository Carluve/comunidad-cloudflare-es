[Inicio](../../README.md) › [Guías](../README.md) › [Migraciones](README.md) › Imágenes y vídeo

# De otro servicio de imágenes o vídeo a Images y Stream

> **En una frase:** Para imágenes puedes transformar las que ya tienes sin moverlas, o importarlas a Images; para vídeo, Stream descarga cada fichero desde una URL y lo codifica.

## Cuándo tiene sentido

- Quieres un único proveedor para guardar, transformar y entregar medios.
- **Imágenes:** si solo necesitas redimensionar y cambiar de formato, no hace falta mover nada: las transformaciones funcionan sobre imágenes de tu origen o de R2.
- **Vídeo:** si necesitas codificación, reproducción adaptativa y URLs firmadas. Para vídeos cortos que ya tienes guardados, Media Transformations entrega MP4 optimizados sin subirlos a Stream.

## Requisitos

- Para imágenes en Amazon S3: un usuario de IAM con permisos `s3:Get*` y `s3:List*` solo sobre ese bucket.
- Para vídeo: URLs descargables de cada fichero (no uses enlaces compartidos de Google Drive: suelen fallar por límites).
- Un token de API con permisos de Images o Stream, guardado como secreto.

## Pasos: imágenes

**Sin mover las imágenes (transformaciones):**

1. Activa las transformaciones en la zona: **Images › Transformations**.
2. Sirve las imágenes con `https://tu-dominio/cdn-cgi/image/width=800,format=auto/<ruta-original>`.
3. Si vienes de Fastly Image Optimizer, crea un *provider flow* en **Images › Transformations › Automation**: tus URLs actuales siguen funcionando y Cloudflare traduce los parámetros.

**Importando a Images:**

1. **Hosted Images › Import from S3 › Create Source**: nombre, bucket y credenciales.
2. **Import images**: elige la fuente, una ruta opcional y un prefijo para las rutas de entrega.
3. Para otros orígenes, sube por API desde una URL o con la API de lotes.
4. Images se salta las imágenes en clases de archivo de S3 (Glacier, salvo Instant Retrieval, y Deep Archive): restáuralas antes.

## Pasos: vídeo

1. Por cada vídeo, pide a Stream que lo descargue:

   ```sh
   curl -X POST "https://api.cloudflare.com/client/v4/accounts/$CF_ACCOUNT_ID/stream/copy" \
     -H "Authorization: Bearer $CF_STREAM_TOKEN" \
     --data '{"url":"https://origen.example.com/video.mp4","meta":{"name":"video-1"}}'
   ```

2. O desde un Worker con el binding de Stream (`"stream": { "binding": "STREAM" }`, desde el 07-05-2026): `await env.STREAM.upload(url, { meta: { name } })`.
3. Guarda la correspondencia entre el ID antiguo y el UID de Stream para cambiar los reproductores.

## Probar sin cortar el servicio

- Migra un lote pequeño, compara calidad y peso, y prueba los reproductores en una página de *staging*.
- Cambia las URLs en la aplicación por secciones (una categoría, un porcentaje de usuarios) mientras el servicio anterior sigue activo.

## Marcha atrás

Los originales no se tocan: vuelve a las URLs anteriores. Con *provider flows* basta con desactivar el flujo.

## Coste y riesgos

- **Coste:** Images y Stream se cobran por imágenes guardadas, transformaciones únicas, minutos guardados y minutos entregados. Calcula con el bloque de coste de la [arquitectura 17](../../arquitecturas/17-imagenes-video/).
- **Riesgos:** URLs antiguas incrustadas en contenido (correos, otras webs); límites de almacenamiento del plan de Images, que detienen la importación al agotarse.

**Arquitectura relacionada:** [17. Imágenes y vídeo](../../arquitecturas/17-imagenes-video/).

Fuentes: [Import from S3](https://developers.cloudflare.com/images/storage/upload-images/import-from-s3/) (10-09-2026), [Upload with a link](https://developers.cloudflare.com/stream/uploading-videos/upload-via-link/) (12-10-2026), [binding de Stream](https://developers.cloudflare.com/stream/manage-video-library/bindings/) (07-05-2026), [changelog de medios](https://developers.cloudflare.com/changelog/product-group/media/), [Media Transformations](https://developers.cloudflare.com/changelog/post/2025-03-06-media-transformations/).
