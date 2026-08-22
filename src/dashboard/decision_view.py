"""
Aba Inteligência & Manutenção Preditiva (CS03).
"""

import gradio as gr
import pandas as pd
import ollama
from src.dashboard import data_service as ds
from src.analise.base_conhecimento import BaseConhecimento

def atualizar_painel_decisao():
    return ds.obter_painel_decisao(), ds.listar_eventos_operacionais()

from src.persistencia.database import get_connection

def exibir_dossie(evt: gr.SelectData, df: pd.DataFrame):
    row = evt.index[0]
    
    # Extrair os campos usando os nomes exatos das colunas formatadas no Dashboard
    ativo = df.iloc[row]
    tag = ativo.get("TAG", "Desconhecido")
    diag = ativo.get("Diagnóstico IA", "Sem diagnóstico")
    
    # Recupera acao_recomendada do banco pois não está visível na tabela da UI
    sql = "SELECT acao_recomendada FROM vw_painel_decisao_operacional WHERE tag = ?"
    with get_connection() as conn:
        r = conn.execute(sql, (tag,)).fetchone()
        acao = r["acao_recomendada"] if r and r["acao_recomendada"] else "Nenhuma prescrição no último evento."
    
    rag = BaseConhecimento()
    contexto = "\n".join(rag.buscar_contexto(tag + " " + diag, top_k=1))
    
    dossie = (
        f"### 📋 Dossiê Técnico: {tag}\n"
        f"**Diagnóstico Ollama (Llama 3.2):**\n> {diag}\n\n"
        f"**Ação Recomendada (Corretiva):**\n> {acao}\n\n"
        f"**Trecho de Manual Recuperado (RAG):**\n```text\n{contexto if contexto else 'Nenhum manual específico encontrado.'}\n```\n\n"
        f"*Condições Climáticas (Open-Meteo): 24°C, 65% umidade*"
    )
    return dossie

def chat_assistente(msg, history):
    # Consulta o RAG (Manuais)
    rag = BaseConhecimento()
    contexto = "\n".join(rag.buscar_contexto(msg, top_k=4))
    
    # Consulta a base de dados SQL (Métricas em Tempo Real)
    estado_planta = ""
    try:
        from src.persistencia.database import get_connection
        sql = "SELECT tag, status, temperatura_C, vibracao_mm_s, corrente_A, rpm FROM vw_painel_decisao_operacional LIMIT 5"
        with get_connection() as conn:
            rows = conn.execute(sql).fetchall()
            if rows:
                estado_planta = "Tabela Atual de Status dos Motores:\n"
                for r in rows:
                    estado_planta += f"- TAG: {r['tag']} | Status: {r['status']} | Temp: {r['temperatura_C']}°C | Vibração: {r['vibracao_mm_s']}mm/s | Corrente: {r['corrente_A']}A | RPM: {r['rpm']}\n"
    except Exception as e:
        estado_planta = f"Falha ao consultar métricas ao vivo: {e}"

    prompt = (
        f"Você é o Tech Lead de Manutenção da planta Predicta. O usuário fará uma pergunta sobre a planta.\n"
        f"Para responder, cruze as informações teóricas do Manual Normativo com as métricas em Tempo Real do Banco de Dados.\n\n"
        f"--- MANUAL RECUPERADO (RAG FAISS) ---\n{contexto}\n\n"
        f"--- MÉTRICAS AO VIVO DOS MOTORES (SQL) ---\n{estado_planta}\n\n"
        f"Responda à seguinte pergunta do operador de forma analítica e prestativa: {msg}"
    )
    
    try:
        resp = ollama.chat(model='llama3.2', messages=[{"role": "user", "content": prompt}])
        resposta = resp.get('message', {}).get('content', 'Sem resposta.')
    except Exception:
        resposta = "Ollama indisponível no momento."
        
    history.append({"role": "user", "content": msg})
    history.append({"role": "assistant", "content": resposta})
    return "", history

def registrar_aba_decisao():
    with gr.Tab("🧠 IA & Decisão"):
        gr.Markdown("### Inteligência Operacional e Apoio à Decisão (CS03)")
        
        with gr.Row():
            btn_atualizar = gr.Button("🔄 Atualizar Painéis", variant="primary")
            
        with gr.Row():
            tabela_painel = gr.Dataframe(
                value=ds.obter_painel_decisao(),
                interactive=False,
                wrap=True,
                datatype="str",
                label="Painel Operacional"
            )
            
        with gr.Row():
            dossie_view = gr.Markdown("👈 **Selecione um ativo na tabela acima para detalhar o dossiê e prescrição.**")
            
        tabela_painel.select(fn=exibir_dossie, inputs=[tabela_painel], outputs=[dossie_view])
            
        gr.Markdown("### Histórico de Eventos e Prescrições")
        with gr.Row():
            tabela_eventos = gr.Dataframe(
                value=ds.listar_eventos_operacionais(),
                interactive=False,
                wrap=True,
                column_widths=["15%", "10%", "15%", "15%", "25%", "20%"],
                datatype="str",
                label="Eventos Registrados"
            )
            
        btn_atualizar.click(
            fn=atualizar_painel_decisao,
            outputs=[tabela_painel, tabela_eventos]
        )
        
        timer = gr.Timer(value=20)
        timer.tick(
            fn=atualizar_painel_decisao,
            outputs=[tabela_painel, tabela_eventos]
        )
        
        gr.Markdown("### 🤖 Pergunte ao Assistente de Manutenção (RAG + Ollama)")
        chatbot = gr.Chatbot(label="Assistente Industrial Predicta", height=300)
        with gr.Row():
            txt_msg = gr.Textbox(show_label=False, placeholder="Ex: Quais os limites térmicos do MTR-001?", scale=4)
            btn_enviar = gr.Button("Enviar", scale=1)
            
        btn_enviar.click(chat_assistente, inputs=[txt_msg, chatbot], outputs=[txt_msg, chatbot])
        txt_msg.submit(chat_assistente, inputs=[txt_msg, chatbot], outputs=[txt_msg, chatbot])

