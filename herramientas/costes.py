#!/usr/bin/env python3
"""Calculadora de costes de las arquitecturas de referencia.

Precios de lista de Cloudflare en USD, sin impuestos, sin descuentos ni créditos.
Comprobados en las páginas oficiales el 08-12-2026 (ver FUENTES.md).

Uso:
    python3 herramientas/costes.py           # reescribe los bloques de coste en las páginas
    python3 herramientas/costes.py --check   # falla si algún bloque no está al día
    python3 herramientas/costes.py --resumen # imprime la tabla de rangos del catálogo

Cada página lleva un bloque entre <!-- costes:NN --> y <!-- /costes:NN -->.
Para cambiar un precio, cámbialo aquí y en FUENTES.md, y vuelve a ejecutar el script.
"""
import pathlib
import re
import sys

COMPROBADO = "08-12-2026"
D = "https://developers.cloudflare.com"

# clave: (precio, tamaño de la unidad en texto, incluido al mes, nombre, fuente)
# «incluido» va en las mismas unidades que el precio.
P = {
    # Workers
    "workers_base": (5.00, "mes", 0, "Cuota de Workers Paid", f"{D}/workers/platform/pricing/"),
    "workers_req": (0.30, "M peticiones", 10, "Peticiones de Workers", f"{D}/workers/platform/pricing/"),
    "workers_cpu": (0.02, "M ms de CPU", 30, "CPU de Workers", f"{D}/workers/platform/pricing/"),
    # Workers for Platforms
    "wfp_base": (25.00, "mes", 0, "Cuota de Workers for Platforms", f"{D}/cloudflare-for-platforms/workers-for-platforms/reference/pricing/"),
    "wfp_req": (0.30, "M peticiones", 20, "Peticiones (Workers for Platforms)", f"{D}/cloudflare-for-platforms/workers-for-platforms/reference/pricing/"),
    "wfp_cpu": (0.02, "M ms de CPU", 60, "CPU (Workers for Platforms)", f"{D}/cloudflare-for-platforms/workers-for-platforms/reference/pricing/"),
    "wfp_scripts": (0.02, "script", 1000, "Scripts de clientes", f"{D}/cloudflare-for-platforms/workers-for-platforms/reference/pricing/"),
    # Workflows
    "wf_steps": (0.80, "100 000 pasos", 5, "Pasos de Workflows", f"{D}/workflows/reference/pricing/"),
    "wf_gb": (0.20, "GB-mes", 1, "Estado de Workflows", f"{D}/workflows/reference/pricing/"),
    # Datos
    "kv_read": (0.50, "M lecturas", 10, "KV: lecturas", f"{D}/workers/platform/pricing/"),
    "kv_write": (5.00, "M escrituras", 1, "KV: escrituras", f"{D}/workers/platform/pricing/"),
    "kv_gb": (0.50, "GB-mes", 1, "KV: almacenamiento", f"{D}/workers/platform/pricing/"),
    "d1_read": (0.001, "M filas leídas", 25_000, "D1: filas leídas", f"{D}/d1/platform/pricing/"),
    "d1_write": (1.00, "M filas escritas", 50, "D1: filas escritas", f"{D}/d1/platform/pricing/"),
    "d1_gb": (0.75, "GB-mes", 5, "D1: almacenamiento", f"{D}/d1/platform/pricing/"),
    "r2_gb": (0.015, "GB-mes", 10, "R2: almacenamiento", f"{D}/r2/pricing/"),
    "r2_a": (4.50, "M operaciones clase A", 1, "R2: escrituras (clase A)", f"{D}/r2/pricing/"),
    "r2_b": (0.36, "M operaciones clase B", 10, "R2: lecturas (clase B)", f"{D}/r2/pricing/"),
    "do_req": (0.15, "M peticiones", 1, "Durable Objects: peticiones", f"{D}/durable-objects/platform/pricing/"),
    "do_gbs": (12.50, "M GB-s", 0.4, "Durable Objects: duración", f"{D}/durable-objects/platform/pricing/"),
    "do_write": (1.00, "M filas escritas", 50, "Durable Objects: filas escritas", f"{D}/durable-objects/platform/pricing/"),
    "do_gb": (0.20, "GB-mes", 5, "Durable Objects: almacenamiento", f"{D}/durable-objects/platform/pricing/"),
    "queues_op": (0.40, "M operaciones", 1, "Queues (3 operaciones por mensaje)", f"{D}/queues/platform/pricing/"),
    "hyperdrive": (0.00, "consultas", 0, "Hyperdrive (incluido en Workers Paid)", f"{D}/hyperdrive/platform/pricing/"),
    # Bases de datos externas facturadas por Cloudflare (precio de PlanetScale, us-east-1)
    "ps5": (5.00, "mes", 0, "PlanetScale Postgres PS-5, un nodo", "https://planetscale.com/pricing"),
    "ps5ha": (15.00, "mes", 0, "PlanetScale Postgres PS-5, alta disponibilidad", "https://planetscale.com/pricing"),
    # IA
    "ai_neuron": (0.011, "1000 neuronas", 300, "Workers AI: neuronas", f"{D}/workers-ai/platform/pricing/"),
    "glm_in": (0.060, "M tokens de entrada", 0, "glm-4.7-flash: entrada", f"{D}/workers-ai/platform/pricing/"),
    "glm_out": (0.400, "M tokens de salida", 0, "glm-4.7-flash: salida", f"{D}/workers-ai/platform/pricing/"),
    "l8_in": (0.045, "M tokens de entrada", 0, "llama-3.1-8b fp8-fast: entrada", f"{D}/workers-ai/platform/pricing/"),
    "l8_out": (0.384, "M tokens de salida", 0, "llama-3.1-8b fp8-fast: salida", f"{D}/workers-ai/platform/pricing/"),
    "gpt120_in": (0.350, "M tokens de entrada", 0, "gpt-oss-120b: entrada", f"{D}/workers-ai/platform/pricing/"),
    "gpt120_out": (0.750, "M tokens de salida", 0, "gpt-oss-120b: salida", f"{D}/workers-ai/platform/pricing/"),
    "bge_m3": (0.012, "M tokens", 0, "bge-m3: embeddings", f"{D}/workers-ai/platform/pricing/"),
    "whisper": (0.0005, "minuto de audio", 0, "Whisper: transcripción", f"{D}/workers-ai/platform/pricing/"),
    "vz_query": (0.01, "M dimensiones consultadas", 50, "Vectorize: consultas", f"{D}/vectorize/platform/pricing/"),
    "vz_store": (0.05, "100 M dimensiones guardadas", 0.1, "Vectorize: almacenamiento", f"{D}/vectorize/platform/pricing/"),
    "ais_ingest": (0.75, "M tokens indexados", 5, "AI Search: indexación", f"{D}/ai-search/platform/limits-pricing/"),
    "ais_gb": (2.00, "GB-mes", 10, "AI Search: almacenamiento", f"{D}/ai-search/platform/limits-pricing/"),
    "ais_q": (0.75, "1000 consultas semánticas", 1, "AI Search: consultas semánticas", f"{D}/ai-search/platform/limits-pricing/"),
    "aig": (0.00, "petición", 0, "AI Gateway (funciones básicas)", f"{D}/ai-gateway/reference/pricing/"),
    "aig_ub": (0.05, "$ de crédito", 0, "AI Gateway: comisión de Unified Billing (5 %)", f"{D}/ai-gateway/reference/pricing/"),
    "ext_llm": (1.00, "$ al proveedor", 0, "Modelo externo (precio del proveedor)", f"{D}/ai-gateway/reference/pricing/"),
    # Medios
    "img_tr": (0.50, "1000 transformaciones únicas", 5, "Images: transformaciones", f"{D}/images/pricing/"),
    "img_st": (5.00, "100 000 imágenes guardadas", 0, "Images: imágenes guardadas", f"{D}/images/pricing/"),
    "img_dl": (1.00, "100 000 imágenes servidas", 0, "Images: imágenes servidas", f"{D}/images/pricing/"),
    "st_st": (5.00, "1000 minutos guardados", 0, "Stream: minutos guardados", f"{D}/stream/pricing/"),
    "st_dl": (1.00, "1000 minutos servidos", 0, "Stream: minutos servidos", f"{D}/stream/pricing/"),
    # Analítica
    "pl_tr": (0.04, "GB", 50, "Pipelines: transformación SQL", f"{D}/pipelines/platform/pricing/"),
    "pl_sink": (0.06, "GB", 50, "Pipelines: escritura en Parquet o Iceberg", f"{D}/pipelines/platform/pricing/"),
    "r2sql": (0.0025, "GB escaneado", 10, "R2 SQL: datos escaneados", f"{D}/changelog/post/2026-08-03-r2-sql-billing-enabled/"),
    "obs_gb": (0.25, "GB ingerido", 50, "Workers Logs (Observability)", f"{D}/observability/pricing/"),
    # Planes de zona y complementos
    "pro": (20.00, "zona/mes (anual)", 0, "Plan Pro", "https://www.cloudflare.com/plans/"),
    "business": (200.00, "zona/mes (anual)", 0, "Plan Business", "https://www.cloudflare.com/plans/"),
    "apo": (5.00, "zona/mes", 0, "APO sobre el plan Free", f"{D}/support/third-party-software/content-management-system-cms/wordpresscom-and-cloudflare/"),
    "saas_host": (0.10, "nombre de host", 100, "Cloudflare for SaaS: hostnames de cliente", f"{D}/cloudflare-for-platforms/cloudflare-for-saas/plans/"),
    "zt_user": (7.00, "usuario/mes", 0, "Zero Trust Pay-as-you-go", "https://www.cloudflare.com/plans/zero-trust-services/"),
}

