# Cómo elegir modelos de IA

> **En una frase:** Qué modelo usar para cada tarea, cuándo basta Workers AI y cuándo pasar a un modelo externo por AI Gateway, y cómo no llevarte sustos en la factura.

```mermaid
flowchart TD
    T{"¿Qué tarea?"}
    T -- "Clasificar, extraer, resumir" --> P["Modelo pequeño de Workers AI"]
    T -- "Buscar en tus documentos" --> S["AI Search + modelo pequeño"]
    T -- "Razonar, programar, agentes complejos" --> G["Modelo grande: Workers AI o externo"]
    P --> GW["Todo por AI Gateway"]
    S --> GW
    G --> GW
```

**Lo esencial**

1. Empieza por el modelo más pequeño que haga bien la tarea; sube solo si falla en tus pruebas.
2. Pasa todas las llamadas por AI Gateway: registros, caché, límites de gasto y modelo de respaldo.
3. Mide tokens por petición antes de lanzar: el precio es casi todo tokens.
4. Las claves de proveedores externos, guardadas en el gateway (BYOK), nunca en la app.

Comprobado en la documentación oficial el **08-12-2026**.

<details>
<summary><strong>Detalle</strong>: modelos y precios, cuándo usar externos, cómo comparar y controlar el gasto</summary>

## Modelos de Workers AI y su precio

| Modelo | Para qué | Entrada ($/M tokens) | Salida ($/M tokens) |
| --- | --- | --- | --- |
| `@cf/meta/llama-3.1-8b-instruct-fp8-fast` | Clasificar, extraer, respuestas cortas | 0,045 | 0,384 |
| `@cf/zai-org/glm-4.7-flash` | Uso general barato, RAG | 0,060 | 0,400 |
| `@cf/google/gemma-4-26b-a4b-it` | Uso general | 0,100 | 0,300 |
| `@cf/openai/gpt-oss-20b` | Razonamiento medio | 0,200 | 0,300 |
| `@cf/meta/llama-3.3-70b-instruct-fp8-fast` | Calidad alta, salida cara | 0,293 | 2,253 |
| `@cf/openai/gpt-oss-120b` | Razonamiento | 0,350 | 0,750 |
| `@cf/moonshotai/kimi-k2.6` | Agentes y código (requiere Workers Paid o créditos de AI Gateway) | 0,950 | 4,000 |
| `@cf/baai/bge-m3` | Embeddings multilingües | 0,012 | — |
| `@cf/openai/whisper` | Transcripción | 0,0005 $ por minuto de audio | — |

Workers AI también tiene 10 000 neuronas gratis al día y precio por neuronas (0,011 $ por 1000) para los modelos que no tienen precio por token. Fuente: [precios de Workers AI](https://developers.cloudflare.com/workers-ai/platform/pricing/) (página del 18-11-2026, consultada el 08-12-2026).

## Workers AI o modelo externo

| Usa Workers AI si… | Usa un modelo externo por AI Gateway si… |
| --- | --- |
| La tarea es acotada (clasificar, extraer, resumir, RAG con buen contexto). | Tus pruebas muestran que la calidad de un modelo externo concreto es necesaria (código complejo, razonamiento largo). |
| Quieres el coste más bajo por token y sin otra cuenta. | Ya tienes contrato con el proveedor. |
| Necesitas embeddings, transcripción o imágenes junto a tu Worker. | Necesitas una función específica de ese proveedor. |

Lo habitual es mezclar: modelo pequeño para el 70-90 % de las llamadas y uno grande para el resto, decidido por una ruta dinámica de AI Gateway (por plan del cliente, por tipo de tarea o por presupuesto). Ver [20](../arquitecturas/20-inferencia-ai-gateway/).

## Cómo comparar modelos sin engañarte

1. Prepara 50-100 ejemplos reales con la respuesta esperada.
2. Pásalos por 2-3 modelos con el mismo *prompt*, por AI Gateway, para tener coste y latencia de cada uno en los registros.
3. Puntúa a ciegas (o con un modelo evaluador y revisión humana de una muestra).
4. Elige el más barato que pase tu umbral. Repite cuando salgan modelos nuevos: el catálogo cambia cada mes.

## Controlar el gasto

- **Límites de gasto** por modelo, proveedor o metadato (cliente, equipo) en AI Gateway; al superarlos, bloquea o cae a un modelo más barato.
- **Caché** de respuestas idénticas (no en el gateway que usa AI Search).
- **Recorta el contexto:** el historial completo de un chat multiplica los tokens de entrada en cada turno.
- **Unified Billing** cobra un 5 % sobre los créditos; con tus propias claves no hay comisión.

Fuentes: [funciones de AI Gateway](https://developers.cloudflare.com/ai-gateway/features/), [precios de AI Gateway](https://developers.cloudflare.com/ai-gateway/reference/pricing/), [AI Search con AI Gateway](https://developers.cloudflare.com/ai-search/configuration/models/ai-gateway/).

</details>
