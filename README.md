# 🏭 Predicta — RPA Industrial & Inteligência Operacional (FIAP 2026)

> **Challenge Sprint 01 (Baseline)** + **Challenge Sprint 02 (Digital Twin)** + **Challenge Sprint 03 (IA & Apoio à Decisão)**  
> Telemetria em tempo real, enriquecimento via Web Scraping resiliente, diagnósticos por Small Language Models locais (Ollama Llama 3.2), Mini-RAG vetorial (FAISS) e extensibilidade MCP.

---

## Branches e documentação de referência

| Branch | Papel |
|--------|--------|
| **`main`** | Linha principal do Git: costuma concentrar a **entrega estável**; após *merge* da CS02, pode conter **CS01 + CS02** no mesmo código-base. |
| **`cs02-evolucao`** | Branch recomendada para **desenvolver** exclusivamente a CS02 até abrir **Pull Request** para `main`. |

*Opcional:* copie o PDF para `docs/referencias/` no seu clone se quiser mantê-lo ao lado do código (o `.gitignore` não bloqueia essa pasta).

---

## 🚀 Como Avaliar Rapidamente (Para o Professor)

Este repositório foi construído para ser **"Deploy-Ready"**. Para facilitar a avaliação sem precisar digitar múltiplos comandos ou se preocupar com dependências, criamos scripts de auto-execução. Eles criarão o ambiente virtual, instalarão as bibliotecas, limparão/iniciarão o banco de dados e abrirão os painéis.

### Se você usa Windows:
1. Abra a pasta do projeto.
2. Dê um duplo clique no arquivo **`run_windows.bat`**.
3. Duas janelas pretas (CMD) se abrirão (uma para o Stream IoT e outra para o Dashboard) e o painel abrirá automaticamente.

### Se você usa Mac ou Linux:
1. Abra o terminal na pasta do projeto.
2. Execute o comando: `./run_unix.sh`

> **Aviso sobre IA (Ollama):** O sistema utiliza o Ollama local (modelo Llama 3.2) para a inteligência de diagnósticos. Os scripts testam se o Ollama está rodando na sua máquina. Caso não esteja, o painel abrirá e funcionará normalmente, mas o Chatbot de manutenção poderá retornar erro de *timeout*.

---

## 📑 Sumário

