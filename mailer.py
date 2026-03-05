"""
Módulo de envío de correos usando Resend.
"""

import logging
import os

import resend

from config import SENDER_EMAIL, SENDER_NAME

logger = logging.getLogger(__name__)

# Configurar API key de Resend
resend.api_key = os.environ["RESEND_API_KEY"]


class Mailer:
    """Envía el boletín por correo usando Resend."""

    async def send(self, to: list[str], subject: str, html: str) -> str:
        """
        Envía el boletín a los destinatarios.

        Args:
            to: Lista de correos destinatarios.
            subject: Asunto del correo.
            html: Contenido HTML del boletín.

        Returns:
            ID del correo enviado.
        """
        # Resend no tiene API async nativa, pero funciona bien en este contexto
        # ya que solo hacemos una llamada
        params = resend.Emails.SendParams(
            from_=f"{SENDER_NAME} <{SENDER_EMAIL}>",
            to=to,
            subject=subject,
            html=html,
        )

        try:
            response = resend.Emails.send(params)
            email_id = response.get("id", "unknown") if isinstance(response, dict) else str(response)
            logger.info(f"Correo enviado: {email_id}")
            return email_id
        except Exception as e:
            logger.error(f"Error enviando correo via Resend: {e}")
            raise
