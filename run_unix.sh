#!/bin/bash
echo "==================================================="
echo "Predicta CS03 - Startup Automation (Mac/Linux)"
echo "==================================================="
echo ""

echo "[Verificando Python...]"
if ! command -v python3 &> /dev/null; then
    echo "ERRO: Python3 nao encontrado! Instale o Python 3.10+."
    exit 1
fi

echo "[Verificando Ollama...]"
if ! command -v ollama &> /dev/null; then
    echo "ATENCAO: Ollama nao encontrado. Instale o Ollama e baixe o llama3.2 para ter acesso as funcoes de IA."
else
    if ! ollama list | grep -q "llama3.2"; then
        echo "ATENCAO: Modelo llama3.2 nao encontrado no Ollama. Execute 'ollama pull llama3.2'."
    fi
fi

echo "[1/4] Criando ambiente virtual (.venv)..."
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
else
    echo "Ambiente virtual ja existe."
fi

echo "[2/4] Ativando ambiente virtual e instalando dependencias..."
source .venv/bin/activate
pip install -r requirements.txt

echo "[3/4] Inicializando banco de dados..."
echo "Apagando banco antigo e criando schema limpo (Idempotente)..."
python scripts/limpar_banco.py
python scripts/init_db.py
python scripts/cadastrar_motores.py
python scripts/atualizar_associacoes_ativos.py

echo "[4/4] Inicializando os servicos do Predicta CS03..."
echo ""
echo "Iniciando o Simulador IoT em background..."
python scripts/simulador_iot_stream.py &
IOT_PID=$!

echo "Iniciando o Dashboard..."
python scripts/run_dashboard.py

# Ao fechar o dashboard (Ctrl+C), mata o simulador também
kill $IOT_PID
