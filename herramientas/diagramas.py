"""Genera arquitecturas/NN-*/diagrama.svg al estilo de la Reference Architecture de Cloudflare.

Cada diagrama es un SVG autocontenido (sin scripts ni fuentes externas, fondo blanco) con:
la red de Cloudflare como contenedor discontinuo, cajas de producto con su icono,
el usuario y los orígenes fuera, el flujo numerado y la leyenda de pasos debajo.

Iconos: img/iconos/producto (cloudflare/cloudflare-docs, CC BY 4.0, recoloreados)
e img/iconos/genericos (Lucide, ISC).

Uso: python3 herramientas/diagramas.py          # escribe los 21 SVG
     python3 herramientas/diagramas.py --check  # falla si alguno no está al día
"""
import html
import pathlib
import re
import sys

R = pathlib.Path(__file__).resolve().parent.parent
e = html.escape

NARANJA, NARANJA2, TINTE = "#F6821F", "#C4600A", "#FFF8F1"
TINTA, GRIS, LINEA = "#1D1D1F", "#5F6368", "#55555A"
FUENTE = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
CW, RH, NW, NH, PX, PY = 246, 118, 210, 74, 32, 92

# Nodo: (id, rótulo, detalle, icono, columna, fila, tipo)  tipo: cli (fuera) | cf (dentro) | ext (fuera, discontinuo)
# Icono: nombre de producto (img/iconos/producto) o "g:nombre" (img/iconos/genericos)
# Flecha: (origen, destino, paso, asíncrona)
A = {}


def arq(nn, titulo, nodos, flechas, pasos):
    A[nn] = dict(titulo=titulo, nodos=nodos, flechas=flechas, pasos=pasos)


arq("01", "Web estática con Workers Static Assets",
    [("dev", "Developer", "npm run build y despliegue", "g:laptop", 0, 1, "cli"),
     ("u", "Visitante", "Navegador", "g:user", 0, 0, "cli"),
     ("z", "Zona", "DNS, TLS y caché", "dns", 1, 0, "cf"),
     ("sa", "Static Assets", "HTML, CSS, JS e imágenes", "cache", 2, 0, "cf"),
     ("w", "Worker", "API, redirecciones, auth", "workers", 2, 1, "cf")],
    [("dev", "sa", 1, True), ("u", "z", 2, False), ("z", "sa", 3, False), ("z", "w", 4, False)],
    ["Despliegas: la carpeta compilada sube como Static Assets junto al Worker.",
     "El visitante llega a tu dominio; DNS, TLS y caché se resuelven en la zona.",
     "Si la ruta es un fichero, se sirve sin ejecutar el Worker y sin coste.",
     "Si no (o con run_worker_first), se ejecuta el Worker: API, redirecciones o autenticación."])

arq("02", "API con Workers y D1",
    [("u", "App o cliente", "Llama a api.example.com", "g:app-window", 0, 0, "cli"),
     ("z", "Zona", "WAF y rate limiting", "waf", 1, 0, "cf"),
     ("w", "Worker", "Valida, autentica, consulta", "workers", 2, 0, "cf"),
     ("p", "D1 primaria", "Escrituras", "d1", 3, 0, "cf"),
     ("r", "Réplicas de lectura", "Sessions API", "d1", 3, 1, "cf")],
    [("u", "z", 1, False), ("z", "w", 2, False), ("w", "p", 3, False), ("w", "r", 4, False)],
    ["La petición entra por un Custom Domain de tu zona.",
     "WAF y rate limiting filtran antes de ejecutar el Worker.",
     "El Worker valida, autentica y escribe en la primaria con consultas preparadas.",
     "Con replicación de lectura, las lecturas van a réplicas cercanas sin perder la coherencia de la sesión."])

arq("03", "Chat y colaboración en tiempo real",
    [("u", "Personas de la sala", "WebSocket", "g:users", 0, 0, "cli"),
     ("z", "Zona", "WAF y rate limiting", "waf", 1, 0, "cf"),
     ("w", "Worker", "Upgrade y autenticación", "workers", 2, 0, "cf"),
     ("do", "Durable Object", "Uno por sala: idFromName", "durable-objects", 3, 0, "cf"),
     ("sql", "SQLite de la sala", "Historial y estado", "durable-objects", 3, 1, "cf")],
    [("u", "z", 1, False), ("z", "w", 2, False), ("w", "do", 3, False), ("do", "sql", 4, False)],
    ["Cada persona abre un WebSocket con la sala; la zona filtra.",
     "El Worker autentica antes de aceptar la conexión.",
     "Envía el upgrade al Durable Object de la sala: todos llegan al mismo objeto, que difunde los mensajes.",
     "Guarda el historial en su SQLite; sin mensajes, hiberna y no cobra duración."])

arq("04", "Agente de IA con Agents SDK",
    [("u", "Usuario", "useAgent (React)", "g:user", 0, 0, "cli"),
     ("w", "Worker", "routeAgentRequest()", "workers", 1, 0, "cf"),
     ("ag", "Agente", "Una instancia por usuario", "agents", 2, 0, "cf"),
     ("sql", "Memoria del agente", "this.sql y setState()", "durable-objects", 2, 1, "cf"),
     ("gw", "AI Gateway", "Registros y límites", "ai-gateway", 3, 0, "cf"),
     ("ai", "Workers AI", "Modelo", "workers-ai", 3, 1, "cf")],
    [("u", "w", 1, False), ("w", "ag", 2, False), ("ag", "sql", 3, False), ("ag", "gw", 4, False), ("gw", "ai", 4, False)],
    ["El cliente se conecta con useAgent y recibe el estado en tiempo real.",
     "routeAgentRequest() lleva la petición a la instancia de ese usuario.",
     "El agente guarda memoria en su SQLite y programa tareas con schedule().",
     "Llama al modelo de Workers AI (o a uno externo) a través de AI Gateway."])