def fmt(x, dec=2):
    if abs(x - round(x)) < 1e-9 and dec == 2 and x >= 1:
        s = f"{int(round(x)):,}".replace(",", " ")
        return s
    s = f"{x:,.{dec}f}".replace(",", " ").replace(".", ",")
    if "," in s:
        s = s.rstrip("0").rstrip(",")
    return s


def incluido_txt(incl, unidad):
    """«5» de «100 000 pasos» se escribe «500 000 pasos», no «5 100 000 pasos»."""
    m = re.match(r"^([\d ]+) (.+)$", unidad)
    if m:
        return f"{fmt(incl * int(m.group(1).replace(' ', '')))} {m.group(2)}"
    return f"{fmt(incl)} {unidad}"


def precio_txt(x):
    s = f"{x:,.4f}".replace(",", " ").replace(".", ",").rstrip("0")
    entero, dec = s.split(",")
    return f"{entero},{dec.ljust(2, '0')}"


def dinero(x):
    return f"{x:,.2f}".replace(",", " ").replace(".", ",") + " $"


# Arquitecturas: supuestos y uso por escenario.
# Uso: lista de (clave, cantidad en la unidad del precio, texto del supuesto).
# «medida»: conceptos sin precio público (Enterprise), se listan como «a medida».
A = {}


