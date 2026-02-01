import requests
from config.logger import sory_logger

class IOTBridge:
    """
    Interface proativa com dispositivos Syra Home (ESP8266).
    Controla dispositivos na rede local via protocolos Syra-Node.
    """
    def __init__(self, base_url="http://Syra-Home-SYRA0156326.local"):
        self.base_url = base_url

    def get_node_info(self):
        """Consulta o status e informações básicas do Node Syra-Home."""
        sory_logger.info(f"IoT: Consultando Node em {self.base_url}")
        try:
            res = requests.get(f"{self.base_url}/info", timeout=3)
            return res.json()
        except Exception as e:
            sory_logger.error(f"IoT Error (/info): {e}")
            return {"error": "Node inacessível ou desconectado da rede."}

    def list_devices(self):
        """Lista todos os dispositivos registrados no Node."""
        try:
            res = requests.get(f"{self.base_url}/dispositivos", timeout=3)
            return res.json()
        except Exception as e:
            sory_logger.error(f"IoT Error (/dispositivos): {e}")
            return {"error": "Falha ao listar dispositivos locais."}

    def register_device(self, name: str):
        """Registra um novo dispositivo escravo no Node."""
        try:
            res = requests.post(f"{self.base_url}/dispositivos", data={"name": name}, timeout=3)
            return res.json()
        except Exception as e:
            sory_logger.error(f"IoT Error (POST /dispositivos): {e}")
            return {"error": "Falha ao registrar dispositivo."}

    def unregister_device(self, name: str):
        """Remove um dispositivo do registro do Node."""
        try:
            res = requests.delete(f"{self.base_url}/dispositivos", params={"name": name}, timeout=3)
            return res.json()
        except Exception as e:
            sory_logger.error(f"IoT Error (DELETE /dispositivos): {e}")
            return {"error": "Falha ao remover dispositivo."}

    def send_bridge_message(self, to: str, data: str, sender: str = "Sory-Python"):
        """Envia uma mensagem de comando/dados via Bridge para um dispositivo específico."""
        try:
            payload = {"to": to, "from": sender, "data": data}
            res = requests.post(f"{self.base_url}/bridge", data=payload, timeout=3)
            return res.json()
        except Exception as e:
            sory_logger.error(f"IoT Error (POST /bridge): {e}")
            return {"error": "Falha ao enviar mensagem via bridge."}

    def get_bridge_messages(self, device: str):
        """Consulta mensagens pendentes na bridge para um dispositivo."""
        try:
            res = requests.get(f"{self.base_url}/bridge", params={"device": device}, timeout=3)
            return res.json()
        except Exception as e:
            sory_logger.error(f"IoT Error (GET /bridge): {e}")
            return {"error": "Falha ao ler mensagens da bridge."}

    def force_disconnect(self):
        """Força o Node a entrar em modo AP (Configuração)."""
        try:
            requests.get(f"{self.base_url}/disconnect", timeout=2)
            return "Node enviado para modo de reconfiguração."
        except:
            return "Comando de desconexão enviado."
