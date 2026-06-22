# 🏭 Predicta — RPA Industrial (FIAP 2026)

> **Challenge Sprint 01 (baseline)** + **Challenge Sprint 02 (evolução incremental)**  
> Telemetria de motores industriais, detecção de anomalias, cadastro operacional (TAG/localização) e *Digital Twin* no dashboard.

---

## Branches e documentação de referência

| Branch | Papel |
|--------|--------|
| **`main`** | Linha principal do Git: costuma concentrar a **entrega estável**; após *merge* da CS02, pode conter **CS01 + CS02** no mesmo código-base. |
| **`cs02-evolucao`** | Branch recomendada para **desenvolver** exclusivamente a CS02 até abrir **Pull Request** para `main`. |

**Documentação formal da CS01 (estilo de relatório acadêmico):** arquivo **`Documentação CS01-RPA.pdf`** (material da Sprint 01). Use-o como **base de tom, seções e formatação**; este repositório **não remove** esse documento — apenas evolui o código e acrescenta relatórios Markdown da CS02 em `docs/`.  
*Opcional:* copie o PDF para `docs/referencias/` no seu clone se quiser mantê-lo ao lado do código (o `.gitignore` não bloqueia essa pasta).

---

## 📑 Sumário

- [👥 Equipe Predicta](#-equipe-predicta)
- [Challenge Sprint 01 — Baseline](#cs01-baseline)
- [Challenge Sprint 02 — Evolução](#cs02-evolucao)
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

---

## 📄 Licença

Trabalho acadêmico — **FIAP 2026**. Uso educacional.
