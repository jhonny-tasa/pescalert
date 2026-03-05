"""
PescAlert - Boletín diario de inteligencia para empresa pesquera
Orquestador principal
"""

import asyncio
import json
import logging
import os
from datetime import datetime, timezone, timedelta

from config import MONITORING_TOPICS, RECIPIENTS, REPORT_TITLE
from gemini_client import GeminiClient
from report_builder import ReportBuilder
from mailer import Mailer

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)

# Zona horaria de Perú (UTC-5)
PET = timezone(timedelta(hours=-5))


async def run():
    """Flujo principal del boletín diario."""
    start = datetime.now(PET)
    logger.info(f"🐟 Iniciando PescAlert - {start.strftime('%d/%m/%Y %H:%M')} PET")

    gemini = GeminiClient()
    builder = ReportBuilder()
    mailer = Mailer()

    # ──────────────────────────────────────────────
    # 1. Recopilar información por cada tema
    # ──────────────────────────────────────────────
    topic_results = []

    for topic in MONITORING_TOPICS:
        logger.info(f"📡 Analizando: {topic['name']}")
        try:
            result = await gemini.analyze_topic(topic)
            topic_results.append(result)
            logger.info(f"  ✅ {topic['name']} → Alerta: {result.get('alert_level', 'N/A')}")
        except Exception as e:
            logger.error(f"  ❌ Error en {topic['name']}: {e}")
            topic_results.append({
                "topic_name": topic["name"],
                "icon": topic.get("icon", "📌"),
                "alert_level": "ERROR",
                "summary": f"No se pudo obtener información: {str(e)}",
                "key_points": [],
                "sources": [],
            })

    # ──────────────────────────────────────────────
    # 2. Generar resumen ejecutivo consolidado
    # ──────────────────────────────────────────────
    logger.info("📝 Generando resumen ejecutivo...")
    try:
        executive_summary = await gemini.generate_executive_summary(topic_results)
    except Exception as e:
        logger.error(f"❌ Error generando resumen ejecutivo: {e}")
        executive_summary = "No se pudo generar el resumen ejecutivo automáticamente. Revise cada sección individualmente."

    # ──────────────────────────────────────────────
    # 3. Construir boletín HTML
    # ──────────────────────────────────────────────
    report_date = start.strftime("%d de %B de %Y")
    html_report = builder.build(
        title=REPORT_TITLE,
        date=report_date,
        executive_summary=executive_summary,
        topics=topic_results,
    )

    # Guardar copia local para debug
    output_path = f"output/boletin_{start.strftime('%Y%m%d')}.html"
    os.makedirs("output", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_report)
    logger.info(f"💾 Boletín guardado en {output_path}")

    # ──────────────────────────────────────────────
    # 4. Enviar por correo
    # ──────────────────────────────────────────────
    subject = f"🐟 PescAlert | {report_date}"

    # Determinar si hay alertas altas
    high_alerts = [t for t in topic_results if t.get("alert_level") == "ALTO"]
    if high_alerts:
        alert_names = ", ".join([t["topic_name"] for t in high_alerts])
        subject = f"🚨 PescAlert ALERTA ALTA: {alert_names} | {report_date}"

    logger.info(f"📧 Enviando boletín a {len(RECIPIENTS)} destinatarios...")
    try:
        result = await mailer.send(
            to=RECIPIENTS,
            subject=subject,
            html=html_report,
        )
        logger.info(f"✅ Correo enviado exitosamente. ID: {result}")
    except Exception as e:
        logger.error(f"❌ Error enviando correo: {e}")
        raise

    elapsed = (datetime.now(PET) - start).total_seconds()
    logger.info(f"🏁 PescAlert completado en {elapsed:.1f}s")


if __name__ == "__main__":
    asyncio.run(run())
