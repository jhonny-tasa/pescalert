"""
Cliente de Gemini con grounding en Google Search.
Usa la API de Google Generative AI para buscar y analizar información.
"""

import json
import logging
import os

import google.generativeai as genai

from config import GEMINI_MODEL

logger = logging.getLogger(__name__)

# Configurar API key
genai.configure(api_key=os.environ["GEMINI_API_KEY"])


class GeminiClient:
    """Cliente para interactuar con Gemini + Google Search grounding."""

    def __init__(self):
        # Herramienta de grounding con Google Search
        self.search_tool = genai.Tool(
            google_search=genai.GoogleSearch()
        )

        self.model = genai.GenerativeModel(
            model_name=GEMINI_MODEL,
            tools=[self.search_tool],
            system_instruction=self._system_prompt(),
        )

    def _system_prompt(self) -> str:
        return (
            "Eres un analista de inteligencia especializado en la industria pesquera peruana. "
            "Tu trabajo es monitorear variables críticas que afectan las operaciones de una "
            "empresa pesquera con flota propia en la costa del Perú.\n\n"
            "REGLAS:\n"
            "- Siempre responde en español.\n"
            "- Sé conciso y directo, orientado a la toma de decisiones.\n"
            "- Usa datos concretos: cifras, fechas, porcentajes.\n"
            "- Cita las fuentes de donde obtienes la información.\n"
            "- Clasifica cada hallazgo con nivel de alerta:\n"
            "  🔴 ALTO: Requiere acción inmediata o tiene impacto operativo directo.\n"
            "  🟡 MEDIO: Debe monitorearse, podría escalar.\n"
            "  🟢 BAJO: Informativo, sin impacto inmediato.\n"
            "- Si no encuentras información reciente sobre un tema, indícalo claramente.\n"
            "- Enfócate en información de los últimos 1-3 días salvo que se indique otra cosa."
        )

    async def analyze_topic(self, topic: dict) -> dict:
        """
        Analiza un tema específico usando Gemini con grounding.

        Args:
            topic: Diccionario con 'name', 'query', 'prompt_context', 'icon'.

        Returns:
            Diccionario con el análisis estructurado.
        """
        prompt = (
            f"TEMA: {topic['name']}\n\n"
            f"INSTRUCCIONES: {topic['prompt_context']}\n\n"
            "Responde en formato JSON con esta estructura exacta (sin bloques markdown, solo JSON puro):\n"
            "{\n"
            '  "alert_level": "ALTO|MEDIO|BAJO",\n'
            '  "summary": "Resumen de 2-3 oraciones del estado actual",\n'
            '  "key_points": [\n'
            '    "Punto clave 1 con datos concretos",\n'
            '    "Punto clave 2",\n'
            '    "Punto clave 3"\n'
            "  ],\n"
            '  "impact": "Cómo afecta esto a operaciones pesqueras (1-2 oraciones)",\n'
            '  "recommendation": "Acción recomendada (1 oración)",\n'
            '  "sources": ["Fuente 1", "Fuente 2"]\n'
            "}"
        )

        response = await self.model.generate_content_async(
            prompt,
            generation_config=genai.GenerationConfig(
                temperature=0.2,  # Baja temperatura para respuestas factuales
                max_output_tokens=1024,
            ),
        )

        # Parsear la respuesta JSON
        raw_text = response.text.strip()

        # Limpiar posibles bloques de código markdown
        if raw_text.startswith("```"):
            raw_text = raw_text.split("\n", 1)[1]  # quitar primera línea
            if raw_text.endswith("```"):
                raw_text = raw_text[:-3]
            raw_text = raw_text.strip()

        try:
            data = json.loads(raw_text)
        except json.JSONDecodeError:
            logger.warning(f"No se pudo parsear JSON para {topic['name']}, usando texto plano")
            data = {
                "alert_level": "MEDIO",
                "summary": raw_text[:500],
                "key_points": [],
                "impact": "No determinado",
                "recommendation": "Revisar manualmente",
                "sources": [],
            }

        # Agregar metadata del tema
        data["topic_name"] = topic["name"]
        data["icon"] = topic.get("icon", "📌")

        return data

    async def generate_executive_summary(self, topic_results: list[dict]) -> str:
        """
        Genera un resumen ejecutivo consolidando todos los análisis.

        Args:
            topic_results: Lista de resultados de analyze_topic().

        Returns:
            Resumen ejecutivo en texto plano.
        """
        # Construir contexto con todos los resultados
        context_parts = []
        for result in topic_results:
            context_parts.append(
                f"**{result['topic_name']}** (Alerta: {result.get('alert_level', 'N/A')}):\n"
                f"{result.get('summary', 'Sin información')}"
            )

        context = "\n\n".join(context_parts)

        prompt = (
            "Con base en los siguientes análisis del día de hoy, genera un RESUMEN EJECUTIVO "
            "de máximo 4-5 oraciones que un gerente de operaciones pesqueras pueda leer en "
            "30 segundos y entender el panorama general del día.\n\n"
            "Enfócate en:\n"
            "1. Las alertas más críticas que requieren atención inmediata.\n"
            "2. El panorama general de costos y precios.\n"
            "3. Riesgos operativos para el día.\n\n"
            f"ANÁLISIS DEL DÍA:\n{context}\n\n"
            "Responde SOLO con el texto del resumen, sin formato JSON ni encabezados."
        )

        response = await self.model.generate_content_async(
            prompt,
            generation_config=genai.GenerationConfig(
                temperature=0.3,
                max_output_tokens=512,
            ),
        )

        return response.text.strip()
