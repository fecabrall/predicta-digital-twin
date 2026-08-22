"""
MCP (Model Context Protocol) Server.
Expõe ferramentas do Predicta Digital Twin para agentes LLM externos via STDIO.
"""

import sys
from pathlib import Path

# Configura path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PROJECT_ROOT))

from mcp.server.fastmcp import FastMCP
from src.persistencia.database import get_connection

mcp = FastMCP("Predicta_CS03_MCP")

@mcp.tool()
def consultar_saude_motor(tag_ativo: str) -> str:
    """Retorna o status de saúde e as últimas leituras de um motor específico pelo TAG."""
    query = """
    SELECT status_operacional, ultima_temperatura, ultima_vibracao 
    FROM vw_digital_twin_ativos 
    WHERE tag = ?
    """
    with get_connection() as conn:
        cursor = conn.execute(query, (tag_ativo,))
        row = cursor.fetchone()
        if not row:
            return f"Motor com TAG {tag_ativo} não encontrado."
        return f"Status: {row['status_operacional']}, Temp: {row['ultima_temperatura']}°C, Vibração: {row['ultima_vibracao']} mm/s"

@mcp.tool()
def buscar_catalogo_normativo(fabricante: str, modelo: str) -> str:
    """Busca os limites normativos de um motor no catálogo."""
    query = "SELECT temp_max_tolerada, vibracao_limite_rms FROM catalogo_especificacoes_externas WHERE fabricante=? AND modelo_motor=?"
    with get_connection() as conn:
        cursor = conn.execute(query, (fabricante, modelo))
        row = cursor.fetchone()
        if not row:
            return "Catálogo não encontrado para este modelo."
        return f"Limites - Temp max: {row['temp_max_tolerada']}°C, Vibração RMS: {row['vibracao_limite_rms']} mm/s"

@mcp.tool()
def inspecionar_eventos(tag_ativo: str) -> str:
    """Lista o último evento crítico ou de alerta registrado para um determinado motor pelo TAG."""
    query = """
    SELECT severidade, diagnostico_ia, acao_recomendada, created_at 
    FROM eventos_operacionais 
    WHERE tag_ativo = ? 
    ORDER BY created_at DESC LIMIT 1
    """
    with get_connection() as conn:
        cursor = conn.execute(query, (tag_ativo,))
        row = cursor.fetchone()
        if not row:
            return f"Nenhum evento registrado para o TAG {tag_ativo}."
        return f"[{row['created_at']}] Severidade: {row['severidade']} | Diagnóstico: {row['diagnostico_ia']} | Ação: {row['acao_recomendada']}"

if __name__ == "__main__":
    mcp.run()
