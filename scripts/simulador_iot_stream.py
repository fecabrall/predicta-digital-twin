"""
Simulador Contínuo de Sensores IoT e Loop de Inteligência Operacional.

Gera telemetria iterativa simulando falhas físicas nos motores e orquestra
nativamente as camadas de Ingestão (ETL), Análise e IA (Eventos).
"""

import sys
import time
import logging
from datetime import datetime
import numpy as np
import pandas as pd
from pathlib import Path

# Configura path para importar módulos src e scripts
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

# Importa as funções nativas do pipeline
from scripts.executar_pipeline import main as run_etl
from src.analise.analisador import executar_analise
from scripts.processar_ciclo_eventos import main as run_ciclo_eventos

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("IoT_Sim")

RAW_DIR = PROJECT_ROOT / "data" / "raw"

# Variáveis globais de estado físico para manter a degradação iterativa contínua
estado_motores = {
    "MTR-001": {"temp": 72.0, "vib": 1.8},
    "MTR-002": {"temp": 75.0, "vib": 2.0},
    "MTR-003": {"temp": 68.0, "vib": 1.5},
    "MTR-004": {"temp": 70.0, "vib": 1.2},
    "MTR-005": {"temp": 71.0, "vib": 1.4},
}

iteracao = 0

def simular_telemetria() -> None:
    """Gera o próximo arquivo CSV de leituras para os motores baseado na iteração."""
    global iteracao
    iteracao += 1
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    
    agora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    for motor_code, stats in estado_motores.items():
        if motor_code == "MTR-001":
            # Degradação mecânica progressiva
            stats["temp"] += np.random.normal(0.5, 0.2)
            stats["vib"] += np.random.normal(0.1, 0.05)
        elif motor_code == "MTR-002":
            # Flutuações transientes maiores
            stats["temp"] = 75.0 + np.random.normal(0, 3.0)
            stats["vib"] = 2.0 + np.random.normal(0, 0.4)
        else:
            # Operação nominal com ruído browniano
            stats["temp"] += np.random.normal(0, 0.1)
            stats["vib"] += np.random.normal(0, 0.02)
        
        # Cria CSV bruto em data/raw/
        df = pd.DataFrame({
            "timestamp": [agora],
            "temperatura_C": [round(stats["temp"], 2)],
            "vibracao_mm_s": [round(stats["vib"], 2)],
            "corrente_A": [round(np.random.normal(15, 1), 2)],
            "rpm": [round(np.random.normal(1750, 10), 0)],
            "tensao_V": [round(np.random.normal(380, 5), 2)],
            "label_anomalia": [0],
            "classe_manutencao": ["normal"]
        })
        
        filepath = RAW_DIR / f"leituras_{motor_code}.csv"
        df.to_csv(filepath, index=False)

def main():
    logger.info("📡 Iniciando Simulador Autônomo IoT e RPA Pipeline...")
    while True:
        try:
            logger.info("=" * 50)
            logger.info(f"🔄 Iniciando Ciclo {iteracao + 1}")
            
            # 1. IoT Simulation -> Write to data/raw/
            simular_telemetria()
            
            # 2. RPA ETL -> Consume data/raw/, move to data/processed/ and Insert DB
            run_etl()
            
            # 3. Análise Algorítmica -> Detecta anomalias baseado no catálogo
            relatorio = executar_analise()
            logger.info("Análise concluída: %s", relatorio.resumo())
            
            # 4. Ciclo Eventos IA -> Avalia anomalias com LLM e abre Ordens de Serviço
            run_ciclo_eventos()
            
            # 5. Purga de arquivos processados para evitar acúmulo no disco
            processed_dir = PROJECT_ROOT / "data" / "processed"
            for f in processed_dir.glob("*.csv"):
                f.unlink()
            
            logger.info(f"✅ Ciclo {iteracao} finalizado com sucesso. Arquivos processados foram expurgados.")
        except Exception as e:
            logger.error("Falha no loop IoT: %s", e)
            
        logger.info("⏳ Aguardando 20 segundos para o próximo lote IoT...")
        time.sleep(20)

if __name__ == "__main__":
    main()