def arq(nn, supuestos, mvp, crec, escala, medida=None, fuera=None):
    A[nn] = dict(supuestos=supuestos, uso={"MVP": mvp, "Crecimiento": crec, "Escala": escala}, medida=medida or {}, fuera=fuera)


W = lambda req_m, cpu_ms: [("workers_base", 1, "Workers Paid"), ("workers_req", req_m, f"{fmt(req_m)} M peticiones"), ("workers_cpu", req_m * cpu_ms, f"{cpu_ms} ms de CPU por petición")]

# 01 Web estática
arq("01", [("Tráfico", "Peticiones a Static Assets: gratis e ilimitadas"), ("Plan de zona", "Free en MVP y crecimiento; Pro cuando quieres las reglas gestionadas completas del WAF")],
    [], [], [("pro", 1, "Plan Pro en la zona")],
    fuera="Si añades lógica (formularios, API) entra Workers Paid: ver 02.")
# 02 API REST con D1
arq("02", [("Peticiones/mes", "5 M / 50 M / 500 M"), ("CPU media", "5 / 10 / 10 ms"), ("D1", "20 filas leídas y 0,2 escritas por petición; 1 / 8 / 10 GB (escala: varias bases)")],
    W(5, 5) + [("d1_read", 100, "100 M filas leídas"), ("d1_write", 1, "1 M filas escritas"), ("d1_gb", 1, "1 GB")],
    W(50, 10) + [("d1_read", 1000, "1000 M filas leídas"), ("d1_write", 10, "10 M filas escritas"), ("d1_gb", 8, "8 GB")],
    W(500, 10) + [("d1_read", 10_000, "10 000 M filas leídas"), ("d1_write", 100, "100 M filas escritas"), ("d1_gb", 40, "40 GB repartidos en 5 bases"), ("pro", 1, "Plan Pro en la zona")])
# 03 Chat y colaboración
arq("03", [("Salas", "100 / 2000 / 20 000 salas activas"), ("Mensajes", "Entrantes por WebSocket, facturados 20:1"), ("Hibernación", "Activada: el objeto no cobra duración mientras espera")],
    W(1, 2) + [("do_req", 2, "20 M mensajes entrantes / 20 + conexiones"), ("do_gbs", 0.2, "200 000 GB-s"), ("do_write", 5, "5 M filas escritas")],
    W(10, 2) + [("do_req", 20, "400 M mensajes / 20"), ("do_gbs", 2, "2 M GB-s"), ("do_write", 50, "50 M filas"), ("do_gb", 2, "2 GB")],
    W(100, 2) + [("do_req", 200, "4000 M mensajes / 20"), ("do_gbs", 20, "20 M GB-s"), ("do_write", 500, "500 M filas"), ("do_gb", 20, "20 GB"), ("pro", 1, "Plan Pro")],
    fuera="La duración depende de cuánto tiempo están despiertos los objetos: con hibernación baja mucho. Mide en staging antes de fiarte del supuesto.")
