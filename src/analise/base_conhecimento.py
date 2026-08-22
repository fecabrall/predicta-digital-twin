"""
Módulo de Base de Conhecimento para o Mini-RAG.
Indexa documentos usando FAISS e sentence-transformers.
"""

import logging
from pathlib import Path
from typing import List, Tuple

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

logger = logging.getLogger(__name__)

# Configura path
PROJECT_ROOT = Path(__file__).resolve().parents[2]
MANUAIS_DIR = PROJECT_ROOT / "data" / "manuais"

# Configuração do modelo e índice
MODEL_NAME = "all-MiniLM-L6-v2"
DIMENSION = 384  # Dimensão dos embeddings deste modelo


class BaseConhecimento:
    """Implementa um Mini-RAG (Retrieval-Augmented Generation) com FAISS."""
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._inicializado = False
        return cls._instance

    def __init__(self):
        if not self._inicializado:
            self.model = SentenceTransformer(MODEL_NAME)
            self.index = faiss.IndexFlatL2(DIMENSION)
            self.textos_indexados = []
            self._carregar_documentos()
            self._inicializado = True

    def _carregar_documentos(self) -> None:
        """Lê todos os PDFs ou TXTs no diretório de manuais e indexa em blocos."""
        logger.info("Carregando manuais para a base de conhecimento RAG...")
        
        MANUAIS_DIR.mkdir(parents=True, exist_ok=True)
        
        # Focamos em txt e md
        documentos = list(MANUAIS_DIR.glob("*.txt")) + list(MANUAIS_DIR.glob("*.md"))
        if not documentos:
            logger.warning("Nenhum arquivo encontrado em %s", MANUAIS_DIR)
            return

        for doc in documentos:
            conteudo = doc.read_text(encoding="utf-8")
            tamanho_chunk = 500
            overlap = 50
            
            for i in range(0, max(1, len(conteudo) - overlap), tamanho_chunk - overlap):
                chunk = conteudo[i:i + tamanho_chunk].strip()
                if len(chunk) > 20:
                    self.textos_indexados.append(chunk)

        if self.textos_indexados:
            logger.info("Indexando %d blocos de texto no FAISS...", len(self.textos_indexados))
            embeddings = self.model.encode(self.textos_indexados)
            embeddings_np = np.array(embeddings).astype("float32")
            self.index.add(embeddings_np)
            logger.info("Indexação concluída.")

    def buscar_contexto(self, query: str, top_k: int = 2) -> List[str]:
        """Busca os trechos mais relevantes para a query informada."""
        if not self.textos_indexados:
            return []
            
        q_embedding = self.model.encode([query]).astype("float32")
        distancias, indices = self.index.search(q_embedding, top_k)
        
        resultados = []
        for idx in indices[0]:
            if idx >= 0 and idx < len(self.textos_indexados):
                resultados.append(self.textos_indexados[idx])
        return resultados

