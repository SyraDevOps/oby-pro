import json
import os
import numpy as np
import psutil
from config.logger import sory_logger

class MemoryEngine:
    def __init__(self, encryption_key=None):
        # Checagem de Estresse do Hardware
        mem = psutil.virtual_memory()
        self.lean_mode = mem.percent > 90
        
        self.model = None
        if not self.lean_mode:
            sory_logger.info("Inicializando SentenceTransformer (Memória Vetorial)...")
            try:
                from sentence_transformers import SentenceTransformer
                self.model = SentenceTransformer('all-MiniLM-L6-v2')
            except Exception as e:
                sory_logger.error(f"Erro ao carregar modelo de embeddings: {e}")
                self.lean_mode = True
        else:
            sory_logger.warning("MEMÓRIA CRÍTICA: Ativando Modo Inteligência Coletiva (Sem Embeddings Locais).")

        self.db_path = 'storage/nexos/database.json'
        self.vec_path = 'storage/nexos/vectors.npy'
        self.encryption_key = encryption_key
        
        self.database = []
        self.vectors = []
        self.anonymous_mode = False
        
        # Garantir diretórios existem
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        # os.makedirs('storage/keys', exist_ok=True) # Deferido para o futuro
        
        self.load_memory()

    def _get_fernet(self):
        """Implementação deferida conforme solicitação."""
        # if not self.encryption_key: return None
        # try:
        #     import base64
        #     from cryptography.fernet import Fernet
        #     return Fernet(self.encryption_key)
        # except:
        #     return None
        return None

    def load_memory(self):
        if os.path.exists(self.db_path) and os.path.exists(self.vec_path):
            try:
                # Carregar Vetores
                self.vectors = np.load(self.vec_path).tolist()
                
                # Carregar Database (com tentativa de decriptação)
                with open(self.db_path, 'rb') as f:
                    data = f.read()
                
                # Lógica de decriptação comentada (Futura implementação)
                # fernet = self._get_fernet()
                # if fernet and data.startswith(b'gAAAA'): 
                #     ...
                
                # Tentar carregar como JSON plano (compatibilidade/Padrão Atual)
                try:
                    self.database = json.loads(data.decode('utf-8'))
                except:
                    self.database = []
                
                sory_logger.info(f"Memória ativa: {len(self.database)} registros.")
            except Exception as e:
                sory_logger.error(f"Erro ao carregar arquivos de memória: {e}")
                self.database = []
                self.vectors = []
        else:
            self.database = []
            self.vectors = []

    def save_note(self, content: str, category: str = "geral", level: str = "ephemeral"):
        """
        Arquiva uma nota, fato ou memória importante no núcleo de dados vetorial.
        Use esta ferramenta sempre que o usuário pedir para 'lembrar', 'anotar' ou 'arquivar' algo.
        Levels: 'core_fact' (permanente e injetado), 'ephemeral' (recuperado por busca).
        """
        if self.anonymous_mode:
            return "Protocolo Fantasma ativo: Cristalização de memórias bloqueada por segurança."

        try:
            vector = self.model.encode(content).tolist() if self.model else []
            
            entry = {
                "id": len(self.database),
                "content": content,
                "category": category,
                "level": level,
                "has_vector": self.model is not None
            }
            
            self.database.append(entry)
            self.vectors.append(vector)
            
            self._persist()
            
            status_msg = "integrada com sucesso" if self.model else "integrada em Modo Lean (Sem Vetores)"
            return f"Nota [{level}] {status_msg}. O sistema registrou a informação."
        except Exception as e:
            sory_logger.error(f"Erro ao salvar nota: {e}")
            return "Falha ao gravar na matriz de memória. O registro foi perdido no vácuo."

    def delete_note(self, note_id: int):
        """Deleta uma nota da memória permanente."""
        try:
            if 0 <= note_id < len(self.database):
                removed = self.database.pop(note_id)
                self.vectors.pop(note_id)
                self._persist()
                return f"Nota #{note_id} ('{removed['content'][:20]}...') deletada da existência."
            return f"Erro: Nota #{note_id} não encontrada no nexo."
        except Exception as e:
            return f"Falha ao deletar: {e}"

    def edit_note(self, note_id: int, new_content: str):
        """Edita o conteúdo de uma nota existente."""
        try:
            if 0 <= note_id < len(self.database):
                self.database[note_id]['content'] = new_content
                # Recalcular vetor apenas se não estiver em lean_mode
                if not self.lean_mode and self.model:
                    self.vectors[note_id] = self.model.encode(new_content).tolist()
                self._persist()
                return f"Nota #{note_id} atualizada com o novo comando."
            return f"Erro: Nota #{note_id} não mapeada."
        except Exception as e:
            return f"Falha na edição: {e}"

    def _persist(self):
        """Persistência em disco com encriptação opcional."""
        data_bytes = json.dumps(self.database, ensure_ascii=False, indent=2).encode('utf-8')
        
        # fernet = self._get_fernet()
        # if fernet:
        #     data_to_save = fernet.encrypt(data_bytes)
        #     sory_logger.info("Database persistido com encriptação.")
        # else:
        #     data_to_save = data_bytes
        #     sory_logger.info("Database persistido em modo plano.")
        
        data_to_save = data_bytes
        sory_logger.info("Database persistido em modo plano (SOTA Proativo).")
            
        with open(self.db_path, 'wb') as f:
            f.write(data_to_save)
        np.save(self.vec_path, np.array(self.vectors))

    def get_core_facts(self):
        """Recupera todos os fatos marcados como core_fact."""
        return [f"[{item['category']}] {item['content']}" for item in self.database if item.get('level') == 'core_fact']

    def search_memory(self, query: str, top_k: int = 3):
        """
        Recupera as memórias mais relevantes baseadas em contexto semântico.
        Fallback para busca por palavras-chave se o modelo estiver offline.
        """
        if not self.database:
            return "Memória vazia. O sistema ainda não foi semeado com dados."

        # MODO LEAN / FALLBACK: Busca por palavras-chave
        if self.model is None or self.lean_mode:
            sory_logger.info(f"Buscando na memória (Keyword Match): {query}")
            query_words = set(query.lower().split())
            results = []
            for item in self.database:
                content_lower = item['content'].lower()
                if any(word in content_lower for word in query_words):
                    results.append(f"[{item['category']}] {item['content']}")
            
            if not results: return "Nenhuma memória correlacionada via palavras-chave."
            return "Memórias recuperadas (Filtro Simbólico):\n" + "\n".join(results[:top_k])

        # MODO SOTA: Busca Vetorial
        sory_logger.info(f"Buscando na memória (Vetor): {query}")
        try:
            query_vec = self.model.encode(query)
            similarities = np.dot(self.vectors, query_vec)
            best_indices = np.argsort(similarities)[-top_k:][::-1]
            
            results = []
            for i in best_indices:
                results.append(f"[{self.database[i]['category']}] {self.database[i]['content']}")
            
            return "Memórias recuperadas:\n" + "\n".join(results)
        except Exception as e:
            sory_logger.error(f"Erro ao buscar memória: {e}")
            return "Erro ao acessar o banco de dados neural. As sinapses falharam."