arq("05", "Subida de ficheros con R2 y Queues",
    [("u", "App o navegador", "Sube ficheros", "g:laptop", 0, 0, "cli"),
     ("w", "Worker de la API", "Valida y firma la URL", "workers", 1, 0, "cf"),
     ("d1", "D1", "Pendiente → listo", "d1", 2, 0, "cf"),
     ("r2", "R2", "Bucket de subidas", "r2", 1, 1, "cf"),
     ("q", "Queue", "Eventos object-create", "queues", 2, 1, "cf"),
     ("c", "Worker consumidor", "Miniatura y validación", "workers", 3, 1, "cf")],
    [("u", "w", 1, False), ("w", "d1", 2, False), ("u", "r2", 3, False), ("r2", "q", 4, True),
     ("q", "c", 5, True), ("c", "d1", 6, False)],
    ["La app pide permiso para subir; el Worker valida tipo y tamaño.",
     "Crea el registro «pendiente» en D1 y devuelve una URL firmada de corta duración.",
     "La app sube el fichero directamente a R2: el Worker no toca los bytes.",
     "R2 avisa del objeto nuevo a una cola.",
     "El consumidor recibe los eventos en lotes y procesa cada fichero.",
     "Marca el registro como «listo»; lo que falla repetidamente va a la cola de fallidos."])

arq("06", "API pública con API Shield",
    [("u", "Clientes y socios", "Clave de API o certificado", "g:app-window", 0, 0, "cli"),
     ("z", "Zona", "WAF y rate limiting por IP", "waf", 1, 0, "cf"),
     ("api", "API Shield", "Endpoints, esquema, mTLS", "api-shield", 2, 0, "cf"),
     ("w", "Worker", "Clave y cuota por cliente", "workers", 3, 0, "cf"),
     ("kv", "KV", "Claves de API", "kv", 2, 1, "cf"),
     ("d1", "D1", "Datos", "d1", 3, 1, "cf")],
    [("u", "z", 1, False), ("z", "api", 2, False), ("api", "w", 3, False), ("w", "kv", 4, False), ("w", "d1", 5, False)],
    ["Las peticiones entran por un Custom Domain; la zona aplica WAF y rate limiting por IP.",
     "API Shield comprueba el endpoint, el esquema OpenAPI y, en rutas de socios, el certificado (mTLS).",
     "El Worker solo recibe lo que pasó los filtros.",
     "Valida la clave de API y aplica la cuota del cliente con el binding de Rate Limiting.",
     "Lee y escribe en D1."])

arq("07", "Panel interno detrás de Access",
    [("eq", "Equipo", "Navegador con IdP y MFA", "g:users", 0, 0, "cli"),
     ("maq", "Máquinas", "Service token", "g:server", 0, 1, "cli"),
     ("ac", "Access", "Identidad y políticas", "access", 1, 0, "cf"),
     ("w", "Worker del panel", "Valida el JWT de Access", "workers", 2, 0, "cf"),
     ("wi", "Worker interno", "Sin URL pública", "workers", 3, 0, "cf"),
     ("d1", "D1", "Datos del panel", "d1", 2, 1, "cf")],
    [("eq", "ac", 1, False), ("maq", "ac", 2, False), ("ac", "w", 3, False), ("w", "wi", 4, False), ("w", "d1", 5, False)],
    ["Las personas pasan por Access: identidad del IdP con MFA y grupo permitido.",
     "Las máquinas presentan su service token.",
     "Access añade su JWT; el Worker lo valida y distingue persona de máquina.",
     "Lo sensible lo hace un Worker interno por service binding, sin URL pública.",
     "Los datos del panel viven en D1."])

arq("08", "Gestor de contenidos con EmDash",
    [("u", "Visitantes y editores", "Web y panel", "g:users", 0, 0, "cli"),
     ("mcp", "Agente", "Servidor MCP del sitio", "g:bot", 0, 1, "cli"),
     ("w", "Worker", "Astro + EmDash", "workers", 1, 0, "cf"),
     ("d1", "D1", "Entradas, usuarios, ajustes", "d1", 2, 0, "cf"),
     ("img", "Images", "Redimensiona al servir", "images", 1, 1, "cf"),
     ("r2", "R2", "Medios", "r2", 2, 1, "cf"),
     ("cr", "Cron Trigger", "Publicación programada", "g:clock", 3, 0, "cf")],
    [("u", "w", 1, False), ("w", "d1", 2, False), ("w", "r2", 2, False), ("w", "img", 3, False),
     ("img", "r2", None, False), ("cr", "w", 4, True), ("mcp", "w", 5, False)],
    ["Visitantes y editores llegan al Worker; el front y el panel compilados salen de Static Assets.",
     "Entradas, usuarios y ajustes en D1; medios en R2 (sesiones en KV).",
     "Images redimensiona los medios al servirlos.",
     "Un Cron Trigger publica lo programado y lanza tareas de plugins.",
     "Un agente puede redactar y programar contenido por el servidor MCP."])

arq("09", "WordPress con APO",
    [("u", "Visitante", "Navegador", "g:user", 0, 0, "cli"),
     ("ed", "Editores", "Panel de WordPress", "g:users", 0, 1, "cli"),
     ("z", "Zona", "DDoS, WAF y bots", "waf", 1, 0, "cf"),
     ("apo", "APO", "HTML en la caché", "automatic-platform-optimization", 2, 0, "cf"),
     ("ac", "Access", "Protege /wp-admin", "access", 1, 1, "cf"),
     ("org", "Hosting de WordPress", "Origen con el plugin", "g:server", 3, 0, "ext")],
    [("u", "z", 1, False), ("z", "apo", 2, False), ("apo", "org", 3, False), ("org", "apo", 4, True),
     ("ed", "ac", 5, False), ("ac", "org", None, False)],
    ["DDoS, WAF y bots filtran en la zona antes de nada.",
     "APO busca el HTML en la caché de Cloudflare; si está, responde sin tocar el hosting.",
     "Si no está (primera visita, sesión, carrito), va al origen y se cachea si se puede.",
     "Al publicar, el plugin purga la caché de las páginas afectadas.",
     "El panel de WordPress queda detrás de Access."])