- [👥 Equipe Predicta](#-equipe-predicta)
- [Challenge Sprint 01 — Baseline](#cs01-baseline)
- [Challenge Sprint 02 — Evolução](#cs02-evolucao)
- [Challenge Sprint 03 — Inteligência & Automação Avançada](#cs03-inteligencia)
- [📄 Licença](#-licença)

---

## 👥 Equipe Predicta

| Nome Completo                          | RM         |
| -------------------------------------- | ---------- |
| Augusto de Oliveira Codo               | RM 562080  |
| Felipe de Oliveira Cabral              | RM 561720  |
| Gabriel Tonelli Avelino dos Santos     | RM 564705  |
| Sofia Bueris Netto de Souza            | RM 565818  |
| Vinicius Adrian Siqueira de Oliveira   | RM 564962  |

---

<a id="cs01-baseline"></a>
<details>
<summary><strong>Challenge Sprint 01 — Baseline</strong> (telemetria, persistência, anomalias, dashboard original)</summary>

### Objetivo da Sprint 01

Automatizar o fluxo **CSV → validação → SQLite → análise de anomalias → dashboard**, simulando ingestão de sensores IoT em motores elétricos industriais.

### Visão geral

- **Coleta** de dados em CSV (`leituras_<CODIGO_MOTOR>.csv`)
- **Validação e normalização** das leituras
- **Persistência** em SQLite
- **Detecção e classificação** de anomalias (severidade)
- **Dashboard** Gradio (abas: Visão Geral, Motores, Telemetria, Anomalias)
- **Logs** estruturados

### Problema de negócio

Motores industriais param sem aviso prévio, causando prejuízos em linhas de produção. Manutenção preditiva exige *pipeline* robusto e auditável.

### Solução (CS01)

*Pipeline* RPA modular em Python: do CSV bruto ao dashboard, com histórico em banco e rastreabilidade via logs.

### Arquitetura (CS01)

```text
┌────────────────────────────────────────────┐
│  data/raw/*.csv  (CSVs de entrada)         │
└──────────────────┬─────────────────────────┘
                   ▼
┌────────────────────────────────────────────┐
│  PIPELINE RPA (src/coleta/pipeline.py)     │
│   Extract → Transform → Load               │
└──────────────────┬─────────────────────────┘
                   ▼
┌────────────────────────────────────────────┐
│  SQLite (database/motores.db)              │
│  + data/processed/  (CSVs já ingeridos)    │
└──────────────────┬─────────────────────────┘
                   ▼
┌────────────────────────────────────────────┐
│  ANÁLISE (src/analise/analisador.py)       │
│   Detecção e classificação de anomalias   │
└──────────────────┬─────────────────────────┘
                   ▼
┌────────────────────────────────────────────┐
│  Dashboard Gradio + Logs estruturados      │
└────────────────────────────────────────────┘
```

### Stack técnica

| Camada               | Tecnologia          |
| -------------------- | ------------------- |
| Linguagem            | Python 3.12         |
| Banco de Dados       | SQLite 3            |
| Manipulação de dados | Pandas              |
| Dashboard            | Gradio + Plotly     |
| Logs                 | `logging` (stdlib)  |

### Como executar (somente fluxo CS01)

**Pré-requisitos:** Python 3.12+, Git.

**1. Clone e ambiente virtual**

**Windows (PowerShell):**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**2. Dependências e banco**

```bash
pip install -r requirements.txt
python scripts/init_db.py
python scripts/cadastrar_motores.py
```

**3. Dados de telemetria (apenas leituras)**

**Windows (PowerShell):** `Copy-Item data/samples/leituras_*.csv data/raw/`  
**Linux / macOS:** `cp data/samples/leituras_*.csv data/raw/`

> O *pipeline* espera arquivos `leituras_<CODIGO_MOTOR>.csv` em `data/raw/`. Após processar, move para `data/processed/` com *timestamp*.

**4. Pipeline, análise e dashboard**

```bash
python scripts/executar_pipeline.py
python scripts/analisar_leituras.py
python scripts/run_dashboard.py
```

Abra **http://localhost:7860** e utilize as quatro abas originais.


### Estrutura relevante (visão CS01)

```text
rpa-cs01/
├── data/raw|processed|samples/
├── database/schema.sql
├── scripts/
│   ├── init_db.py
│   ├── cadastrar_motores.py
│   ├── executar_pipeline.py
│   ├── analisar_leituras.py
│   ├── run_dashboard.py
│   ├── diagnostico_banco.py
│   ├── inspecionar_db.py
│   ├── limpar_banco.py
│   └── validar_deteccao.py
└── src/
    ├── analise/
    ├── coleta/
    ├── dashboard/   (app.py, data_service.py, theme.py)
    └── persistencia/ (database, motor, leitura, anomalia)
```

### Decisões técnicas (CS01)

- SQLite embarcado; arquitetura em camadas; *repository pattern*; convenção `leituras_<CODIGO>.csv`; logs em `logs/`; dados gerados localmente conforme `.gitignore`.

### Funcionalidades do dashboard (CS01)

- **Visão Geral**, **Motores**, **Telemetria**, **Anomalias** (aba Digital Twin é **CS02** — ver seção dobrável seguinte).

### Scripts utilitários (CS01)

| Script | Função |
|--------|--------|
| `scripts/diagnostico_banco.py` | Diagnóstico do banco |
| `scripts/inspecionar_db.py` | Inspeção rápida |
| `scripts/limpar_banco.py` | Reset para testes |
| `scripts/validar_deteccao.py` | Testes da lógica de detecção |

</details>

<a id="cs02-evolucao"></a>
<details>
<summary><strong>Challenge Sprint 02 — Evolução</strong> (TAG, planta, placa simulada, Digital Twin, auditoria)</summary>

### Objetivo da Sprint 02

Contextualizar o ativo na planta industrial: **hierarquia** (planta → área → linha → localização), **TAG única**, **coordenadas** para mapa, **dados técnicos da placa** (via JSON pós-OCR simulado), **auditoria** e **aba Digital Twin Operacional** no Gradio — **sem remover** as funcionalidades da CS01.

### O que a CS02 adiciona

- Tabelas: `plantas`, `areas`, `linhas`, `localizacoes`, `associacoes_ativos`, `dados_placa_motor`, `auditoria_operacional` + *views* `vw_*` (ver `database/schema.sql`).
- Scripts: `atualizar_associacoes_ativos.py`, `processar_placas_motores.py`, `validar_cs02.py`.
- Módulos: `src/cadastro_ativo/`, repositórios adicionais em `src/persistencia/`, `src/dashboard/operational_view.py`.

### Arquitetura (CS01 + CS02)

```text
data/raw/*.csv (telemetria)          data/raw/cadastro_ativos.csv
         │                                    │
         ▼                                    ▼
  Pipeline CS01 (coleta)            RPA associação CS02
         │                                    │
         └──────────────┬─────────────────────┘
                        ▼
                 SQLite (motores + leituras + hierarquia CS02 + placa + auditoria)
                        ▼
            Análise (anomalias) + Dashboard (4 abas CS01 + Digital Twin CS02)
```

### Como executar (fluxo completo para demonstração CS02)

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python scripts/init_db.py
python scripts/cadastrar_motores.py

mkdir -p data/raw/placas_extraidas
cp data/samples/leituras_*.csv data/raw/
cp data/samples/cadastro_ativos_sample.csv data/raw/cadastro_ativos.csv
cp data/samples/placas_extraidas/*.json data/raw/placas_extraidas/

python scripts/executar_pipeline.py
python scripts/atualizar_associacoes_ativos.py
python scripts/processar_placas_motores.py
python scripts/analisar_leituras.py
python scripts/validar_cs02.py
python scripts/run_dashboard.py
```

**Windows (PowerShell)**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python scripts/init_db.py
python scripts/cadastrar_motores.py

New-Item -ItemType Directory -Force data\raw\placas_extraidas
Copy-Item data\samples\leituras_*.csv data\raw\
Copy-Item data\samples\cadastro_ativos_sample.csv data\raw\cadastro_ativos.csv
Copy-Item data\samples\placas_extraidas\*.json data\raw\placas_extraidas\

python scripts/executar_pipeline.py
python scripts/atualizar_associacoes_ativos.py
python scripts/processar_placas_motores.py
python scripts/analisar_leituras.py
python scripts/validar_cs02.py
python scripts/run_dashboard.py
```

**Dashboard:** http://localhost:7860

### Aba “Digital Twin Operacional”

1. Navegue **Planta → Área → Linha → TAG** ou use **Buscar TAG**.  
2. Veja **status visual**, **última leitura** (temperatura, vibração, corrente, tensão, RPM) e **dados da placa** (quando existirem).  
3. Altere a **métrica** do histórico e o **mapa** (*scatter* com coordenadas).  
4. Perfis **manutenção / engenharia / admin** são **demonstrativos** (sem autenticação real).

### TAGs de exemplo

- `MTR-L01-BOM-001` (motor `MTR-001`)  
- `MTR-L01-EST-002` (`MTR-002`)  
- `MTR-L02-CMP-003` (`MTR-003`)  
- `MTR-UTIL-EXA-004` (`MTR-004`)  
- `MTR-ENV-TRP-005` (`MTR-005`)

### Testes e validação

```bash
pytest tests/ -q
python scripts/validar_cs02.py
```

### Documentação CS02 (Markdown + Word)

| Arquivo | Uso |
|---------|-----|
| `docs/CS02_DOCUMENTO_TECNICO.md` | Fonte versionável (*markdown*) |
| `docs/CS02_DOCUMENTO_TECNICO_PARA_WORD.txt` | Colar no Word/Google Docs → exportar PDF |
| `docs/CS02_ROTEIRO_VIDEO.md` | Roteiro 3–5 min com tempos e comandos |
| `docs/CS02_CHECKLIST_ADERENCIA.md` | Matriz enunciado × implementação |

### Entregáveis CS02 (mapeamento)

| Entregável | Onde |
|------------|------|
| RPA associação | `src/cadastro_ativo/`, `scripts/atualizar_associacoes_ativos.py` |
| RPA placa (JSON) | `src/cadastro_ativo/placa_pipeline.py`, `scripts/processar_placas_motores.py` |
| Digital Twin | `src/dashboard/operational_view.py` |
| Validação | `scripts/validar_cs02.py` |

### Limitações (CS02)

- OCR real **não** está no repositório; usa-se JSON estruturado.  
- Controle de perfis na UI é **acadêmico**, não segurança de produção.

### Estrutura completa do repositório (pós-CS02)

```text
rpa-cs01/
├── data/
├── database/
├── docs/
├── logs/
├── scripts/   (+ atualizar_associacoes_ativos, processar_placas_motores, validar_cs02)
└── src/
    ├── analise/
    ├── cadastro_ativo/
    ├── coleta/
    ├── dashboard/   (+ operational_view.py)
    └── persistencia/ (+ repositórios CS02)
```

*(Árvore resumida; detalhes nos arquivos fonte.)*

</details>

<a id="cs03-inteligencia"></a>
<details>
<summary><strong>Challenge Sprint 03 — Inteligência & Automação Avançada</strong> (Agentes de IA, RAG, Web Scraping e MCP)</summary>

### Objetivo da Sprint 03

Elevar o sistema a um **Nível 4 de Maturidade Digital Industrial**. Transformamos o sistema reativo em um ecossistema inteligente, capaz de analisar manuais, prever ações com IA Generativa, buscar contexto climático da planta em tempo real e orquestrar eventos sem interferência humana.

### O que a CS03 adiciona

- **Agentic RPA com Llama 3.2 (Ollama):** O sistema não apenas detecta o problema; ele emite diagnósticos profundos de engenharia para falhas nos motores usando IA local.
- **RAG com FAISS e Sentence-Transformers:** O modelo embasa as decisões de manutenção lendo manuais operacionais reais através da Busca Semântica em banco de dados vetorial.
- **Web Scraping Avançado (Scrapling + Fallback Automático):** Os dados técnicos dos motores (RPM, correntes, tensão) são atualizados em tempo real via scraping de um catálogo web normativo.
- **Model Context Protocol (MCP):** Arquitetura moderna de abstração para conexão e escalabilidade segura de ferramentas do sistema via protocolos padronizados de IA.
- **Integração Open-Meteo:** O motor de contexto ganha ciência de fatores ambientais locais (temperatura da planta, clima) que influenciam a operação.
- **Ecossistema Vivo e Assíncrono:** O `simulador_iot_stream.py` com o `orquestrador_eventos.py` rodam um ciclo contínuo ininterrupto.
- **Aba '🧠 IA & Decisão':** O Gradio recebe a nova aba contendo Painel de Eventos, Chatbot integrado aos manuais da planta e alertas em tempo real.

### Arquitetura (CS01 + CS02 + CS03)

```text
 ┌──────────────────────────────────────────────┐
 │                  Scrapling                   │  <-- Atualiza specs (Scraping)
 └──────────────────────┬───────────────────────┘
                        ▼
 ┌──────────────────────────────────────────────┐
 │             Simulador IoT Stream             │  <-- Telemetria Real-Time
 └──────────────────────┬───────────────────────┘
                        ▼
 ┌──────────────────────────────────────────────┐
 │                Banco de Dados                │  <-- SQL Relacional (CRUD Autônomo)
 └──────────────────────┬───────────────────────┘
                        ▼
 ┌──────────────────────────────────────────────┐
 │        Orquestrador de Eventos (RPA)         │  <-- Transacional (Eventos)
 └──────────────────────┬───────────────────────┘
                        ▼
 ┌──────────────────────────────────────────────┐
 │            Motor de Decisão (IA)             │  <-- Ollama + FAISS RAG
 └──────────────────────┬───────────────────────┘
                        ▼
 ┌──────────────────────────────────────────────┐
 │        Dashboard Operacional (Gradio)        │  <-- Visões + Dossiê de IA
 └──────────────────────────────────────────────┘
```

### Como executar (fluxo completo para demonstração CS03)

**macOS / Linux**

```bash
# 1. Ative seu ambiente e instale dependências da CS03
source .venv/bin/activate
pip install -r requirements.txt

# 2. Inicialize o banco limpo e cadastre motores base
python scripts/limpar_banco.py
python scripts/init_db.py
python scripts/cadastrar_motores.py
python scripts/atualizar_associacoes_ativos.py

# 3. Inicialize os serviços de base (Opcional, porém recomendado para rodar IA)
# Garanta que a API local do Ollama está ativa com o modelo Llama 3.2:
# ollama run llama3.2

# 4. Rode a esteira completa End-to-End da CS03 (Validação e Inicialização)
python scripts/validar_cs03.py

# 5. Inicie o Stream de IoT Autônomo em um terminal
python scripts/simulador_iot_stream.py

# 6. Em outro terminal, suba o Painel de Controle Integrado
python scripts/run_dashboard.py
```

**Dashboard:** Abra no navegador http://localhost:7860

Navegue para a nova aba **"🧠 IA & Decisão"**:
1. Veja o painel de **Diagnóstico Autônomo de Engenharia**, mostrando a severidade e causa raiz calculada pelo Ollama.
2. Interaja com o **Chatbot Mestre de Manutenção**, que tem o contexto completo da planta via RAG (FAISS) e MCP.
3. Observe como os alertas de telemetria pipocam via **Painel Operacional**.

### Valor de Negócio CS03

Esse pipeline foi pensado de forma aderente à **Industria 4.0**. O RAG permite que a IA tome decisões restritas ao manual de catálogo daquele modelo de motor específico, reduzindo alucinações (Zero Hallucination Tolerance). A camada Open-Meteo evita falsos-positivos termográficos ao levar em conta frentes frias ou ondas de calor na planta.

</details>

---

## 📄 Licença

Trabalho acadêmico — **FIAP 2026**. Uso educacional.
