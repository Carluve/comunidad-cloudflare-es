# Cómo contribuir

Gracias por querer aportar. Este repositorio vive de lo que la comunidad aprende construyendo. Antes de abrir un PR, lee esta página y el [Código de conducta](CODE_OF_CONDUCT.md).

## Qué aceptamos

- Arquitecturas nuevas (una carpeta por patrón, ver abajo).
- Guías «cómo hacer» paso a paso en `buenas-practicas/`, sobre todo de seguridad.
- Guías transversales y de migración en `guias/` y `guias/migraciones/`.
- Puntos nuevos para la checklist de [Worker en producción](buenas-practicas/worker-en-produccion.md).
- Correcciones de precios, límites, enlaces rotos o erratas.

## Qué no aceptamos

- Nombres de clientes, oportunidades comerciales, cifras internas de empresas o datos que no sean públicos.
- IPs, tokens, IDs de cuenta o de zona reales, secretos o datos personales (también en capturas).
- Copias enteras de la documentación oficial. Resume, enlaza y aporta tu experiencia.
- Publicidad de productos o servicios propios.

## Estilo de escritura

- **Español claro y directo.** Frases cortas, voz activa, tuteo. Términos de producto en su nombre oficial (Workers, Durable Objects, R2…); términos técnicos en inglés solo si no hay uno mejor en español.
- **Primero la respuesta, luego el detalle.** Cada página empieza diciendo para qué sirve.
- **Cifras con fecha y fuente.** Todo precio o límite lleva «comprobado el DD-MM-AAAA» y un enlace a la página oficial. Sin fecha y fuente, el PR no entra.
- **Planes.** En el cuerpo marca solo lo que es exclusivo de **Enterprise**. La comparativa Free / Pro / Business / Enterprise va al final, en un anexo, o en el [anexo de planes](buenas-practicas/anexo-planes.md).
- **Opinión marcada como opinión.** «Recomendamos», «en nuestra experiencia»: que se note qué es dato y qué es criterio.
- **Cada página empieza igual**: línea de navegación (`Inicio › Sección › Página`), título, «En una frase», un diagrama y «Lo esencial» con 3-5 pasos. El detalle va plegado en `<details>`, igual que los desgloses de precio y las listas largas de fuentes.
- **Diagramas.** En las arquitecturas, un SVG generado con [`herramientas/diagramas.py`](herramientas/diagramas.py) y enlazado arriba con `![…](diagrama.svg)`. En las guías, un Mermaid sencillo (como mucho unos 8 nodos, en español). Convenciones en [diagramas/README.md](diagramas/README.md).
- **SVG que funcionen en GitHub:** sin scripts ni fuentes externas, con `viewBox`, `width` y `height` y fondo blanco. Los iconos salen de [`img/iconos/`](img/iconos/) (atribución en [FUENTES.md](FUENTES.md#iconos)).
- **Lenguaje llano**: frases cortas, una idea por párrafo y sin jerga sin explicar.
- **Capturas del panel** en tema claro, recortadas, con los datos tapados (cuenta, zona, IPs, correos).
- Código mínimo y que funcione. TypeScript preferido. Sin secretos ni IDs reales: usa `<ZONE_ID>`, `example.com`, etc.

## Cómo proponer una arquitectura

1. Abre un issue con la plantilla «Nueva arquitectura» para contrastar la idea antes de escribir.
2. Copia [`plantillas/arquitectura.md`](plantillas/arquitectura.md) en `arquitecturas/NN-nombre-corto/README.md`.
3. Rellena todas las secciones: problema, piezas, framework recomendado, cuándo usarla, cuándo no, escala, decisiones, seguridad, precio y enlaces oficiales.
4. Añade el diagrama a `herramientas/diagramas.py` y los supuestos de precio a `herramientas/costes.py`, y ejecuta los dos (`python3 herramientas/diagramas.py` y `python3 herramientas/costes.py`). Antes del PR, `--check` en los dos debe salir sin errores.
5. Añádela al catálogo de [`arquitecturas/README.md`](arquitecturas/README.md) y a la navegación anterior/siguiente de sus vecinas.
6. Abre el PR con la plantilla.

Para una guía «cómo hacer», usa [`plantillas/guia-como-hacer.md`](plantillas/guia-como-hacer.md).

## Plantilla de PR

Se carga sola al abrir el PR (`.github/PULL_REQUEST_TEMPLATE.md`). Copia aquí por si la necesitas:

```markdown
## Qué cambia
<!-- Una o dos frases. -->

## Tipo
- [ ] Arquitectura nueva
- [ ] Guía «cómo hacer»
- [ ] Punto de checklist
- [ ] Corrección (precios, límites, enlaces, erratas)

## Comprobaciones
- [ ] Cada precio o límite lleva fecha de comprobación y enlace oficial.
- [ ] Solo se marca Enterprise en el cuerpo; comparativa de planes en anexo.
- [ ] Sin nombres de clientes, datos internos, IPs, tokens ni datos personales.
- [ ] Diagramas (SVG o Mermaid) se ven bien en la vista previa de GitHub.
- [ ] Capturas (si hay) en tema claro y con datos tapados.
- [ ] Enlaces comprobados.

## Fuentes
<!-- Enlaces oficiales usados y fecha. -->
```

## Revisión

- Un PR necesita al menos una revisión aprobada de alguien con permisos de mantenimiento.
- Las correcciones de precios se aceptan rápido si traen enlace oficial.
- Si no hay consenso sobre una recomendación, se documentan las dos opciones con sus pros y contras.