arq("10", "Tienda online headless",
    [("u", "Comprador", "Navegador o app", "g:user", 0, 0, "cli"),
     ("w", "Worker", "Páginas, API y Turnstile", "workers", 1, 0, "cf"),
     ("kv", "KV", "Catálogo (copia de D1)", "kv", 2, 0, "cf"),
     ("d1", "D1", "Carrito, pedidos, catálogo", "d1", 2, 1, "cf"),
     ("rec", "Worker receptor", "Verifica la firma", "workers", 3, 0, "cf"),
     ("wf", "Workflow del pedido", "Pago, stock, factura, correo", "workflows", 3, 1, "cf"),
     ("pas", "Pasarela de pago", "Checkout y webhook", "g:credit-card", 4, 0, "ext")],
    [("u", "w", 1, False), ("w", "kv", 2, False), ("w", "d1", 3, False), ("w", "pas", 4, False),
     ("pas", "rec", 5, True), ("rec", "wf", 6, True), ("wf", "d1", 7, False)],
    ["Páginas y API en el Worker; los estáticos salen de Static Assets, sin coste.",
     "Las fichas de producto se leen de KV, copia del catálogo de D1.",
     "Carrito y pedidos en D1.",
     "En el checkout, Turnstile valida a la persona y el Worker crea la sesión de pago.",
     "La pasarela avisa por webhook; el receptor verifica la firma y responde rápido.",
     "Un Workflow por pedido confirma el pago, descuenta stock, factura y envía el correo.",
     "El Workflow actualiza el pedido en D1."])

arq("11", "Webhooks y colas",
    [("p", "Servicio externo", "Pagos, repositorio, CRM", "g:globe", 0, 0, "ext"),
     ("z", "Zona", "WAF y rate limiting", "waf", 1, 0, "cf"),
     ("r", "Worker receptor", "Verifica HMAC, responde 202", "workers", 2, 0, "cf"),
     ("q", "Queue", "Eventos", "queues", 3, 0, "cf"),
     ("c", "Worker consumidor", "Idempotente, por lotes", "workers", 3, 1, "cf"),
     ("d1", "D1", "IDs procesados", "d1", 2, 1, "cf"),
     ("dlq", "Cola de fallidos", "Revisión manual", "queues", 4, 1, "cf"),
     ("wf", "Workflow", "Procesos largos", "workflows", 3, 2, "cf")],
    [("p", "z", 1, False), ("z", "r", 2, False), ("r", "q", 3, True), ("q", "c", 4, True),
     ("c", "d1", 4, False), ("c", "dlq", 5, True), ("c", "wf", 6, True)],
    ["El servicio externo llama a tu URL de webhooks; la zona aplica WAF y rate limiting.",
     "El receptor comprueba la firma HMAC en tiempo constante; si no cuadra, 401.",
     "Si cuadra, encola el cuerpo y responde 202 sin esperar al proceso.",
     "El consumidor recibe lotes y comprueba en D1 si el evento ya se procesó.",
     "Tras los reintentos, lo que sigue fallando va a la cola de fallidos.",
     "Lo largo o de varios pasos se lanza como Workflow."])

arq("12", "Tareas programadas y trabajos largos",
    [("cr", "Cron Trigger", "triggers.crons", "g:clock", 1, 0, "cf"),
     ("w", "Worker", "scheduled(): qué toca hoy", "workers", 2, 0, "cf"),
     ("d1", "D1", "Clientes y estado", "d1", 3, 0, "cf"),
     ("q", "Queue", "Trabajos cortos y masivos", "queues", 1, 1, "cf"),
     ("wf", "Workflow", "Una instancia por trabajo", "workflows", 2, 1, "cf"),
     ("st", "Pasos", "step.do, sleep, waitForEvent", "workflows", 3, 1, "cf"),
     ("ext", "API externa", "Facturación, correo", "g:globe", 4, 1, "ext")],
    [("cr", "w", 1, True), ("w", "d1", 2, False), ("w", "wf", 3, False), ("wf", "st", 4, False),
     ("st", "ext", 5, False), ("w", "q", 6, True)],
    ["El Cron Trigger despierta al Worker a la hora fijada (o el Workflow, con schedules).",
     "scheduled() consulta en D1 qué toca hoy.",
     "Crea las instancias del Workflow en lotes con createBatch().",
     "Cada instancia ejecuta pasos con reintentos; las esperas no consumen CPU.",
     "Los pasos llaman a servicios externos; si uno falla, solo se repite ese paso.",
     "Para muchos trabajos cortos, el Worker los reparte por una cola."])

arq("13", "SaaS multiinquilino",
    [("u", "Usuarios del cliente", "acme.app.example.com", "g:users", 0, 0, "cli"),
     ("z", "Zona", "WAF y rate limiting", "waf", 1, 0, "cf"),
     ("w", "Worker", "App y API", "workers", 2, 0, "cf"),
     ("kv", "KV", "Hostname → cliente", "kv", 3, 0, "cf"),
     ("do", "Durable Object", "Uno por cliente: cuotas", "durable-objects", 3, 1, "cf"),
     ("d1", "D1 del cliente", "Una base por cliente", "d1", 2, 1, "cf"),
     ("r2", "R2", "Prefijo por cliente", "r2", 1, 1, "cf")],
    [("u", "z", 1, False), ("z", "w", None, False), ("w", "kv", 2, False), ("w", "do", 3, False),
     ("w", "d1", 4, False), ("w", "r2", 5, False)],
    ["La petición llega por el dominio del cliente; la zona filtra.",
     "El Worker resuelve el cliente por el hostname o el token (KV, copia de la base de control).",
     "El Durable Object del cliente comprueba cuota y plan sin carreras entre peticiones.",
     "Consulta la base D1 de ese cliente.",
     "Los ficheros van a R2 con el prefijo del cliente y URLs firmadas."])