# 04 Agente con Agents SDK
arq("04", [("Conversaciones/mes", "10 000 / 100 000 / 1 M"), ("Por conversación", "10 turnos, 1500 tokens de entrada y 300 de salida por turno"), ("Modelo", "glm-4.7-flash en Workers AI")],
    W(0.2, 3) + [("do_req", 0.2, "200 000 peticiones al agente"), ("do_gbs", 0.1, "100 000 GB-s"), ("glm_in", 150, "150 M tokens de entrada"), ("glm_out", 30, "30 M tokens de salida")],
    W(2, 3) + [("do_req", 2, "2 M"), ("do_gbs", 1, "1 M GB-s"), ("do_write", 20, "20 M filas"), ("glm_in", 1500, "1500 M tokens"), ("glm_out", 300, "300 M tokens")],
    W(20, 3) + [("do_req", 20, "20 M"), ("do_gbs", 10, "10 M GB-s"), ("do_write", 200, "200 M filas"), ("do_gb", 20, "20 GB de memoria"), ("glm_in", 15_000, "15 000 M tokens"), ("glm_out", 3000, "3000 M tokens")],
    fuera="El modelo es casi todo el coste: con un modelo mayor (gpt-oss-120b) la entrada cuesta casi 6 veces más. No incluye la capa gratuita diaria de neuronas.")
# 05 Subida de ficheros
arq("05", [("Ficheros", "10 000 / 200 000 / 2 M subidas al mes"), ("Almacenamiento", "100 GB / 2 TB / 20 TB en R2 Standard"), ("Descargas", "10 / 10 / 10 por fichero subido; la salida de R2 no se cobra")],
    W(0.1, 5) + [("r2_gb", 100, "100 GB"), ("r2_a", 0.02, "subidas y metadatos"), ("r2_b", 0.1, "100 000 lecturas"), ("queues_op", 0.03, "10 000 mensajes × 3")],
    W(2, 5) + [("r2_gb", 2000, "2 TB"), ("r2_a", 0.4, "400 000 escrituras"), ("r2_b", 2, "2 M lecturas"), ("queues_op", 0.6, "200 000 mensajes × 3"), ("d1_write", 0.4, "metadatos")],
    W(20, 5) + [("r2_gb", 20_000, "20 TB"), ("r2_a", 4, "4 M escrituras"), ("r2_b", 20, "20 M lecturas"), ("queues_op", 6, "2 M mensajes × 3"), ("d1_write", 4, "metadatos"), ("pro", 1, "Plan Pro")])
# 06 API pública
arq("06", [("Peticiones/mes", "5 M / 50 M / 500 M"), ("CPU media", "5 ms"), ("Protección", "WAF, rate limiting y API Shield de la zona; JWT Validation y Advanced Rate Limiting son · *Enterprise*")],
    W(5, 5) + [("pro", 1, "Plan Pro: reglas gestionadas del WAF")],
    W(50, 5) + [("business", 1, "Plan Business")],
    W(500, 5),
    medida={"Escala": [("Plan Enterprise con API Shield completo y Advanced Rate Limiting", "a medida")]})
# 07 Panel interno con Access
arq("07", [("Personas", "10 / 40 / 150"), ("Peticiones/mes", "200 000 / 2 M / 10 M"), ("Zero Trust", "Free hasta 50 usuarios; Pay-as-you-go a 7 $/usuario")],
    W(0.2, 10), W(2, 10), W(10, 10) + [("zt_user", 150, "150 personas (se cobran todas, ver «Sin confirmar»)")])
# 08 CMS con EmDash
arq("08", [("Peticiones/mes", "500 000 / 10 M / 100 M"), ("CPU media", "5 ms (con la caché del Worker activa, menos)"), ("Medios", "5 / 50 / 500 GB en R2; transformaciones de Images 2000 / 20 000 / 200 000 únicas al mes")],
    W(0.5, 5) + [("r2_gb", 5, "5 GB de medios"), ("img_tr", 2, "2000 transformaciones")],
    W(10, 5) + [("r2_gb", 50, "50 GB"), ("img_tr", 20, "20 000 transformaciones"), ("d1_gb", 2, "2 GB de contenido"), ("pro", 1, "Plan Pro")],
    W(100, 5) + [("r2_gb", 500, "500 GB"), ("r2_b", 30, "30 M lecturas de medios"), ("img_tr", 200, "200 000 transformaciones"), ("d1_read", 5000, "5000 M filas leídas"), ("d1_gb", 4, "4 GB"), ("business", 1, "Plan Business")],
    fuera="EmDash necesita Workers Paid si usas plugins aislados (Dynamic Workers).")
# 09 WordPress con APO
arq("09", [("Hosting de WordPress", "Fuera de Cloudflare y fuera de la cuenta"), ("Plan", "Free + APO / Pro (incluye APO) / Business (incluye APO)")],
    [("apo", 1, "APO sobre el plan Free")], [("pro", 1, "Plan Pro, con APO incluido")], [("business", 1, "Plan Business, con APO incluido")],
    medida={"Escala": [("Bot Management y Enterprise si hay ataques de bots o necesitas SLA contractual", "a medida")]},
    fuera="El coste del hosting de WordPress no está incluido; con APO suele bajar porque el HTML se sirve desde la caché.")
