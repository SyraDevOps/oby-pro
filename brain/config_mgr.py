import os
import shutil
import time
from rich.table import Table
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from config.logger import sory_logger

console = Console()

class AdminPanel:
    def __init__(self, ai_instance):
        self.ai = ai_instance
        self.temp = 0.7
        self.password = "2727ISL"
        # Estado dos módulos (Toggles)
        self.modules = {
            "IoT": True,
            "Market": True,
            "OS": True,
            "News": True,
            "Culture": True,
            "Memory": True
        }

    def _check_auth(self):
        """Verifica a chave de acesso administrativa."""
        attempt = Prompt.ask("[bold red]🔐 ACESSO RESTRITO. INSIRA A CREDENCIAL DE COMANDO[/bold red]", password=True)
        return attempt == self.password

    def open_menu(self):
        if not self._check_auth():
            console.print("[bold red]ACESSO NEGADO. TENTATIVA REGISTRADA NO AUDIT LOG.[/bold red]")
            sory_logger.warning("Tentativa de acesso não autorizada ao Painel Admin.")
            time.sleep(2)
            return

        while True:
            console.clear()
            table = Table(title="SORY NEURAL - PAINEL DE CONTROLE SOTA", border_style="bright_blue", expand=True)
            table.add_column("Opção", justify="center", style="cyan", no_wrap=True)
            table.add_column("Comando", style="white")
            table.add_column("Estado/Valor", style="yellow")
            
            table.add_row("1", "Ajustar Criatividade (Temperatura)", f"{self.temp}")
            table.add_row("2", "Configurar Módulos (APIs)", f"{list(self.modules.keys())}")
            table.add_row("3", "Editar Prompt Base (Persona)", "Visualizar/Alterar")
            table.add_row("4", "Wipe Memory (Purgar Nexus)", "Registros Ativos")
            table.add_row("5", "Audit Logs", "Ver Atividade")
            table.add_row("0", "Retornar ao Fluxo", "")
            
            console.print(Panel(table, border_style="bright_blue", padding=(1, 2)))
            choice = Prompt.ask("[bold yellow]Comando[/bold yellow]", choices=["1", "2", "3", "4", "5", "0"])

            if choice == "1":
                self._menu_temp()
            elif choice == "2":
                self._menu_modules()
            elif choice == "3":
                self._menu_prompt()
            elif choice == "4":
                self._wipe_memory()
            elif choice == "5":
                self._show_logs()
            elif choice == "0":
                break

    def _menu_temp(self):
        try:
            new_temp = float(Prompt.ask("Nova Temperatura (0.0 a 2.0)"))
            if 0.0 <= new_temp <= 2.0:
                self.temp = new_temp
                self.ai.update_config(temperature=new_temp)
                console.print(f"[green]Calibração atualizada.[/green]")
            else:
                console.print("[red]Fora da escala.[/red]")
        except: pass
        input("\nEnter...")

    def _menu_modules(self):
        while True:
            console.clear()
            m_table = Table(title="AGENTES E APIS", border_style="cyan")
            m_table.add_column("ID", style="cyan")
            m_table.add_column("Módulo", style="white")
            m_table.add_column("Status", style="bold")
            
            for i, (name, status) in enumerate(self.modules.items(), 1):
                m_table.add_row(str(i), name, "[green]ON[/green]" if status else "[red]OFF[/red]")
            
            console.print(m_table)
            console.print("[dim]Digite o ID para alternar ou '0' para voltar.[/dim]")
            m_choice = Prompt.ask("Alternar")
            
            if m_choice == "0": break
            try:
                idx = int(m_choice) - 1
                key = list(self.modules.keys())[idx]
                self.modules[key] = not self.modules[key]
                # Propaga a mudança para o Core
                self.ai.refresh_tools(self.modules)
            except Exception as e:
                console.print(f"[red]Erro ao atualizar ferramentas: {e}[/red]")

    def _menu_prompt(self):
        console.clear()
        # Se custom_prompt for None, usa a string padrão
        raw_prompt = getattr(self.ai, 'custom_prompt', None)
        current_prompt = raw_prompt if raw_prompt else "Usando Persona Base (Padrão SOTA)"
        
        console.print(Panel(current_prompt, title="Prompt Atual (System Instruction)", border_style="dim white"))
        
        action = Prompt.ask("Deseja [1] Resetar [2] Editar [3] Cancelar", choices=["1", "2", "3"])
        if action == "1":
            self.ai.custom_prompt = None
            self.ai.update_config(temperature=self.temp)
            console.print("[green]Prompt resetado para o padrão rebelde.[/green]")
        elif action == "2":
            new_prompt = Prompt.ask("Insira o novo System Instruction (Prompt Base)")
            self.ai.custom_prompt = new_prompt
            self.ai.update_config(temperature=self.temp)
            console.print("[green]Mente reprogramada com sucesso.[/green]")
        input("\nEnter...")

    def _wipe_memory(self):
        confirm = Prompt.ask("[bold red]CONFIRMA EXPURGO? (s/n)[/bold red]", choices=["s", "n"])
        if confirm == 's':
            memo_dir = 'storage/nexos/'
            if os.path.exists(memo_dir):
                shutil.rmtree(memo_dir)
                os.makedirs(memo_dir)
            self.ai.memory.load_memory()
            console.print("[bold red]Memória purgada.[/bold red]")
        input("\nEnter...")

    def _show_logs(self):
        log_file = "storage/logs/sory_audit.log"
        if os.path.exists(log_file):
            with open(log_file, 'r', encoding='utf-8') as f:
                logs = f.readlines()[-30:]
            console.print(Panel("".join(logs), title="Logs de Sistema", border_style="white"))
        input("\nEnter...")