arq("14", "Dominios de cliente con Cloudflare for SaaS",
    [("cu", "Visitantes del cliente", "tienda.cliente.com", "g:users", 0, 0, "cli"),
     ("dns", "DNS del cliente", "CNAME a tu zona", "g:globe", 0, 1, "ext"),
     ("bk", "Tu backend", "Crea hostnames por API", "g:server", 0, 2, "ext"),
     ("sfs", "Cloudflare for SaaS", "Hostname y certificado", "cloudflare-for-platforms", 1, 0, "cf"),
     ("z", "Tu zona", "WAF, caché y reglas", "waf", 2, 0, "cf"),
     ("w", "Worker", "Resuelve el cliente", "workers", 3, 0, "cf"),
     ("ssl", "Certificados", "Emisión y renovación", "ssl", 1, 1, "cf")],
    [("dns", "sfs", 1, False), ("bk", "ssl", 2, False), ("cu", "sfs", 3, False), ("sfs", "z", 4, False), ("z", "w", 5, False)],
    ["El cliente apunta su dominio con un CNAME a tu zona de SaaS.",
     "Tu backend crea el custom hostname por API; Cloudflare valida el dominio y emite el certificado.",
     "Las visitas a tienda.cliente.com llegan a tu zona.",
     "WAF, caché, reglas y Workers se aplican igual que en tus dominios.",
     "El Worker lee el hostname y resuelve el cliente (arquitectura 13)."])

arq("15", "Plataforma programable con Workers for Platforms",
    [("u", "Usuarios finales", "Apps de tus clientes", "g:users", 0, 0, "cli"),
     ("plat", "Tu plataforma", "Sube código por API", "g:laptop", 0, 1, "cli"),
     ("dw", "Worker de despacho", "Autentica y elige script", "workers", 1, 0, "cf"),
     ("ns", "Espacio de despacho", "Scripts de cada cliente", "cloudflare-for-platforms", 2, 0, "cf"),
     ("cs", "Script del cliente", "Aislado, con límites", "workers", 3, 0, "cf"),
     ("bind", "Recursos del cliente", "Su D1, KV y R2", "d1", 2, 1, "cf"),
     ("eg", "Worker de salida", "Filtra llamadas a Internet", "workers", 3, 1, "cf"),
     ("inet", "Internet", "APIs de terceros", "g:globe", 4, 1, "ext")],
    [("plat", "ns", 1, True), ("u", "dw", 2, False), ("dw", "ns", 3, False), ("ns", "cs", 3, False),
     ("cs", "bind", 4, False), ("cs", "eg", 5, False), ("eg", "inet", 5, False)],
    ["Tu plataforma sube el código de cada cliente por API, con sus bindings.",
     "Las peticiones llegan al Worker de despacho (con dominios de cliente si usas la arquitectura 14).",
     "El despacho autentica, resuelve el cliente y ejecuta su script con límites de CPU.",
     "El script se ejecuta aislado y solo ve sus propios recursos.",
     "Sus llamadas a Internet pasan por el Worker de salida, que bloquea o registra."])

arq("16", "Backend de app móvil",
    [("app", "App móvil", "iOS y Android", "g:smartphone", 0, 0, "cli"),
     ("idp", "Proveedor de identidad", "Login y token", "g:globe", 0, 1, "ext"),
     ("z", "Zona", "WAF y API Shield", "api-shield", 1, 0, "cf"),
     ("w", "Worker de la API", "Verifica token y límites", "workers", 2, 0, "cf"),
     ("d1", "D1", "Datos de usuario", "d1", 3, 0, "cf"),
     ("r2", "R2", "Fotos con URL firmada", "r2", 1, 1, "cf"),
     ("kv", "KV", "Configuración remota", "kv", 2, 1, "cf"),
     ("q", "Queue", "Notificaciones", "queues", 3, 1, "cf"),
     ("push", "Servicio de push", "Apple o Google", "g:bell", 4, 1, "ext")],
    [("app", "idp", 1, False), ("app", "z", 2, False), ("z", "w", 2, False), ("w", "d1", 3, False),
     ("w", "kv", 3, False), ("app", "r2", 4, False), ("w", "q", 5, True), ("q", "push", 5, True)],
    ["La app inicia sesión en el proveedor de identidad y recibe un token.",
     "Cada llamada pasa por la zona; el Worker verifica el token y aplica límites.",
     "Datos de usuario en D1; configuración remota (versión mínima, flags) en KV.",
     "Las fotos suben directas a R2 con una URL firmada.",
     "Las notificaciones salen por una cola hacia el servicio de push."])

arq("17", "Imágenes y vídeo",
    [("app", "App y web", "Suben y muestran", "g:app-window", 0, 0, "cli"),
     ("live", "Emisor en directo", "RTMP, SRT o WebRTC", "g:video", 0, 1, "cli"),
     ("w", "Worker", "URLs de subida", "workers", 1, 0, "cf"),
     ("r2", "R2", "Originales", "r2", 2, 0, "cf"),
     ("img", "Images", "Tamaño y formato al vuelo", "images", 3, 0, "cf"),
     ("st", "Stream", "Codifica y sirve HLS/DASH", "stream", 2, 1, "cf"),
     ("ver", "Espectadores", "Cualquier pantalla", "g:users", 4, 0, "cli")],
    [("app", "w", 1, False), ("w", "r2", 1, False), ("r2", "img", 2, False), ("img", "ver", 3, False),
     ("w", "st", 4, False), ("live", "st", 5, False), ("st", "ver", 6, False)],
    ["La app pide una URL firmada al Worker y sube el original a R2.",
     "Images transforma el original al tamaño y formato pedidos; la caché guarda el resultado.",
     "Cada pantalla recibe la versión adecuada.",
     "Para vídeo, el Worker pide a Stream una URL de subida directa; la codificación no se cobra.",
     "Los directos entran por RTMP, SRT o WebRTC.",
     "El reproductor recibe HLS o DASH adaptativo, con tokens firmados si es privado."])

