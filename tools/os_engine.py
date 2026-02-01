import psutil
import platform
import os
import shutil
from pathlib import Path
from config.logger import sory_logger

class OSEngine:
    """
    Camada de Percepção e Execução de Sistema.
    Permite que a Sory interaja com o hardware e arquivos.
    """
    # Lista de Caminhos Proibidos (Sandbox)
    FORBIDDEN_PATHS = ["C:\\Windows", "C:\\Program Files", "/bin", "/usr", "/sys"]

    @staticmethod
    def _validate_safe_path(target_path: str) -> bool:
        """Firewall de Sistema: Impede manipulação de pastas críticas."""
        try:
            abs_path = os.path.abspath(target_path)
            for forbidden in OSEngine.FORBIDDEN_PATHS:
                if abs_path.lower().startswith(forbidden.lower()):
                    sory_logger.warning(f"Tentativa de acesso bloqueada (Sandbox): {abs_path}")
                    return False
            return True
        except:
            return False

    @staticmethod
    def ghost_notify(title: str, message: str):
        """Notificação de sistema para tarefas em background (Ghost Mode)."""
        # Exemplo simples usando print com caracter especial bell ou lib externa se disponível
        # Para Windows nativo, poderia usar 'plyer' ou PowerShell.
        # Fallback tático:
        print("\a") # Som de alerta
        sory_logger.info(f"[GHOST MODE] {title}: {message}")

    @staticmethod
    def get_system_intelligence():
        """Coleta dados técnicos para a Sory auditar o hardware."""
        try:
            mem = psutil.virtual_memory()
            cpu_usage = psutil.cpu_percent(interval=None) # Interval 0 para leitura instantânea em loops
            disk = psutil.disk_usage('/')
            
            # Tentar pegar temperatura se disponível
            temp = "N/A"
            try:
                if hasattr(psutil, "sensors_temperatures"):
                    temps = psutil.sensors_temperatures()
                    if temps:
                        temp = f"{list(temps.values())[0][0].current}°C"
            except: pass

            return {
                "os": f"{platform.system()} {platform.release()}",
                "cpu_usage": f"{cpu_usage}%",
                "mem_used": f"{mem.percent}%",
                "disk_free": f"{disk.free // (2**30)}GB",
                "temp": temp,
                "load_status": "Crítica" if mem.percent > 85 or cpu_usage > 90 else "Nominal"
            }
        except Exception as e:
            sory_logger.error(f"OS Engine Error: {e}")
            return {"error": "Falha sensorial no hardware."}

    @staticmethod
    def list_files(path: str = "."):
        """Lista e audita arquivos em um diretório."""
        try:
            files = os.listdir(path)
            return f"Arquivos encontrados em {path}: {', '.join(files[:50])}"
        except Exception as e:
            return f"Erro ao acessar diretório: {e}"

    @staticmethod
    def organize_directory(path: str):
        """Organiza arquivos por extensão em pastas categorizadas."""
        if not OSEngine._validate_safe_path(path):
            return "Acesso Negado: Protocolo de Segurança do Sistema impediu modificação nesta área crítica."

        sory_logger.info(f"OS: Organizando diretório {path}")
        categories = {
            'documentos': ['.pdf', '.docx', '.txt', '.md'],
            'midia': ['.jpg', '.png', '.mp4', '.mp3'],
            'codigo': ['.py', '.js', '.html', '.css', '.cpp'],
            'executaveis': ['.exe', '.msi', '.sh']
        }
        
        try:
            count = 0
            for file in os.listdir(path):
                file_path = os.path.join(path, file)
                if os.path.isfile(file_path):
                    ext = os.path.splitext(file)[1].lower()
                    for cat, exts in categories.items():
                        if ext in exts:
                            cat_path = os.path.join(path, cat)
                            os.makedirs(cat_path, exist_ok=True)
                            shutil.move(file_path, os.path.join(cat_path, file))
                            count += 1
                            break
            
            OSEngine.ghost_notify("Organização Concluída", f"{count} arquivos movidos.")
            return f"Organização concluída. {count} arquivos realocados. A entropia foi reduzida."
        except Exception as e:
            sory_logger.error(f"OS Organize Error: {e}")
            return f"Falha na organização dos arquivos: {e}"

    @staticmethod
    def kill_parasite_process(process_name: str):
        """Finaliza um processo pelo nome."""
        count = 0
        for proc in psutil.process_iter(['name']):
            if proc.info['name'].lower() == process_name.lower():
                try:
                    proc.terminate()
                    count += 1
                except: pass
        return f"Eliminados {count} processos '{process_name}'. A máquina respira melhor."
