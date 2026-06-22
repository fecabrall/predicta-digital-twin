"""Detector de anomalias com limiares calibrados + deteccao estatistica."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from src.analise.estatisticas import ResumoEstatistico, z_score

Classe = Literal["normal", "alerta", "critico"]
Severidade = Literal["baixa", "media", "alta", "critica"]
TipoAnomalia = Literal["temperatura", "vibracao", "outlier_estatistico"]


# ============================================================
# LIMIARES CALIBRADOS (dataset MTR-001 - ver inspecionar_db.py)
# ============================================================
LIMIAR_TEMP_ALERTA = 58.0    # °C - acima entra em alerta
LIMIAR_TEMP_CRITICO = 80.0   # °C - acima entra em critico
LIMIAR_VIB_CRITICO = 3.0     # mm/s - pico de vibracao = critico
LIMIAR_ZSCORE = 3.0          # desvios padrao para outlier


@dataclass(frozen=True)
class AnomaliaDetectada:
    """Representa uma anomalia detectada pronta para persistencia."""

    motor_id: int
    leitura_id: int
    tipo: TipoAnomalia
    severidade: Severidade
    valor_medido: float
    valor_limite: float
    descricao: str


@dataclass(frozen=True)
class ResultadoAnalise:
    """Resultado completo da analise de uma leitura."""

    leitura_id: int
    motor_id: int
    classe_detectada: Classe
    anomalias: list[AnomaliaDetectada]
    z_score_temp: float
    z_score_vib: float


# ============================================================
# CLASSIFICACAO POR LIMIARES
# ============================================================

def classificar(temperatura: float, vibracao: float) -> Classe:
    """Classifica a leitura em normal/alerta/critico."""
    if vibracao > LIMIAR_VIB_CRITICO:
        return "critico"
    if temperatura > LIMIAR_TEMP_CRITICO:
        return "critico"
    if temperatura > LIMIAR_TEMP_ALERTA:
        return "alerta"
    return "normal"


def _severidade_temp(temperatura: float) -> Severidade:
    """Mapeia temperatura para severidade textual."""
    if temperatura > 200:
        return "critica"
    if temperatura > LIMIAR_TEMP_CRITICO:
        return "alta"
    if temperatura > LIMIAR_TEMP_ALERTA:
        return "media"
    return "baixa"


def _severidade_vib(vibracao: float) -> Severidade:
    """Mapeia vibracao para severidade textual."""
    if vibracao > 5.0:
        return "critica"
    if vibracao > LIMIAR_VIB_CRITICO:
        return "alta"
    if vibracao > 2.0:
        return "media"
    return "baixa"


# ============================================================
# ANALISE COMPLETA DE UMA LEITURA
# ============================================================

def analisar_leitura(
    leitura_id: int,
    motor_id: int,
    temperatura: float,
    vibracao: float,
    resumo_temp: ResumoEstatistico,
    resumo_vib: ResumoEstatistico,
) -> ResultadoAnalise:
    """Analisa uma leitura: classifica e gera lista de anomalias."""
    classe = classificar(temperatura, vibracao)
    z_temp = z_score(temperatura, resumo_temp.media, resumo_temp.desvio)
    z_vib = z_score(vibracao, resumo_vib.media, resumo_vib.desvio)

    anomalias: list[AnomaliaDetectada] = []

    # Anomalia de temperatura
    if temperatura > LIMIAR_TEMP_ALERTA:
        limite = LIMIAR_TEMP_CRITICO if temperatura > LIMIAR_TEMP_CRITICO else LIMIAR_TEMP_ALERTA
        anomalias.append(AnomaliaDetectada(
            motor_id=motor_id,
            leitura_id=leitura_id,
            tipo="temperatura",
            severidade=_severidade_temp(temperatura),
            valor_medido=round(temperatura, 2),
            valor_limite=limite,
            descricao=f"Temperatura {temperatura:.2f}C acima do limite ({limite}C)",
        ))

    # Anomalia de vibracao
    if vibracao > LIMIAR_VIB_CRITICO:
        anomalias.append(AnomaliaDetectada(
            motor_id=motor_id,
            leitura_id=leitura_id,
            tipo="vibracao",
            severidade=_severidade_vib(vibracao),
            valor_medido=round(vibracao, 2),
            valor_limite=LIMIAR_VIB_CRITICO,
            descricao=f"Vibracao {vibracao:.2f} mm/s acima do limite ({LIMIAR_VIB_CRITICO})",
        ))

    # Anomalia estatistica (Z-score) - apenas se nao foi pega pelos limiares
    if not anomalias:
        if abs(z_temp) > LIMIAR_ZSCORE:
            anomalias.append(AnomaliaDetectada(
                motor_id=motor_id,
                leitura_id=leitura_id,
                tipo="outlier_estatistico",
                severidade="media",
                valor_medido=round(temperatura, 2),
                valor_limite=round(resumo_temp.media + LIMIAR_ZSCORE * resumo_temp.desvio, 2),
                descricao=f"Outlier de temperatura (Z={z_temp:.2f})",
            ))
        if abs(z_vib) > LIMIAR_ZSCORE:
            anomalias.append(AnomaliaDetectada(
                motor_id=motor_id,
                leitura_id=leitura_id,
                tipo="outlier_estatistico",
                severidade="media",
                valor_medido=round(vibracao, 2),
                valor_limite=round(resumo_vib.media + LIMIAR_ZSCORE * resumo_vib.desvio, 2),
                descricao=f"Outlier de vibracao (Z={z_vib:.2f})",
            ))

    return ResultadoAnalise(
        leitura_id=leitura_id,
        motor_id=motor_id,
        classe_detectada=classe,
        anomalias=anomalias,
        z_score_temp=round(z_temp, 3),
        z_score_vib=round(z_vib, 3),
    )