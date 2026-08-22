"""
Serviço de notificação de eventos operacionais simulando e-mail HTML.
"""

import logging
from datetime import datetime

logger = logging.getLogger(__name__)

def enviar_alerta_html(tag_ativo: str, severidade: str, diagnostico: str, acao: str) -> None:
    """
    Gera um e-mail HTML de alerta e registra no log de auditoria.
    """
    cor = "#ef4444" if severidade == "CRITICO" else "#f59e0b"
    
    html = f"""
    <html>
        <head>
            <style>
                body {{ font-family: Arial, sans-serif; background-color: #f8fafc; color: #1e293b; padding: 20px; }}
                .container {{ background-color: #ffffff; padding: 20px; border-radius: 8px; border-left: 5px solid {cor}; }}
                h2 {{ margin-top: 0; }}
                .badge {{ background-color: {cor}; color: white; padding: 4px 8px; border-radius: 4px; font-weight: bold; font-size: 12px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
                th, td {{ padding: 10px; border-bottom: 1px solid #e2e8f0; text-align: left; }}
                th {{ background-color: #f1f5f9; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h2>Alerta Operacional — Ativo {tag_ativo} <span class="badge">{severidade}</span></h2>
                <p>O Digital Twin Predicta detectou um desvio operacional e a Inteligência Artificial gerou as seguintes prescrições:</p>
                <table>
                    <tr>
                        <th>Horário</th>
                        <td>{datetime.now().strftime('%d/%m/%Y %H:%M:%S')}</td>
                    </tr>
                    <tr>
                        <th>Diagnóstico (IA)</th>
                        <td>{diagnostico}</td>
                    </tr>
                    <tr>
                        <th>Ação Recomendada</th>
                        <td><b>{acao}</b></td>
                    </tr>
                </table>
            </div>
        </body>
    </html>
    """
    
    logger.info("=== DISPARO DE E-MAIL (Simulação SMTP) ===")
    logger.info(html)
    logger.info("==========================================")
