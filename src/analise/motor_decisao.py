"""
Motor de Decisão utilizando LLM (Ollama) e RAG.
Cruza leituras, catálogo técnico e guias de troubleshooting para gerar um diagnóstico.
"""

import logging
from typing import Any, Dict

import ollama

from src.analise.base_conhecimento import BaseConhecimento

logger = logging.getLogger(__name__)

class MotorDecisao:
    def __init__(self):
        self.rag = BaseConhecimento()
        
    def analisar_leitura(
        self,
        leitura: Dict[str, Any],
        catalogo: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Gera um diagnóstico interpretativo baseado na leitura atual e limites normativos.
        """
        temp = float(leitura.get("temperatura", 0))
        vib = float(leitura.get("vibracao", 0))
        
        temp_max = float(catalogo.get("temp_max_tolerada", 80))
        vib_max = float(catalogo.get("vibracao_limite_rms", 2.5))
        
        # Lógica de baseline (regra para classificar severidade e montar prompt)
        severidade = "NORMAL"
        anomalias = []
        
        if temp > temp_max:
            anomalias.append(f"Temperatura {temp}°C excede limite de {temp_max}°C.")
            severidade = "CRITICO"
        elif temp > temp_max * 0.9:
            anomalias.append(f"Temperatura {temp}°C perto do limite de {temp_max}°C.")
            if severidade == "NORMAL": severidade = "ALERTA"
            
        if vib > vib_max:
            anomalias.append(f"Vibração {vib} mm/s excede limite de {vib_max} mm/s.")
            severidade = "CRITICO"
        elif vib > vib_max * 0.9:
            anomalias.append(f"Vibração {vib} mm/s perto do limite de {vib_max} mm/s.")
            if severidade == "NORMAL": severidade = "ALERTA"
            
        if severidade == "NORMAL":
            return {
                "severidade": "NORMAL",
                "diagnostico_ia": "Operação dentro dos limites normativos.",
                "acao_recomendada": "Nenhuma intervenção necessária.",
                "descricao_anomalia": "Sem anomalias."
            }
            
        # Acionar o LLM se houver anomalia
        contextos_rag = []
        # Faz uma busca semântica dinâmica focada nas anomalias detectadas
        query_rag = " ".join(anomalias)
        contextos_rag = self.rag.buscar_contexto(query_rag, top_k=3)
            
        texto_contexto = "\n".join(contextos_rag)
        
        prompt = (
            f"Você é um Engenheiro Especialista Sênior em Manutenção de Motores Industriais WEG.\n"
            f"Sua missão é dar um diagnóstico preciso e ditar uma ação corretiva prática baseada estritamente nas normas.\n\n"
            f"[DADOS DA TELEMETRIA - DESVIO DETECTADO]:\n{'; '.join(anomalias)}\n\n"
            f"[TRECHOS RECUPERADOS DO MANUAL NORMATIVO (RAG)]:\n{texto_contexto}\n\n"
            f"Analise os dados e responda EXATAMENTE no seguinte formato:\n"
            f"Diagnóstico: [Explicação técnica da provável causa raiz]\n"
            f"Ação Recomendada: [Ação corretiva imediata para a equipe de manutenção]"
        )
        
        try:
            logger.info("Consultando Ollama (llama3.2) para diagnóstico...")
            response = ollama.chat(model='llama3.2', messages=[
                {"role": "user", "content": prompt}
            ])
            resposta_ia = response.get('message', {}).get('content', '')
            
            diag = resposta_ia
            acao = "Verificar IA."
            if "Ação Recomendada:" in resposta_ia:
                partes = resposta_ia.split("Ação Recomendada:")
                diag = partes[0].replace("Diagnóstico:", "").strip()
                acao = partes[1].strip()
                
        except Exception as e:
            logger.error("Falha ao consultar Ollama: %s", e)
            diag = "Falha no serviço de IA (Ollama não alcançável)."
            acao = "Verificar infraestrutura de TI e aplicar ação corretiva padrão."
            
        return {
            "severidade": severidade,
            "descricao_anomalia": "; ".join(anomalias),
            "diagnostico_ia": diag,
            "acao_recomendada": acao
        }
