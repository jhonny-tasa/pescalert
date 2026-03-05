"""
Configuración de PescAlert
Personaliza los temas de monitoreo, destinatarios y parámetros.
"""

import os

# ══════════════════════════════════════════════════
# TEMAS DE MONITOREO
# Cada tema define qué buscar y cómo analizarlo.
# Puedes agregar, quitar o modificar temas libremente.
# ══════════════════════════════════════════════════

MONITORING_TOPICS = [
    {
        "name": "Temporada de Pesca y Regulaciones",
        "icon": "🎣",
        "query": "temporada pesca anchoveta Perú PRODUCE IMARPE resolución ministerial 2025 2026",
        "prompt_context": (
            "Busca información sobre el estado actual de la temporada de pesca en Perú. "
            "Incluye: resoluciones de PRODUCE sobre cuotas de pesca, informes de IMARPE "
            "sobre biomasa de anchoveta, vedas vigentes o próximas, cambios en zonas de pesca "
            "permitidas, y cualquier comunicado oficial del Ministerio de la Producción. "
            "Enfócate en los últimos 3 días."
        ),
    },
    {
        "name": "Precio del Petróleo y Combustibles Marinos",
        "icon": "⛽",
        "query": "precio petróleo crudo Brent WTI bunker fuel marine gasoil hoy",
        "prompt_context": (
            "Busca el precio actual del petróleo Brent y WTI, y si hay datos disponibles, "
            "el precio del bunker fuel (IFO 380) y marine gasoil. Reporta la tendencia "
            "de los últimos días. Menciona factores que estén afectando el precio: "
            "decisiones de OPEP, conflictos geopolíticos, sanciones, inventarios. "
            "Calcula el impacto aproximado para costos operativos de flota pesquera."
        ),
    },
    {
        "name": "Conflictos Geopolíticos y Petróleo",
        "icon": "🌍",
        "query": "conflicto geopolítico petróleo Medio Oriente Rusia Ucrania sanciones OPEP hoy",
        "prompt_context": (
            "Busca noticias sobre conflictos geopolíticos que puedan afectar el precio "
            "del petróleo o las rutas marítimas. Incluye: tensiones en Medio Oriente, "
            "guerra Rusia-Ucrania, sanciones internacionales, decisiones de OPEP+, "
            "bloqueos en el estrecho de Ormuz o canal de Suez. "
            "Enfócate en el impacto potencial sobre costos de combustible marino."
        ),
    },
    {
        "name": "Bloqueos y Conflictos Sociales en Perú",
        "icon": "🚧",
        "query": "bloqueo carretera protesta paro Perú hoy rutas transporte",
        "prompt_context": (
            "Busca información sobre bloqueos de carreteras, paros regionales, "
            "protestas sociales o cualquier interrupción del transporte terrestre en Perú. "
            "Indica rutas afectadas, duración estimada, y si afectan el acceso a puertos "
            "pesqueros principales (Chimbote, Callao, Pisco, Ilo, Paita). "
            "Incluye también huelgas de transportistas o estibadores portuarios."
        ),
    },
    {
        "name": "Condiciones Climáticas y Oceanográficas",
        "icon": "🌊",
        "query": "fenómeno Niño oleaje anomalía temperatura mar Perú ENFEN pronóstico",
        "prompt_context": (
            "Busca el estado actual de las condiciones oceanográficas frente a la costa peruana. "
            "Incluye: pronóstico del Fenómeno El Niño/La Niña (comunicados del ENFEN), "
            "alertas de oleaje anómalo de la DHN (Dirección de Hidrografía y Navegación), "
            "temperatura superficial del mar (TSM), avisos de tsunami o sismos recientes "
            "que afecten operaciones portuarias. Menciona si hay condiciones adversas para "
            "la navegación o faena de pesca."
        ),
    },
    {
        "name": "Precio de Harina y Aceite de Pescado",
        "icon": "📊",
        "query": "precio harina pescado fishmeal fish oil mercado internacional Perú exportación",
        "prompt_context": (
            "Busca el precio actual de la harina de pescado (fishmeal) y aceite de pescado "
            "(fish oil) en el mercado internacional. Incluye cotizaciones FOB Perú si están "
            "disponibles. Menciona tendencias de demanda de principales compradores (China, "
            "Europa, Japón), volúmenes de exportación recientes, y factores que estén "
            "moviendo el mercado (producción en Chile, Noruega, temporada de acuicultura)."
        ),
    },
    {
        "name": "Tipo de Cambio y Economía Perú",
        "icon": "💱",
        "query": "tipo cambio dólar sol peruano BCRP hoy inflación economía Perú",
        "prompt_context": (
            "Busca el tipo de cambio del dólar americano respecto al sol peruano (USD/PEN). "
            "Reporta el valor de compra y venta. Menciona si hay intervenciones del BCRP, "
            "tendencia de los últimos días, y factores macro que estén afectando el tipo "
            "de cambio. Esto es relevante porque los ingresos por exportación de harina de "
            "pescado son en dólares pero los costos operativos en soles."
        ),
    },
]

# ══════════════════════════════════════════════════
# DESTINATARIOS
# Lista de correos que recibirán el boletín
# ══════════════════════════════════════════════════

RECIPIENTS = os.environ.get(
    "PESCALERT_RECIPIENTS",
    "gerencia@tuempresa.pe,operaciones@tuempresa.pe"
).split(",")

# ══════════════════════════════════════════════════
# CONFIGURACIÓN GENERAL
# ══════════════════════════════════════════════════

REPORT_TITLE = "PescAlert - Boletín de Inteligencia Operativa"

# Modelo de Gemini a usar
GEMINI_MODEL = "gemini-2.0-flash"

# Nombre del remitente
SENDER_NAME = "PescAlert"
SENDER_EMAIL = os.environ.get("PESCALERT_SENDER", "boletin@tudominio.com")