# 10 E-commerce headless
arq("10", [("Peticiones/mes", "5 M / 50 M / 500 M (tienda y API)"), ("CPU media", "8 ms"), ("Catálogo", "D1 con lecturas cacheadas en KV; imágenes con Images sobre R2"), ("Pedidos", "5000 / 50 000 / 500 000 al mes, cada uno con un Workflow de 6 pasos")],
    W(5, 8) + [("kv_read", 5, "5 M lecturas de catálogo"), ("img_tr", 5, "5000 transformaciones"), ("wf_steps", 0.3, "30 000 pasos"), ("pro", 1, "Plan Pro")],
    W(50, 8) + [("kv_read", 50, "50 M lecturas"), ("kv_write", 0.5, "500 000 escrituras"), ("img_tr", 50, "50 000 transformaciones"), ("wf_steps", 3, "300 000 pasos"), ("r2_gb", 100, "100 GB de imágenes"), ("business", 1, "Plan Business")],
    W(500, 8) + [("kv_read", 500, "500 M lecturas"), ("kv_write", 5, "5 M escrituras"), ("img_tr", 500, "500 000 transformaciones"), ("wf_steps", 30, "3 M pasos"), ("r2_gb", 1000, "1 TB de imágenes"), ("d1_gb", 10, "10 GB")],
    medida={"Escala": [("Plan Enterprise con Bot Management y Advanced Rate Limiting", "a medida")]},
    fuera="No incluye el motor de comercio ni la pasarela de pago si son de terceros.")
# 11 Webhooks y colas
arq("11", [("Webhooks/mes", "1 M / 10 M / 100 M"), ("CPU", "2 ms en el receptor y 10 ms en el consumidor"), ("Idempotencia", "Una fila escrita en D1 por evento")],
    W(2, 6) + [("queues_op", 3, "1 M mensajes × 3"), ("d1_write", 1, "1 M filas")],
    W(20, 6) + [("queues_op", 30, "10 M × 3"), ("d1_write", 10, "10 M filas"), ("d1_gb", 2, "2 GB")],
    W(200, 6) + [("queues_op", 300, "100 M × 3"), ("d1_write", 100, "100 M filas"), ("d1_gb", 10, "10 GB"), ("pro", 1, "Plan Pro")])
# 12 Cron y jobs
arq("12", [("Ejecuciones", "Cron cada 5 min (≈ 8640 al mes) que lanza trabajos"), ("Trabajos/mes", "10 000 / 200 000 / 2 M Workflows de 5 pasos"), ("CPU", "20 ms por paso (100 ms por trabajo)")],
    W(0.06, 20) + [("wf_steps", 0.5, "50 000 pasos")],
    W(1, 20) + [("wf_steps", 10, "1 M pasos"), ("wf_gb", 2, "2 GB de estado")],
    W(10, 20) + [("wf_steps", 100, "10 M pasos"), ("wf_gb", 10, "10 GB de estado"), ("queues_op", 6, "2 M mensajes × 3")],
    fuera="Las peticiones y la CPU de los Workflows se facturan como las de Workers.")
# 13 SaaS multiinquilino
arq("13", [("Clientes (tenants)", "50 / 1000 / 10 000"), ("Peticiones/mes", "5 M / 50 M / 500 M"), ("Datos", "Una base D1 por cliente; ficheros en R2"), ("Coordinación", "Un Durable Object por cliente para cuotas y tiempo real")],
    W(5, 5) + [("d1_read", 200, "200 M filas"), ("d1_gb", 1, "1 GB en total"), ("do_req", 1, "1 M"), ("r2_gb", 20, "20 GB")],
    W(50, 5) + [("d1_read", 2000, "2000 M filas"), ("d1_write", 20, "20 M filas"), ("d1_gb", 20, "20 GB en total"), ("do_req", 10, "10 M"), ("do_gbs", 1, "1 M GB-s"), ("r2_gb", 500, "500 GB"), ("pro", 1, "Plan Pro")],
    W(500, 5) + [("d1_read", 20_000, "20 000 M filas"), ("d1_write", 200, "200 M filas"), ("d1_gb", 200, "200 GB en total"), ("do_req", 100, "100 M"), ("do_gbs", 10, "10 M GB-s"), ("r2_gb", 5000, "5 TB"), ("business", 1, "Plan Business")],
    fuera="Variante con Postgres en PlanetScale vía Hyperdrive: sumar 5 $ (PS-5) en MVP y 15 $ (PS-5 con alta disponibilidad) o más en crecimiento; Hyperdrive no cobra.")