arq("18", "Analítica de eventos y logs",
    [("src", "Apps y servicios", "Eventos", "g:app-window", 0, 0, "cli"),
     ("w", "Worker", "env.EVENTOS.send()", "workers", 1, 0, "cf"),
     ("pl", "Pipelines", "Stream, SQL y sink", "pipelines", 2, 0, "cf"),
     ("cat", "R2 Data Catalog", "Tablas Iceberg en R2", "r2-data-catalog", 3, 0, "cf"),
     ("ae", "Analytics Engine", "Paneles casi en tiempo real", "analytics", 1, 1, "cf"),
     ("lp", "Logpush", "Logs HTTP, firewall, Workers", "logs", 2, 1, "cf"),
     ("sql", "R2 SQL", "Consultas por GB escaneado", "r2-sql", 3, 1, "cf"),
     ("an", "Analistas", "R2 SQL o motor Iceberg", "g:users", 4, 1, "cli")],
    [("src", "w", 1, False), ("w", "pl", 2, False), ("pl", "cat", 3, False), ("an", "sql", 4, False),
     ("sql", "cat", 4, False), ("w", "ae", 5, False), ("lp", "cat", 6, True)],
    ["Apps y servicios envían eventos al Worker (o por HTTP directo a Pipelines).",
     "El Worker los manda a la stream de Pipelines; la entrada no se cobra.",
     "Pipelines transforma con SQL y escribe Parquet en tablas Iceberg de R2 Data Catalog.",
     "Se consulta con R2 SQL o con cualquier motor compatible con Iceberg.",
     "Para paneles casi en tiempo real, el Worker escribe en Workers Analytics Engine.",
     "Logpush guarda en R2 los logs HTTP, de firewall y de Workers."])

arq("19", "Asistente sobre tus documentos con AI Search",
    [("u", "Usuario", "Pregunta", "g:user", 0, 0, "cli"),
     ("w", "Worker", "search() o chatCompletions()", "workers", 1, 0, "cf"),
     ("ais", "AI Search", "Trozos y embeddings", "ai-search", 2, 0, "cf"),
     ("gw", "AI Gateway", "Registros, caché, límites", "ai-gateway", 3, 0, "cf"),
     ("ai", "Workers AI", "Modelo de respuesta", "workers-ai", 3, 1, "cf"),
     ("src", "Fuentes", "Web, R2, D1 o Items API", "r2", 2, 1, "cf")],
    [("src", "ais", 1, True), ("u", "w", 2, False), ("w", "ais", 3, False), ("ais", "gw", 4, False),
     ("gw", "ai", 4, False), ("w", "u", 5, False)],
    ["AI Search indexa la fuente: rastrea la web, sincroniza R2 o D1, o recibe ficheros.",
     "El usuario pregunta; el Worker llama a AI Search.",
     "AI Search busca los fragmentos más relevantes (semántica, texto o híbrida).",
     "Genera la respuesta con el modelo indicado, pasando por AI Gateway.",
     "El Worker devuelve la respuesta con las citas de sus fuentes."])

arq("20", "Inferencia con Workers AI y AI Gateway",
    [("app", "App o agente", "Tu producto", "g:app-window", 0, 0, "cli"),
     ("w", "Worker", "Binding AI o createAI", "workers", 1, 0, "cf"),
     ("gw", "AI Gateway", "Caché, límites y rutas", "ai-gateway", 2, 0, "cf"),
     ("ai", "Workers AI", "Modelos en Cloudflare", "workers-ai", 3, 0, "cf"),
     ("gr", "Guardrails y DLP", "Revisan entrada y salida", "security", 2, 1, "cf"),
     ("lg", "Workers Logs", "Coste y latencia por llamada", "logs", 1, 1, "cf"),
     ("ext", "Proveedores externos", "BYOK o Unified Billing", "g:globe", 4, 1, "ext")],
    [("app", "w", 1, False), ("w", "gw", 2, False), ("gw", "gr", 3, False), ("gw", "ai", 4, False),
     ("gw", "ext", 4, False), ("gw", "lg", 5, True)],
    ["La app llama a tu Worker.",
     "El Worker llama al modelo indicando el gateway (o con createAI y modelos de respaldo).",
     "Guardrails y DLP revisan preguntas y respuestas.",
     "El gateway responde de caché o enruta al modelo según tus reglas: plan, porcentaje o presupuesto.",
     "Cada llamada queda registrada con su coste y su latencia."])

arq("21", "Application security completa",
    [("u", "Visitantes, bots y APIs", "Todo el tráfico", "g:users", 0, 0, "cli"),
     ("dd", "DDoS", "Siempre activo", "ddos-protection", 1, 0, "cf"),
     ("waf", "WAF", "Propias, rate limiting, gestionadas", "waf", 2, 0, "cf"),
     ("bot", "Bots y Turnstile", "Puntuación y desafíos", "bots", 3, 0, "cf"),
     ("api", "API Shield", "Esquema, JWT, mTLS", "api-shield", 3, 1, "cf"),
     ("w", "Workers", "Tu aplicación", "workers", 2, 1, "cf"),
     ("csp", "Client-side security", "Scripts del navegador", "client-side-security", 1, 1, "cf"),
     ("tun", "Tunnel", "Sin puertos abiertos", "tunnel", 3, 2, "cf"),
     ("org", "Tu servidor", "Origen", "g:server", 4, 2, "ext")],
    [("u", "dd", 1, False), ("dd", "waf", 2, False), ("waf", "bot", 3, False), ("bot", "api", 4, False),
     ("api", "w", 5, False), ("api", "tun", 5, False), ("tun", "org", 5, False), ("csp", "u", 6, False)],
    ["DDoS: mitigación en todos los planes, sin configuración.",
     "WAF: reglas propias, rate limiting y reglas gestionadas, en ese orden.",
     "Bots y Turnstile: del interruptor a la puntuación por petición (Bot Management, Enterprise).",
     "API Shield: endpoints y esquema OpenAPI; JWT Validation (Enterprise) o mTLS.",
     "El origen solo se alcanza por la zona: Workers con workers.dev cerrado, o servidor detrás de Tunnel.",
     "Client-side security vigila los scripts y las conexiones de tus páginas en el navegador."])

