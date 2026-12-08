# Antipatrones habituales en Workers

> **En una frase:** Los errores más habituales al programar Workers y qué hacer en su lugar.

```mermaid
flowchart LR
    E["Error habitual"] --> P["Qué problema causa"]
    P --> H["Qué hacer en su lugar"]
```

**Qué es y para qué sirve.** Un [Worker](../CONCEPTOS.md#worker) no es un servidor: puede atender muchas peticiones en el mismo proceso y no guarda nada entre una y otra de forma fiable. Muchos errores vienen de programarlo como si lo fuera; aquí están los más comunes y su arreglo.

**Lo esencial**

1. No guardes datos de una petición en variables globales.
2. Espera siempre a las promesas (await o waitUntil).
3. No llames a tus Workers por su URL pública.
4. Secretos con wrangler secret, nunca en vars.

Errores que se repiten y cómo evitarlos. Comprobado en la documentación oficial el **07-12-2026**; fuente principal: [Workers Best Practices](https://developers.cloudflare.com/workers/best-practices/workers-best-practices/).

<details>
<summary><strong>Detalle</strong>: paso a paso, API, Terraform, excepciones y casos límite</summary>

## 1. Estado de la petición en variables globales

**Problema.** Los isolates se reutilizan entre peticiones: una variable global con datos de un usuario puede acabar en la respuesta de otro.
**Haz.** Pasa los datos por argumentos (o `c.set()` en Hono). Globales solo para cosas inmutables o cachés deliberadas, como un JWKS.

## 2. Promesas flotantes

**Problema.** Una promesa sin `await` ni `ctx.waitUntil()` puede no ejecutarse o fallar en silencio cuando termina la respuesta.
**Haz.** `await` o `ctx.waitUntil()` (que extiende hasta 30 s tras la respuesta). No desestructures `ctx` (da «Illegal invocation»). Activa [`no-floating-promises`](https://typescript-eslint.io/rules/no-floating-promises/).

## 3. No hacer streaming

**Problema.** `await response.text()` o `.json()` de un cuerpo grande agota los 128 MB de memoria.
**Haz.** Devuelve `new Response(upstream.body)`, usa `TransformStream` y limita el tamaño de lo que sí lees entero.

## 4. Ignorar los límites de CPU y subrequests

**Problema.** 10 ms de CPU en Workers Free; 30 s por defecto en Paid (hasta 5 min con `limits.cpu_ms`). Subrequests: 50 en Free, 10 000 por defecto en Paid (configurable con `limits.subrequests`). Como mucho 6 conexiones simultáneas esperando cabeceras.
**Haz.** El trabajo largo, a Queues o Workflows; usa los bindings (no la API REST) para R2, KV y D1. Ver [límites](limites.md).

## 5. `fetch()` a la URL pública de tus propios Workers

**Problema.** Error 1042 en la misma zona y se salta el WAF del destino.
**Haz.** Service binding con RPC. Ver [Workers que se llaman entre sí](workers-que-se-llaman.md).

## 6. `passThroughOnException()` como gestión de errores

**Problema.** Oculta los fallos enviando la petición al origen.
**Haz.** `try/catch` y errores JSON uniformes.

## 7. `Math.random()` para tokens y `===` para comparar secretos

**Haz.** `crypto.randomUUID()` / `crypto.getRandomValues()` y comparación en tiempo constante (`crypto.subtle.timingSafeEqual`).

## 8. Cliente de Hyperdrive global

**Haz.** Un cliente por petición; Hyperdrive ya mantiene el pool.

## 9. Confiar en el widget de Turnstile sin validar

**Haz.** Valida siempre el token en el servidor con `siteverify` y comprueba `success`, `hostname` y `action`. El token caduca a los 300 s y vale una sola vez. Fuente: [Turnstile: server-side validation](https://developers.cloudflare.com/turnstile/get-started/server-side-validation/).

## 10. Rate limiting por IP en el binding

**Haz.** Usa como clave la API key, el usuario o el tenant. Ver [APIs, sección 6](apis.md#6-rate-limiting-en-el-código-y-en-la-zona).

## 11. Dejar `workers_dev` y `preview_urls` sin fijar

**Haz.** Ponlos a `false` explícitamente en producción. Ver la [checklist](worker-en-produccion.md#1-dominio-propio-en-lugar-de-workersdev).

## 12. Secretos en `vars`

**Haz.** `wrangler secret put` y `secrets.required`. Ver la [checklist, punto 3](worker-en-produccion.md#3-secretos-con-wrangler-secret-nunca-en-vars).

</details>