# 14 Cloudflare for SaaS
arq("14", [("Dominios de cliente", "50 / 1000 / 20 000 hostnames"), ("Tráfico", "El de tu aplicación (ver 13); aquí solo el coste de los dominios"), ("Plan de la zona SaaS", "Pro / Pro / Business")],
    [("saas_host", 50, "50 hostnames"), ("pro", 1, "Plan Pro")],
    [("saas_host", 1000, "1000 hostnames"), ("pro", 1, "Plan Pro")],
    [("saas_host", 20_000, "20 000 hostnames"), ("business", 1, "Plan Business")],
    medida={"Escala": [("Más de 50 000 hostnames, certificados propios del cliente, hostnames comodín, apex proxying y reglas WAF por cliente · *Enterprise*", "a medida")]})
# 15 Workers for Platforms
arq("15", [("Scripts de clientes", "200 / 5000 / 50 000"), ("Peticiones/mes", "5 M / 100 M / 1000 M"), ("CPU media", "5 ms")],
    [("wfp_base", 1, "Workers for Platforms"), ("wfp_req", 5, "5 M"), ("wfp_cpu", 25, "25 M ms"), ("wfp_scripts", 200, "200 scripts")],
    [("wfp_base", 1, "Workers for Platforms"), ("wfp_req", 100, "100 M"), ("wfp_cpu", 500, "500 M ms"), ("wfp_scripts", 5000, "5000 scripts"), ("saas_host", 1000, "1000 dominios de cliente"), ("pro", 1, "Plan Pro")],
    [("wfp_base", 1, "Workers for Platforms"), ("wfp_req", 1000, "1000 M"), ("wfp_cpu", 5000, "5000 M ms"), ("wfp_scripts", 50_000, "50 000 scripts"), ("saas_host", 20_000, "20 000 dominios"), ("business", 1, "Plan Business")])
# 16 Backend de app móvil
arq("16", [("Usuarios activos/mes", "20 000 / 200 000 / 2 M"), ("Peticiones/mes", "10 M / 100 M / 1000 M"), ("CPU media", "4 ms"), ("Datos", "D1 para perfiles; KV para configuración remota; R2 para fotos")],
    W(10, 4) + [("kv_read", 10, "10 M lecturas de configuración"), ("r2_gb", 20, "20 GB")],
    W(100, 4) + [("kv_read", 100, "100 M"), ("d1_read", 5000, "5000 M filas"), ("d1_write", 50, "50 M filas"), ("r2_gb", 500, "500 GB"), ("pro", 1, "Plan Pro")],
    W(1000, 4) + [("kv_read", 1000, "1000 M"), ("d1_read", 50_000, "50 000 M filas"), ("d1_write", 500, "500 M filas"), ("r2_gb", 5000, "5 TB"), ("business", 1, "Plan Business")],
    medida={"Escala": [("JWT Validation de API Shield y Bot Management para apps móviles · *Enterprise*", "a medida")]})
# 17 Imágenes y vídeo
arq("17", [("Imágenes", "Originales en R2: 50 GB / 1 TB / 10 TB; transformaciones únicas 10 000 / 200 000 / 2 M"), ("Vídeo", "Stream: 1000 / 10 000 / 100 000 minutos guardados; 20 000 / 500 000 / 5 M minutos vistos")],
    W(1, 5) + [("r2_gb", 50, "50 GB"), ("img_tr", 10, "10 000"), ("st_st", 1, "1000 min"), ("st_dl", 20, "20 000 min")],
    W(10, 5) + [("r2_gb", 1000, "1 TB"), ("r2_a", 1, "escrituras"), ("img_tr", 200, "200 000"), ("st_st", 10, "10 000 min"), ("st_dl", 500, "500 000 min"), ("pro", 1, "Plan Pro")],
    W(100, 5) + [("r2_gb", 10_000, "10 TB"), ("r2_a", 10, "escrituras"), ("img_tr", 2000, "2 M"), ("st_st", 100, "100 000 min"), ("st_dl", 5000, "5 M min"), ("business", 1, "Plan Business")],
    fuera="Moderación con Workers AI no incluida. El vídeo es la parte cara: lo que pagas son minutos vistos.")