arq("22", "Gateway de API con service bindings",
    [("u", "Clientes", "Apps y socios", "g:app-window", 0, 0, "cli"),
     ("z", "Zona", "WAF, bots, TLS, rate limiting", "waf", 1, 0, "cf"),
     ("gw", "Worker gateway", "Custom Domain, auth y cuotas", "workers", 2, 0, "cf"),
     ("s1", "Servicio de pedidos", "Sin ruta ni workers.dev", "workers", 3, 0, "cf"),
     ("s2", "Servicio de usuarios", "Sin ruta ni workers.dev", "workers", 3, 1, "cf"),
     ("d1", "D1", "Una base por servicio", "d1", 4, 0, "cf"),
     ("x", "Acceso directo", "Bloqueado: sin URL pública", "g:globe", 4, 2, "ext")],
    [("u", "z", 1, False), ("z", "gw", 2, False), ("gw", "s1", 3, False), ("gw", "s2", 3, False),
     ("s1", "d1", 4, False), ("x", "s2", "✕", True)],
    ["Los clientes llaman a api.example.com; la zona aplica WAF, bots, TLS y rate limiting.",
     "El gateway valida el token y aplica la cuota del cliente.",
     "Llama al servicio por service binding (RPC): no sale a Internet ni cobra petición extra.",
     "Cada servicio usa sus propios bindings; desde fuera no hay forma de llegar a él."])


# ---------- iconos ----------
def simbolo(nombre):
    if nombre.startswith("g:"):
        f = R / "img/iconos/genericos" / f"{nombre[2:]}.svg"
    else:
        f = R / "img/iconos/producto" / f"{nombre}.svg"
    s = f.read_text()
    vb = re.search(r'viewBox="([^"]+)"', s).group(1)
    cuerpo = re.sub(r"^.*?<svg[^>]*>|</svg>\s*$", "", s, flags=re.S).strip()
    cuerpo = re.sub(r"\s+", " ", cuerpo)
    cuerpo = re.sub(r'\sfill="(#000|#000000|black)"', "", cuerpo)
    # Iconos de trazo sin color de trazo (por ejemplo, containers): toman el color del icono.
    cuerpo = re.sub(r'<(path|circle|rect|line|polyline|polygon)\b(?![^>]*\sstroke=)([^>]*\sstroke-width=)', r'<\1 stroke="currentColor"\2', cuerpo)
    return vb, cuerpo, nombre.startswith("g:")


def sid(nombre):
    return "i-" + nombre.replace("g:", "g-")


# ---------- dibujo ----------
def partir(t, n):
    palabras, lineas, actual = t.split(), [], ""
    for p in palabras:
        if len(actual) + len(p) + 1 > n and actual:
            lineas.append(actual)
            actual = p
        else:
            actual = f"{actual} {p}".strip()
    if actual:
        lineas.append(actual)
    return lineas


