import json
import os
from config.logger import sory_logger

NEXUS_PATH = "storage/nexos/memory.json"

class MemoryNexus:
    def __init__(self):
        self.data = self._load_storage()

    def _load_storage(self):
        if os.path.exists(NEXUS_PATH):
            try:
                with open(NEXUS_PATH, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                sory_logger.error(f"Erro ao carregar nexo: {e}")
        return {"history": [], "facts": []}

    def save_chat(self, user_msg, sory_msg):
        self.data["history"].append({"user": user_msg, "sory": sory_msg})
        # Manter os últimos 20 para contexto rápido
        if len(self.data["history"]) > 20:
            self.data["history"].pop(0)
        self._persist()

    def add_fact(self, fact):
        self.data["facts"].append(fact)
        self._persist()

    def _persist(self):
        try:
            with open(NEXUS_PATH, 'w', encoding='utf-8') as f:
                json.dump(self.data, f, indent=4, ensure_ascii=False)
        except Exception as e:
            sory_logger.error(f"Erro ao persistir nexo: {e}")

    def get_context(self):
        """Retorna o histórico formatado para o prompt."""
        context = ""
        for entry in self.data["history"]:
            context += f"Usuário: {entry['user']}\nSory: {entry['sory']}\n"
        return context
