<!-- Copia este fichero en arquitecturas/NN-nombre-corto/README.md. Los enlaces relativos están pensados para esa ubicación. -->

[Inicio](../../README.md) › [Arquitecturas](../README.md) › [Familia](../README.md#familia) · [← anterior](../NN-anterior/) · [siguiente →](../NN-siguiente/)

# NN. Nombre de la arquitectura

<img src="../../img/iconos/naranja/workers.svg" width="24" height="24" alt="Workers" title="Workers"> <!-- un icono por producto, de img/iconos/naranja/ -->

> **En una frase:** qué problema resuelve y para quién.

![Diagrama de la arquitectura NN: nombre. Los números siguen el flujo descrito debajo del dibujo.](diagrama.svg)

**Lo esencial**

1. Entre 3 y 5 pasos del flujo, en frases cortas.

**Familia:** web y contenidos | APIs y backend | SaaS | datos y almacenamiento | tiempo real | IA | seguridad y acceso  
**Nivel:** básico | intermedio | avanzado  
**Piezas:** Workers, …  
**Framework recomendado:** [nombre](../../guias/frameworks.md#ancla)  
**Precio orientativo:** de X $/mes (MVP) a Y $/mes (escala); *Enterprise*, a medida, si aplica  
**Comprobado en la documentación oficial el:** DD-MM-AAAA

<details>
<summary><strong>Detalle</strong>: cómo funciona, escala, decisiones, seguridad, precio y código</summary>

## Cómo funciona

1. Paso a paso del flujo, en 3-6 puntos.

## Cuándo usarla y cuándo no

| Úsala si… | No la uses si… (y qué usar) |
| --- | --- |
| … | … |

## Cómo escala y sus límites

- Qué crece solo y qué tienes que diseñar tú (reparto por cliente, colas, caché).
- Los límites que te vas a encontrar primero, con su cifra y enlace.
- Qué cambias cuando llegas a cada límite.

## Opciones y decisiones

| Decisión | Opción por defecto | Cuándo cambiarla |
| --- | --- | --- |
| Almacenamiento (R2, KV, D1) | … | … |
| Base de datos (D1, Hyperdrive con Postgres, PlanetScale) | … | … |
| IA y modelos (Workers AI, AI Gateway con modelos externos) | … | … |

Guías: [almacenamiento y base de datos](../../guias/elegir-almacenamiento-y-base-de-datos.md) y [modelos de IA](../../guias/elegir-modelos-de-ia.md).

## Application security

| Capa | Qué hace aquí | Plan |
| --- | --- | --- |
| DDoS | … | Todos |
| WAF y reglas gestionadas | … | … |
| Rate limiting | … | … |
| Bots y Turnstile | … | … |
| API Shield | … | … |

Marca solo lo que es exclusivo de *Enterprise*. Más en [application security de punta a punta](../../guias/application-security.md).

## Precio: MVP, crecimiento y escala

<!-- costes:NN -->
Lo genera `python3 herramientas/costes.py`: añade los supuestos y el uso de la arquitectura en ese script y ejecútalo. No escribas las cifras a mano.
<!-- /costes:NN -->

## Código mínimo

```ts
// Lo justo para entender la pieza clave. Sin secretos ni IDs reales.
```

</details>

## Enlaces oficiales

- [Documentación](https://developers.cloudflare.com/...)
- [Reference Architecture relacionada](https://developers.cloudflare.com/reference-architecture/...)