def diagrama(nn):
    a = A[nn]
    nodos = {n[0]: n for n in a["nodos"]}
    pos = lambda n: (PX + n[4] * CW, PY + n[5] * RH)
    ocupado = {(n[4], n[5]) for n in a["nodos"]}
    cols = max(n[4] for n in a["nodos"]) + 1
    filas = max(n[5] for n in a["nodos"]) + 1
    W = PX * 2 + (cols - 1) * CW + NW
    alto_grafo = PY + (filas - 1) * RH + NH + 36
    ancho_txt = int((W - 90) / 6.9)
    leyenda = [(i + 1, partir(p, ancho_txt)) for i, p in enumerate(a["pasos"])]
    H = alto_grafo + 34 + sum(18 * len(l) + 8 for _, l in leyenda) + 40

    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'role="img" aria-label="Diagrama de la arquitectura {nn}: {e(a["titulo"])}" font-family="{FUENTE}">',
         f"<title>{nn}. {e(a['titulo'])}</title>", "<defs>",
         f'<marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{LINEA}"/></marker>']
    for ic in sorted({n[3] for n in a["nodos"]}):
        vb, cuerpo, gen = simbolo(ic)
        g = (f'<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{cuerpo}</g>'
             if gen else f'<g fill="currentColor">{cuerpo}</g>')
        s.append(f'<symbol id="{sid(ic)}" viewBox="{vb}">{g}</symbol>')
    s.append("</defs>")
    s.append(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')
    s.append(f'<text x="{PX}" y="34" font-size="19" font-weight="700" fill="{TINTA}">{nn}. {e(a["titulo"])}</text>')

    cf = [pos(n) for n in a["nodos"] if n[6] == "cf"]
    x0, y0 = min(p[0] for p in cf) - 16, min(p[1] for p in cf) - 34
    x1, y1 = max(p[0] for p in cf) + NW + 16, max(p[1] for p in cf) + NH + 16
    s.append(f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" rx="10" fill="{TINTE}" stroke="{NARANJA}" stroke-width="1.5" stroke-dasharray="7 5"/>')
    s.append(f'<text x="{x0 + 14}" y="{y0 + 21}" font-size="11.5" font-weight="700" letter-spacing="1" fill="{NARANJA2}">RED GLOBAL DE CLOUDFLARE</text>')

    pares = {(o, d) for o, d, _, _ in a["flechas"]}
    insignias = []
    for o, d, paso, asin in a["flechas"]:
        no, nd = nodos[o], nodos[d]
        (ax, ay), (bx, by) = pos(no), pos(nd)
        desp = 9 if (d, o) in pares else 0
        desp = desp if o < d else -desp
        if no[4] == nd[4]:
            sx, tx = ax + NW / 2 + desp, bx + NW / 2 + desp
            sy, ty = (ay + NH, by) if by > ay else (ay, by + NH)
            p = f"M{sx} {sy} L{tx} {ty}"
            mx, my = (sx + tx) / 2, (sy + ty) / 2
        elif no[5] == nd[5] and any((c, no[5]) in ocupado for c in range(min(no[4], nd[4]) + 1, max(no[4], nd[4]))):
            sx, tx, sy = ax + NW / 2, bx + NW / 2, ay
            p = f"M{sx} {sy} C{sx} {sy - 46} {tx} {sy - 46} {tx} {sy}"
            mx, my = (sx + tx) / 2, sy - 35
        else:
            der = bx > ax
            sx, sy = ax + (NW if der else 0), ay + NH / 2 + desp
            tx, ty = bx + (0 if der else NW), by + NH / 2 + desp
            k = (tx - sx) / 2
            p = f"M{sx} {sy} C{sx + k} {sy} {tx - k} {ty} {tx} {ty}"
            mx, my = (sx + tx) / 2, (sy + ty) / 2
        guion = ' stroke-dasharray="5 4"' if asin else ""
        s.append(f'<path d="{p}" fill="none" stroke="{LINEA}" stroke-width="1.6"{guion} marker-end="url(#fl)"/>')
        if paso:
            insignias.append(_insignia(mx, my, paso))

    for n in a["nodos"]:
        x, y = pos(n)
        if n[6] == "cf":
            borde, color, extra = NARANJA, NARANJA, ""
        elif n[6] == "ext":
            borde, color, extra = "#8A8A8F", GRIS, ' stroke-dasharray="5 4"'
        else:
            borde, color, extra = "#BDBDBD", TINTA, ""
        s.append(f'<rect x="{x}" y="{y}" width="{NW}" height="{NH}" rx="6" fill="#FFFFFF" stroke="{borde}" stroke-width="1.4"{extra}/>')
        s.append(f'<use href="#{sid(n[3])}" x="{x + 12}" y="{y + 21}" width="32" height="32" color="{color}" style="color:{color}"/>')
        s.append(f'<text x="{x + 54}" y="{y + 31}" font-size="{min(14, round((NW - 64) / (len(n[1]) * 0.6), 1))}" font-weight="600" fill="{TINTA}">{e(n[1])}</text>')
        for i, t in enumerate(partir(n[2], 26)[:2]):
            s.append(f'<text x="{x + 54}" y="{y + 49 + 14 * i}" font-size="11.5" fill="{GRIS}">{e(t)}</text>')
    s += insignias

    y = alto_grafo + 20
    s.append(f'<line x1="{PX}" y1="{y - 6}" x2="{W - PX}" y2="{y - 6}" stroke="#E5E5E5"/>')
    for num, lineas in leyenda:
        s.append(_insignia(PX + 11, y + 13, num))
        for i, t in enumerate(lineas):
            s.append(f'<text x="{PX + 32}" y="{y + 18 + 18 * i}" font-size="13" fill="{TINTA}">{e(t)}</text>')
        y += 18 * len(lineas) + 8
    y += 14
    s.append(f'<line x1="{PX}" y1="{y}" x2="{PX + 26}" y2="{y}" stroke="{LINEA}" stroke-width="1.6"/>'
             f'<text x="{PX + 32}" y="{y + 4}" font-size="11" fill="{GRIS}">síncrono</text>'
             f'<line x1="{PX + 100}" y1="{y}" x2="{PX + 126}" y2="{y}" stroke="{LINEA}" stroke-width="1.6" stroke-dasharray="5 4"/>'
             f'<text x="{PX + 132}" y="{y + 4}" font-size="11" fill="{GRIS}">asíncrono o por evento</text>'
             f'<text x="{W - PX}" y="{y + 4}" font-size="10" fill="{GRIS}" text-anchor="end">Iconos de producto © Cloudflare, Inc. (cloudflare-docs, CC BY 4.0) · Lucide (ISC)</text>')
    s.append("</svg>")
    return "\n".join(s) + "\n"


# ---------- mapa de familias (arquitecturas/familias.svg) ----------
FAMILIAS = [
    ("Web y contenidos", "web-y-contenidos", "cache", "01 · 08 · 09 · 10", "Web estática, EmDash, WordPress, tienda"),
    ("APIs y backend", "apis-y-backend", "workers", "02 · 06 · 11 · 12 · 22", "API, API pública, webhooks, cron, gateway"),
    ("SaaS", "saas", "cloudflare-for-platforms", "13 · 14 · 15 · 16", "Multiinquilino, dominios, plataformas, móvil"),
    ("Datos y almacenamiento", "datos-y-almacenamiento", "r2", "05 · 17 · 18", "Subidas, imágenes y vídeo, analítica"),
    ("Tiempo real", "tiempo-real", "durable-objects", "03", "Chat y colaboración"),
    ("IA", "ia", "workers-ai", "04 · 19 · 20", "Agentes, RAG, inferencia"),
    ("Seguridad y acceso", "seguridad-y-acceso", "access", "07 · 21", "Panel interno, application security"),
]


def mapa_familias():
    fw, fh, gx, gy = 300, 74, 24, 18
    ux, x1 = PX, PX + 250
    x2 = x1 + fw + gx
    top = 92
    filas = 4
    W = x2 + fw + PX + 16
    alto = top + filas * (fh + gy) - gy
    H = alto + 70
    uy = top + (alto - top) / 2 - fh / 2 + 10
    iconos = sorted({f[2] for f in FAMILIAS} | {"g:user"})
    s = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
         f'role="img" aria-label="¿Qué vas a construir? Las siete familias de arquitecturas" font-family="{FUENTE}">',
         "<title>¿Qué vas a construir? Familias de arquitecturas</title>", "<defs>",
         f'<marker id="fl" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0 0L10 5L0 10z" fill="{LINEA}"/></marker>']
    for ic in iconos:
        vb, cuerpo, gen = simbolo(ic)
        g = (f'<g fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{cuerpo}</g>'
             if gen else f'<g fill="currentColor">{cuerpo}</g>')
        s.append(f'<symbol id="{sid(ic)}" viewBox="{vb}">{g}</symbol>')
    s.append("</defs>")
    s.append(f'<rect width="{W}" height="{H}" fill="#FFFFFF"/>')
    s.append(f'<text x="{PX}" y="34" font-size="19" font-weight="700" fill="{TINTA}">¿Qué vas a construir?</text>')
    cx0, cy0 = x1 - 16, top - 34
    s.append(f'<rect x="{cx0}" y="{cy0}" width="{x2 + fw + 16 - cx0}" height="{alto + 16 - cy0}" rx="10" fill="{TINTE}" stroke="{NARANJA}" stroke-width="1.5" stroke-dasharray="7 5"/>')
    s.append(f'<text x="{cx0 + 14}" y="{cy0 + 21}" font-size="11.5" font-weight="700" letter-spacing="1" fill="{NARANJA2}">22 ARQUITECTURAS EN SIETE FAMILIAS</text>')
    uw = 200
    s.append(f'<rect x="{ux}" y="{uy}" width="{uw}" height="{fh}" rx="6" fill="#FFFFFF" stroke="#BDBDBD" stroke-width="1.4"/>')
    s.append(f'<use href="#{sid("g:user")}" x="{ux + 12}" y="{uy + 21}" width="32" height="32" color="{TINTA}" style="color:{TINTA}"/>')
    s.append(f'<text x="{ux + 54}" y="{uy + 31}" font-size="14" font-weight="600" fill="{TINTA}">Tu producto</text>')
    s.append(f'<text x="{ux + 54}" y="{uy + 49}" font-size="11.5" fill="{GRIS}">Elige la familia</text>')
    s.append(f'<path d="M{ux + uw} {uy + fh / 2} L{cx0} {uy + fh / 2}" fill="none" stroke="{LINEA}" stroke-width="1.6" marker-end="url(#fl)"/>')
    for i, (nombre, _, ic, nums, desc) in enumerate(FAMILIAS):
        col, fila = (0, i) if i < filas else (1, i - filas)
        x, y = (x1 if col == 0 else x2), top + fila * (fh + gy)
        s.append(f'<rect x="{x}" y="{y}" width="{fw}" height="{fh}" rx="6" fill="#FFFFFF" stroke="{NARANJA}" stroke-width="1.4"/>')
        s.append(f'<use href="#{sid(ic)}" x="{x + 12}" y="{y + 21}" width="32" height="32" color="{NARANJA}" style="color:{NARANJA}"/>')
        s.append(f'<text x="{x + 54}" y="{y + 27}" font-size="14" font-weight="600" fill="{TINTA}">{e(nombre)}</text>')
        s.append(f'<text x="{x + 54}" y="{y + 45}" font-size="12" font-weight="600" fill="{NARANJA2}">{e(nums)}</text>')
        s.append(f'<text x="{x + 54}" y="{y + 61}" font-size="11.5" fill="{GRIS}">{e(desc)}</text>')
    s.append(f'<text x="{W - PX}" y="{H - 18}" font-size="10" fill="{GRIS}" text-anchor="end">Iconos de producto © Cloudflare, Inc. (cloudflare-docs, CC BY 4.0) · Lucide (ISC)</text>')
    s.append("</svg>")
    return "\n".join(s) + "\n"


def _insignia(x, y, n):
    fondo = "#B3261E" if n == "✕" else NARANJA
    return (f'<circle cx="{x}" cy="{y}" r="11" fill="{fondo}" stroke="#FFFFFF" stroke-width="2"/>'
            f'<text x="{x}" y="{y + 4.5}" font-size="12.5" font-weight="700" fill="#FFFFFF" text-anchor="middle">{n}</text>')


def iconos_naranja():
    """Copias de los iconos en naranja con fondo transparente, para el catálogo (se leen en modo claro y oscuro)."""
    salida = {}
    for f in sorted((R / "img/iconos/producto").glob("*.svg")):
        vb, cuerpo, _ = simbolo(f.stem)
        salida[f.name] = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="48" height="48">'
                          f'<g fill="{NARANJA}" color="{NARANJA}">{cuerpo}</g></svg>\n')
    for f in sorted((R / "img/iconos/genericos").glob("*.svg")):
        vb, cuerpo, _ = simbolo("g:" + f.stem)
        salida["g-" + f.name] = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="48" height="48">'
                                 f'<g fill="none" stroke="#8A8A8F" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{cuerpo}</g></svg>\n')
    return salida


def main():
    check = "--check" in sys.argv
    mal = 0
    dest = R / "img/iconos/naranja"
    dest.mkdir(exist_ok=True)
    for nombre, svg in iconos_naranja().items():
        f = dest / nombre
        if f.exists() and f.read_text() == svg:
            continue
        if check:
            print(f"icono {nombre} no está al día")
            mal += 1
        else:
            f.write_text(svg)
    for nn in sorted(A):
        carpeta = next((R / "arquitecturas").glob(f"{nn}-*"))
        f = carpeta / "diagrama.svg"
        nuevo = diagrama(nn)
        if f.exists() and f.read_text() == nuevo:
            continue
        if check:
            print(f"{nn}: diagrama.svg no está al día")
            mal += 1
        else:
            f.write_text(nuevo)
            print(f"{nn}: escrito {f.relative_to(R)}")
    f = R / "arquitecturas" / "familias.svg"
    nuevo = mapa_familias()
    if not (f.exists() and f.read_text() == nuevo):
        if check:
            print("familias.svg no está al día")
            mal += 1
        else:
            f.write_text(nuevo)
            print("escrito arquitecturas/familias.svg")
    sys.exit(1 if mal else 0)


if __name__ == "__main__":
    main()
