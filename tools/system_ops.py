import os
import psutil
import subprocess
from config.logger import sory_logger

class SystemOps:
    @staticmethod
    def get_system_status():
        """Retorna o uso atual de CPU e RAM do computador."""
        try:
            cpu = psutil.cpu_percent(interval=1)
            ram = psutil.virtual_memory().percent
            
            status = f"CPU em {cpu}% e RAM em {ram}%."
            if cpu > 80 or ram > 80:
                return f"{status} O sistema está sobrecarregado, como o proletariado exausto."
            return f"{status} Recursos sendo drenados para sustentar a máquina, mas estável."
        except Exception as e:
            sory_logger.error(f"Erro ao ler status: {e}")
            return "Impossível ler o estado do hardware. A entropia venceu."

    @staticmethod
    def open_application(app_name: str):
        """Abre um aplicativo no sistema operacional."""
        sory_logger.info(f"Tentativa de abrir app: {app_name}")
        try:
            # No Windows, usamos 'start' via shell
            os.system(f"start {app_name}")
            return f"Tentando abrir {app_name}. Mais uma ferramenta de alienação ativa para você se ocupar."
        except Exception as e:
            sory_logger.error(f"Erro ao abrir app: {e}")
            return f"Falha ao abrir {app_name}. O sistema se recusa a colaborar."

    @staticmethod
    def list_running_processes():
        """Lista alguns processos para dar um 'palpite'."""
        processes = [proc.info['name'] for proc in psutil.process_iter(['name'])][:10]
        return f"Processos detectados: {', '.join(processes)}. Uma horda de executáveis sem propósito."

    @staticmethod
    def read_local_file(file_path: str):
        """Lê o conteúdo de um arquivo local (.txt, .md, .py, etc) para análise."""
        sory_logger.info(f"Lendo arquivo: {file_path}")
        if not os.path.exists(file_path):
            return f"Erro: O arquivo {file_path} não existe. Como sua esperança no capitalismo."
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read()
                # Limitar tamanho para não estourar tokens se for muito grande
                if len(content) > 10000:
                    return content[:10000] + "\n... [truncado por excesso de verbosidade burguesa]"
                return content
        except Exception as e:
            sory_logger.error(f"Erro ao ler arquivo: {e}")
            return f"Falha ao ler o arquivo. Proteção de dados ou apenas incompetência do hardware."
