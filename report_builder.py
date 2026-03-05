"""
Constructor del boletín HTML.
Genera un email responsive y profesional compatible con clientes de correo.
"""

from datetime import datetime


class ReportBuilder:
    """Construye el boletín HTML a partir de los análisis."""

    ALERT_STYLES = {
        "ALTO": {"bg": "#FEE2E2", "border": "#EF4444", "text": "#991B1B", "badge": "🔴"},
        "MEDIO": {"bg": "#FEF3C7", "border": "#F59E0B", "text": "#92400E", "badge": "🟡"},
        "BAJO": {"bg": "#D1FAE5", "border": "#10B981", "text": "#065F46", "badge": "🟢"},
        "ERROR": {"bg": "#F3F4F6", "border": "#6B7280", "text": "#374151", "badge": "⚪"},
    }

    def build(
        self,
        title: str,
        date: str,
        executive_summary: str,
        topics: list[dict],
    ) -> str:
        """Genera el HTML completo del boletín."""

        # Ordenar temas: ALTO primero, luego MEDIO, luego BAJO
        priority = {"ALTO": 0, "MEDIO": 1, "BAJO": 2, "ERROR": 3}
        sorted_topics = sorted(topics, key=lambda t: priority.get(t.get("alert_level", "ERROR"), 3))

        # Contar alertas
        alert_counts = {"ALTO": 0, "MEDIO": 0, "BAJO": 0}
        for t in topics:
            level = t.get("alert_level", "")
            if level in alert_counts:
                alert_counts[level] += 1

        topics_html = "\n".join(self._build_topic_section(t) for t in sorted_topics)

        return f"""<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
</head>
<body style="margin:0; padding:0; background-color:#F1F5F9; font-family:Arial,Helvetica,sans-serif;">
    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background-color:#F1F5F9;">
        <tr>
            <td align="center" style="padding:24px 16px;">
                <table role="presentation" width="640" cellpadding="0" cellspacing="0"
                       style="max-width:640px; width:100%; background-color:#FFFFFF; border-radius:12px;
                              box-shadow:0 2px 8px rgba(0,0,0,0.06);">

                    <!-- HEADER -->
                    <tr>
                        <td style="background:linear-gradient(135deg,#0F4C75,#1B6CA8);
                                   padding:32px 40px; border-radius:12px 12px 0 0;">
                            <h1 style="margin:0; color:#FFFFFF; font-size:26px; font-weight:700;">
                                🐟 {title}
                            </h1>
                            <p style="margin:8px 0 0; color:#BBE1FA; font-size:14px;">
                                {date} &nbsp;|&nbsp; Generado automáticamente a las {datetime.now().strftime("%H:%M")}
                            </p>
                        </td>
                    </tr>

                    <!-- ALERT BADGES -->
                    <tr>
                        <td style="padding:20px 40px 0;">
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
                                <tr>
                                    <td align="center" style="padding:4px;">
                                        <span style="display:inline-block; padding:6px 16px; border-radius:20px;
                                                     background-color:#FEE2E2; color:#991B1B; font-size:13px; font-weight:600;">
                                            🔴 {alert_counts['ALTO']} Alta{'' if alert_counts['ALTO'] == 1 else 's'}
                                        </span>
                                        &nbsp;
                                        <span style="display:inline-block; padding:6px 16px; border-radius:20px;
                                                     background-color:#FEF3C7; color:#92400E; font-size:13px; font-weight:600;">
                                            🟡 {alert_counts['MEDIO']} Media{'' if alert_counts['MEDIO'] == 1 else 's'}
                                        </span>
                                        &nbsp;
                                        <span style="display:inline-block; padding:6px 16px; border-radius:20px;
                                                     background-color:#D1FAE5; color:#065F46; font-size:13px; font-weight:600;">
                                            🟢 {alert_counts['BAJO']} Baja{'' if alert_counts['BAJO'] == 1 else 's'}
                                        </span>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>

                    <!-- EXECUTIVE SUMMARY -->
                    <tr>
                        <td style="padding:24px 40px 8px;">
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0"
                                   style="background-color:#EFF6FF; border-left:4px solid #3B82F6;
                                          border-radius:0 8px 8px 0;">
                                <tr>
                                    <td style="padding:20px 24px;">
                                        <h2 style="margin:0 0 10px; color:#1E3A5F; font-size:16px; font-weight:700;">
                                            📋 Resumen Ejecutivo
                                        </h2>
                                        <p style="margin:0; color:#334155; font-size:14px; line-height:1.7;">
                                            {executive_summary}
                                        </p>
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>

                    <!-- TOPIC SECTIONS -->
                    {topics_html}

                    <!-- FOOTER -->
                    <tr>
                        <td style="padding:24px 40px 32px; border-top:1px solid #E2E8F0; margin-top:16px;">
                            <p style="margin:0; color:#94A3B8; font-size:12px; text-align:center; line-height:1.6;">
                                Este boletín fue generado automáticamente por <strong>PescAlert</strong>.<br>
                                La información proviene de fuentes públicas y puede contener inexactitudes.<br>
                                Verifique datos críticos antes de tomar decisiones operativas.
                            </p>
                        </td>
                    </tr>

                </table>
            </td>
        </tr>
    </table>
</body>
</html>"""

    def _build_topic_section(self, topic: dict) -> str:
        """Construye la sección HTML de un tema individual."""
        alert_level = topic.get("alert_level", "ERROR")
        style = self.ALERT_STYLES.get(alert_level, self.ALERT_STYLES["ERROR"])

        # Key points como lista
        key_points = topic.get("key_points", [])
        if key_points:
            points_html = "".join(
                f'<li style="margin-bottom:6px; color:#475569; font-size:13px; line-height:1.5;">{point}</li>'
                for point in key_points
            )
            points_section = f'<ul style="margin:12px 0 0; padding-left:20px;">{points_html}</ul>'
        else:
            points_section = ""

        # Impacto y recomendación
        impact = topic.get("impact", "")
        recommendation = topic.get("recommendation", "")

        extras = ""
        if impact:
            extras += f"""
            <p style="margin:12px 0 4px; font-size:12px; color:#64748B; font-weight:600; text-transform:uppercase;">
                Impacto operativo
            </p>
            <p style="margin:0; color:#334155; font-size:13px; line-height:1.5;">{impact}</p>
            """
        if recommendation:
            extras += f"""
            <p style="margin:12px 0 4px; font-size:12px; color:#64748B; font-weight:600; text-transform:uppercase;">
                Recomendación
            </p>
            <p style="margin:0; color:#334155; font-size:13px; line-height:1.5;">👉 {recommendation}</p>
            """

        # Fuentes
        sources = topic.get("sources", [])
        sources_html = ""
        if sources:
            src_list = " &bull; ".join(
                f'<span style="color:#64748B; font-size:11px;">{s}</span>' for s in sources
            )
            sources_html = f'<p style="margin:12px 0 0; font-size:11px; color:#94A3B8;">Fuentes: {src_list}</p>'

        return f"""
                    <tr>
                        <td style="padding:12px 40px;">
                            <table role="presentation" width="100%" cellpadding="0" cellspacing="0"
                                   style="background-color:{style['bg']}; border-left:4px solid {style['border']};
                                          border-radius:0 8px 8px 0;">
                                <tr>
                                    <td style="padding:20px 24px;">
                                        <h3 style="margin:0 0 8px; color:{style['text']}; font-size:15px; font-weight:700;">
                                            {topic.get('icon', '📌')} {topic.get('topic_name', 'Sin título')}
                                            &nbsp;
                                            <span style="font-size:12px; font-weight:600; padding:2px 10px;
                                                         border-radius:12px; background-color:{style['border']};
                                                         color:#FFFFFF;">
                                                {alert_level}
                                            </span>
                                        </h3>
                                        <p style="margin:0; color:#334155; font-size:14px; line-height:1.6;">
                                            {topic.get('summary', 'Sin información disponible.')}
                                        </p>
                                        {points_section}
                                        {extras}
                                        {sources_html}
                                    </td>
                                </tr>
                            </table>
                        </td>
                    </tr>"""