# 18 Analítica y logs
arq("18", [("Eventos", "10 GB / 300 GB / 3 TB al mes sin comprimir"), ("Destino", "Pipelines → R2 en Iceberg (R2 Data Catalog)"), ("Consultas", "R2 SQL: 20 GB / 500 GB / 5 TB escaneados al mes"), ("Datos guardados", "Comprimidos ≈ 1/5: 2 GB / 60 GB / 600 GB al mes, con 12 meses de retención en escala")],
    W(1, 2) + [("pl_tr", 10, "10 GB"), ("pl_sink", 10, "10 GB"), ("r2_gb", 2, "2 GB"), ("r2sql", 20, "20 GB escaneados")],
    W(30, 2) + [("pl_tr", 300, "300 GB"), ("pl_sink", 300, "300 GB"), ("r2_gb", 360, "6 meses × 60 GB"), ("r2sql", 500, "500 GB escaneados")],
    W(300, 2) + [("pl_tr", 3000, "3 TB"), ("pl_sink", 3000, "3 TB"), ("r2_gb", 7200, "12 meses × 600 GB"), ("r2sql", 5000, "5 TB escaneados")],
    fuera="R2 Data Catalog cobra aparte operaciones de catálogo y compactación (1 M operaciones y 10 GB incluidos). Workers Analytics Engine no se cobra todavía.")
# 19 RAG con AI Search
arq("19", [("Documentos", "500 / 10 000 / 100 000 (≈ 2000 tokens cada uno)"), ("Preguntas/mes", "10 000 / 200 000 / 2 M"), ("Respuesta", "glm-4.7-flash, 3000 tokens de contexto y 300 de salida por pregunta")],
    W(0.03, 10) + [("ais_ingest", 1, "1 M tokens"), ("ais_gb", 1, "1 GB"), ("ais_q", 10, "10 000 consultas"), ("glm_in", 30, "30 M"), ("glm_out", 3, "3 M")],
    W(0.6, 10) + [("ais_ingest", 20, "20 M tokens"), ("ais_gb", 5, "5 GB"), ("ais_q", 200, "200 000 consultas"), ("glm_in", 600, "600 M"), ("glm_out", 60, "60 M")],
    W(6, 10) + [("ais_ingest", 200, "200 M tokens (reindexación incluida)"), ("ais_gb", 50, "50 GB"), ("ais_q", 2000, "2 M consultas"), ("glm_in", 6000, "6000 M"), ("glm_out", 600, "600 M"), ("pro", 1, "Plan Pro")],
    fuera="Los embeddings y el reranking de AI Search van incluidos en su precio; la generación se paga aparte (aquí, Workers AI).")
# 20 Inferencia con AI Gateway
arq("20", [("Peticiones a modelos/mes", "50 000 / 1 M / 20 M"), ("Mezcla", "70 % a un modelo pequeño de Workers AI (llama-3.1-8b), 30 % a un modelo externo"), ("Tokens", "1000 de entrada y 300 de salida por petición"), ("Gasto en el proveedor externo", "15 / 300 / 6000 $ al mes, con Unified Billing")],
    W(0.05, 3) + [("l8_in", 35, "35 M"), ("l8_out", 10.5, "10,5 M"), ("ext_llm", 15, "modelo externo"), ("aig_ub", 15, "5 % sobre 15 $")],
    W(1, 3) + [("l8_in", 700, "700 M"), ("l8_out", 210, "210 M"), ("ext_llm", 300, "modelo externo"), ("aig_ub", 300, "5 % sobre 300 $")],
    W(20, 3) + [("l8_in", 14_000, "14 000 M"), ("l8_out", 4200, "4200 M"), ("ext_llm", 6000, "modelo externo"), ("aig_ub", 6000, "5 % sobre 6000 $"), ("obs_gb", 100, "100 GB de logs del gateway")],
    fuera="Con caché en AI Gateway, las respuestas repetidas no llegan al proveedor: el ahorro depende de tu tasa de aciertos. Si pagas al proveedor con tu propia clave, no hay comisión del 5 %.")
# 21 Application security completa
arq("21", [("Zona", "Una aplicación en una zona"), ("Capas", "DDoS, WAF, reglas gestionadas, rate limiting, bots, Turnstile, API Shield y client-side security"), ("Plan", "Pro / Business / Enterprise")],
    [("pro", 1, "Plan Pro")], [("business", 1, "Plan Business")], [],
    medida={"Escala": [("Plan Enterprise con Bot Management, Advanced Rate Limiting, API Shield completo y Client-Side Security Advanced", "a medida")]},
    fuera="Turnstile y la mitigación de DDoS no tienen coste adicional en ningún plan.")
# 22 Gateway de API con service bindings
arq("22", [("Peticiones/mes", "5 M / 50 M / 500 M"), ("CPU", "2 ms en el gateway + 5 ms en el servicio interno por petición"), ("Service bindings", "Sin cargo de petición adicional en los Workers internos; se paga su CPU"), ("D1", "Como la arquitectura 02")],
    W(5, 7) + [("d1_read", 100, "100 M filas leídas"), ("d1_write", 1, "1 M filas escritas"), ("d1_gb", 1, "1 GB")],
    W(50, 7) + [("d1_read", 1000, "1000 M filas leídas"), ("d1_write", 10, "10 M filas escritas"), ("d1_gb", 8, "8 GB")],
    W(500, 7) + [("d1_read", 10_000, "10 000 M filas leídas"), ("d1_write", 100, "100 M filas escritas"), ("d1_gb", 40, "40 GB repartidos en 5 bases"), ("pro", 1, "Plan Pro en la zona")],
    fuera="Partir en varios Workers no multiplica las peticiones facturadas: las llamadas por service binding no cobran petición. Sí suma la CPU de cada Worker.")


