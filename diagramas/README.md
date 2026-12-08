# Diagramas

Hay dos tipos de diagrama:

- **Arquitecturas:** un SVG por carpeta (`arquitecturas/NN-*/diagrama.svg`), generado con [`herramientas/diagramas.py`](../herramientas/diagramas.py) al estilo de la Reference Architecture de Cloudflare: la red de Cloudflare como recuadro naranja discontinuo, cada producto con su icono, el usuario a la izquierda, los servicios externos fuera del recuadro y el flujo numerado con su leyenda debajo. No se editan a mano: cambia la especificación en el script y vuelve a generarlos. `python3 herramientas/diagramas.py --check` comprueba que están al día.
- **Guías y resto de páginas:** **[Mermaid](https://mermaid.js.org/)** dentro del markdown. GitHub los renderiza solos y se revisan en un PR como texto.

Los SVG son autónomos para que GitHub los muestre bien: sin scripts ni fuentes externas, con `viewBox`, `width` y `height`, fondo blanco y los iconos incrustados como `<symbol>`. Iconos y atribución: [FUENTES.md](../FUENTES.md#iconos).

## Convenciones de Mermaid

| Elemento | Forma Mermaid | Ejemplo |
| --- | --- | --- |
| Persona o cliente | rectángulo | `U[Usuario]` |
| Worker o cómputo | rectángulo | `W[Worker]` |
| Almacenamiento (D1, R2, KV, SQLite de un DO) | cilindro | `DB[(D1)]` |
| Durable Object | hexágono | `DO{{Durable Object: sala}}` |
| Cola | asimétrico | `Q>Queue]` |
| Servicio externo | rectángulo redondeado | `EXT(API externa)` |
| Llamada síncrona | flecha continua | `A --> B` |
| Asíncrono / evento | flecha discontinua | `A -.-> B` |

- **Sencillo**: como mucho unos 8 nodos, nombres en español y sin abreviaturas. Si necesitas más, pon un diagrama técnico dentro del detalle plegado.
- Elige el tipo según lo que explicas: `flowchart LR` para el camino de una petición, `sequenceDiagram` para un orden en el tiempo y `flowchart TD` con rombos para decidir.
- Dirección `flowchart LR` (izquierda a derecha) por defecto; `sequenceDiagram` cuando importe el orden temporal.
- Etiquetas en español; nombres de producto en su forma oficial.
- Nada de IPs, IDs de cuenta o nombres de clientes.

## Mapa general de las arquitecturas

```mermaid
flowchart LR
    U[Usuario] --> W[Worker]
    W --> SA[Static Assets]
    W --> D1[(D1)]
    W --> DO{{Durable Objects}}
    DO --> SQL[(SQLite del DO)]
    W --> AG{{Agente: Agents SDK}}
    AG --> AI(Workers AI)
    W --> R2[(R2)]
    R2 -.evento.-> Q>Queue]
    Q -.-> C[Worker consumidor]
    C --> D1
```

| Bloque | Arquitectura |
| --- | --- |
| Static Assets | [01 Web estática](../arquitecturas/01-web-estatica-workers-assets/) |
| D1 | [02 API con D1](../arquitecturas/02-api-workers-d1/) |
| Durable Objects | [03 Chat y colaboración](../arquitecturas/03-sala-tiempo-real-durable-objects/) |
| Agente | [04 Agente de IA](../arquitecturas/04-agente-ia-agents-sdk/) |
| R2 + Queue | [05 Subida de ficheros](../arquitecturas/05-subida-ficheros-r2-queues/) |