def coste(clave, uso):
    precio, _, incl, _, _ = P[clave]
    return max(0.0, uso - incl) * precio


def total(nn, esc):
    return sum(coste(k, u) for k, u, _ in A[nn]["uso"][esc])


def etiqueta(nn, esc):
    t, m = total(nn, esc), A[nn]["medida"].get(esc)
    if m and t == 0:
        return "a medida"
    return dinero(t) + (" + a medida" if m else "")


def bloque(nn):
    a = A[nn]
    out = ["**Supuestos**", "", "| Supuesto | Valor |", "| --- | --- |"]
    out += [f"| {s} | {v} |" for s, v in a["supuestos"]]
    out.append("")
    out += ["| Escenario | Total al mes |", "| --- | --- |"]
    for esc in ("MVP", "Crecimiento", "Escala"):
        out.append(f"| {esc} | **{etiqueta(nn, esc)}** |")
    for esc in ("MVP", "Crecimiento", "Escala"):
        out += ["", f"**{esc}**", "", "| Concepto | Uso | Cálculo | Coste |", "| --- | --- | --- | --- |"]
        filas = a["uso"][esc]
        if not filas and not a["medida"].get(esc):
            out.append("| Sin conceptos de pago | | | 0,00 $ |")
        for k, u, txt in filas:
            precio, unidad, incl, nombre, _ = P[k]
            if incl and u <= incl:
                calc = f"dentro de lo incluido ({incluido_txt(incl, unidad)})"
            elif incl:
                calc = f"({fmt(u)} − {fmt(incl)}) × {precio_txt(precio)} $ / {unidad}"
            elif unidad in ("mes", "zona/mes (anual)", "zona/mes", "usuario/mes") and u == 1:
                calc = f"{precio_txt(precio)} $ / {unidad}"
            else:
                calc = f"{fmt(u)} × {precio_txt(precio)} $ / {unidad}"
            out.append(f"| {nombre} | {txt} | {calc} | {dinero(coste(k, u))} |")
        for nombre, v in a["medida"].get(esc, []):
            out.append(f"| {nombre} | | | {v} |")
        out.append(f"| **Total** | | | **{etiqueta(nn, esc)}** |")
    out.append("")
    if a["fuera"]:
        out.append(f"{a['fuera']}")
        out.append("")
    out.append(f"Precios de lista comprobados el {COMPROBADO} en las páginas oficiales enlazadas en [FUENTES](../../FUENTES.md#precios-de-las-arquitecturas). En dólares, sin impuestos, sin descuentos ni créditos. Calculado con [`herramientas/costes.py`](../../herramientas/costes.py): cambia los supuestos y vuelve a ejecutarlo.")
    return "\n".join(out)


def resumen():
    filas = ["| # | MVP | Crecimiento | Escala |", "| --- | --- | --- | --- |"]
    for nn in sorted(A):
        c = [etiqueta(nn, e) for e in ("MVP", "Crecimiento", "Escala")]
        filas.append(f"| {nn} | {c[0]} | {c[1]} | {c[2]} |")
    return "\n".join(filas)


def main():
    raiz = pathlib.Path(__file__).resolve().parent.parent
    check = "--check" in sys.argv
    if "--resumen" in sys.argv:
        print(resumen())
        return 0
    mal = []
    for nn in sorted(A):
        dirs = list((raiz / "arquitecturas").glob(f"{nn}-*"))
        if not dirs:
            mal.append(f"{nn}: falta la carpeta")
            continue
        f = dirs[0] / "README.md"
        texto = f.read_text()
        pat = re.compile(rf"(<!-- costes:{nn} -->)(.*?)(<!-- /costes:{nn} -->)", re.S)
        if not pat.search(texto):
            mal.append(f"{nn}: falta el bloque <!-- costes:{nn} -->")
            continue
        nuevo = pat.sub(lambda m: m.group(1) + "\n" + bloque(nn) + "\n" + m.group(3), texto)
        if nuevo != texto:
            if check:
                mal.append(f"{nn}: el bloque de costes no está al día")
            else:
                f.write_text(nuevo)
    for m in mal:
        print(m)
    return 1 if (mal and check) or any("falta" in m for m in mal) else 0


if __name__ == "__main__":
    sys.exit(main())
