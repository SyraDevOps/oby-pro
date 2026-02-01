import os
import sys
import time
import random
from rich.console import Console
from rich.panel import Panel
from rich.layout import Layout
from rich.prompt import Prompt
from rich.text import Text
from rich.live import Live
from rich.markdown import Markdown

from config.settings import Settings
from config.logger import sory_logger
# Imports pesados movidos para dentro das classes/funções
from config.settings import Settings
from config.logger import sory_logger

# SoryCore e AdminPanel serão carregados sob demanda
SoryCore = None
AdminPanel = None

# Configuração de Console Elite
console = Console(theme=None) # Default theme is fine, but we can customize via styles if needed

class SoryOrchestrator:
    def __init__(self):
        global SoryCore, AdminPanel
        if SoryCore is None:
            from brain.core import SoryCore
            from brain.config_mgr import AdminPanel
            from api.server import start_api_async
            start_api_async()
            
        self.ai = SoryCore()
        self.admin = AdminPanel(self.ai)
        sory_logger.info("Bridge API iniciada.")
        self.layout = Layout()
        self._setup_layout()

    def _setup_layout(self):
        self.layout.split(
            Layout(name="header", size=3),
            Layout(name="main", ratio=1),
            Layout(name="footer", size=3)
        )
        self.layout["main"].split_row(
            Layout(name="chat", ratio=3),
            Layout(name="status", ratio=1)
        )

    def _get_glitch_text(self, text: str):
        """Efeito Visual Cyberpunk/Glitch."""
        chars = "SCOPE_XYZ_10101"
        return "".join([c if random.random() > 0.1 else random.choice(chars) for c in text])

    def glitch_transition(self):
        """Transição visual rápida."""
        for _ in range(5):
            console.clear()
            console.print(Panel(self._get_glitch_text("SYSTEM REBOOTING..."), style="red"))
            time.sleep(0.05)
        console.clear()

    def _get_header(self):
        from rich.table import Table
        grid = Table.grid(expand=True)
        grid.add_column(justify="left", ratio=1)
        grid.add_column(justify="right", ratio=1)
        grid.add_row(
            Text(f" {Settings.APP_NAME} v4.1 (Cognitive OS)", style="bold cyan"),
            Text(time.strftime("%H:%M:%S"), style="dim white")
        )
        return Panel(grid, style="bright_blue")

    def _get_status_panel(self):
        from rich.table import Table
        from rich.progress import BarColumn, Progress
        
        intel = self.ai.os_engine.get_system_intelligence()
        cpu_val = float(intel.get('cpu_usage', '0').strip('%'))
        ram_val = float(intel.get('mem_used', '0').strip('%'))
        
        # ASCII Chart Simplificado
        def _bar(val):
            bars = " ▂▃▄▅▆▇█"
            idx = int((val / 100) * (len(bars) - 1))
            return bars[idx] * 10
            
        status_table = Table.grid(padding=(0, 1))
        status_table.add_column(style="bold white")
        status_table.add_column()
        
        status_table.add_row("CPU", f"[{'red' if cpu_val > 80 else 'green'}]{_bar(cpu_val)} {cpu_val}%[/]")
        status_table.add_row("RAM", f"[{'yellow' if ram_val > 80 else 'cyan'}]{_bar(ram_val)} {ram_val}%[/]")
        status_table.add_row("TMP", f"[dim]{intel.get('temp', 'N/A')}[/dim]")
        
        return Panel(status_table, title="[blink]LIVE TELEMETRY[/blink]", border_style="bright_blue")

    def boot(self):
        console.clear()
        self.glitch_transition()
        self._check_system_health()
        banner = Text(f"\n {Settings.APP_NAME} - SISTEMA OPERACIONAL COGNITIVO\n", style="bold cyan")
        console.print(Panel(banner, border_style="bright_blue", expand=False))

    def _check_system_health(self):
        """Varredura tática de integridade antes da inicialização."""
        with console.status("[bold blue]Iniciando Scanner de Integridade SOTA...[/bold blue]"):
            checks = []
            
            # 1. Dependências e Core
            try:
                import google.genai
                import rich
                import psutil
                checks.append(("Arquitetura Python", "OK", "green"))
            except ImportError as e:
                checks.append(("Dependências", f"FALTA: {e.name}", "red"))

            # 2. Ambiente (.env)
            if Settings.API_KEY and len(Settings.API_KEY) > 10:
                checks.append(("Nexus Key (Gemini)", "OK", "green"))
            else:
                checks.append(("Nexus Key", "AUSENTE", "red"))

            # 3. Conectividade e APIs Externas
            import httpx
            try:
                # Teste rápido de latência com a matriz Google
                with httpx.Client(timeout=3.0) as client:
                    client.get("https://generativelanguage.googleapis.com", timeout=2.0)
                checks.append(("Sinal da Matriz (API)", "ESTÁVEL", "green"))
            except:
                checks.append(("Sinal da Matriz", "INSTÁVEL/OFFLINE", "yellow"))

            try:
                # Teste de DDG (Scout)
                from duckduckgo_search import DDGS
                checks.append(("Sensores Scout (DDG)", "ATIVOS", "green"))
            except:
                checks.append(("Sensores Scout", "NODO FALHOU", "yellow"))

            # 4. Estrutura de Storage
            dirs = ["storage/nexos", "storage/plans", "storage/logs"]
            all_dirs = True
            for d in dirs:
                if not os.path.exists(d): 
                    os.makedirs(d, exist_ok=True)
            checks.append(("Cofres de Dados", "PRONTOS", "green"))

            # Renderização do Relatório
            from rich.table import Table
            health_table = Table(title="RELATÓRIO DE INTEGRIDADE SORY", border_style="dim")
            health_table.add_column("Subsistema", style="white")
            health_table.add_column("Status", justify="right")
            
            for item, status, color in checks:
                health_table.add_row(item, f"[{color}]{status}[/{color}]")
            
            console.print(Panel(health_table, border_style="bright_blue"))
            time.sleep(1)

    def run(self):
        # Suporte para execução direta via terminal (One-shot)
        if len(sys.argv) > 1:
            user_input = " ".join(sys.argv[1:]).strip()
            self._execute_single_command(user_input)
            return

        self.boot()
        
        while True:
            try:
                # Live Dashboard antes de cada input
                with Live(self._get_header(), refresh_per_second=4, transient=True) as live:
                     live.update(self._get_header()) # Apenas header fixo por enquanto no prompt
                
                # Renderiza status panel isolado uma vez por turno para não poluir
                console.print(self._get_status_panel())

                user_input = Prompt.ask(f"\n[bold {Settings.THEME_COLORS['secondary']}]>>>[/bold {Settings.THEME_COLORS['secondary']}]").strip()

                if not user_input: continue

            except KeyboardInterrupt:
                break
            except Exception as e:
                sory_logger.error(f"Erro no loop boot: {e}")
                continue

    def handle_command(self, user_input: str, silent: bool = False):
        """Roteamento Cross-Node: Handle para comandos locais e ferramentas Python."""
        cmd_parts = user_input.split(" ")
        cmd = cmd_parts[0].lower()
        args = " ".join(cmd_parts[1:]).strip()
        
        result_content = ""
        status = "not_handled"

        if cmd in ["/exit", "/sair"]: 
            return "exit", ""
        elif cmd == "/admin":
            if not silent:
                self.glitch_transition()
                self.admin.open_menu()
                self.boot()
            return "handled", "Painel Admin fechado."
        elif cmd == "/clear":
            if not silent: console.clear()
            return "handled", "Terminal limpo."
        elif cmd == "/iot":
            result_content = str(self.ai.iot.get_node_info())
            status = "handled"
        elif cmd == "/incognito":
            is_active = self.ai.toggle_anonymous()
            status_text = "ATIVADO" if is_active else "DESATIVADO"
            result_content = f"Protocolo Fantasma {status_text}."
            status = "handled"
        elif cmd == "/forget":
            result_content = self.ai.forget_session()
            status = "handled"
        elif cmd == "/remember":
            if args:
                result_content = self.ai.memory.save_note(args, category="manual", level="core_fact")
            else:
                result_content = "Uso: /remember [texto]"
            status = "handled"
        elif cmd == "/del":
            if args:
                result_content = self.ai.memory.delete_note(int(args))
            else:
                result_content = "Uso: /del [ID da memória]"
            status = "handled"
        elif cmd == "/memo":
            result_content = self.ai.show_memories()
            status = "handled"
        elif cmd == "/plan":
            from tools.plan_tools import show_active_plan
            result_content = show_active_plan() or "Nenhum plano ativo."
            status = "handled"
        elif cmd == "/garden":
            if args:
                from tools.plan_tools import open_garden_of_ideas
                result_content = open_garden_of_ideas(args)
            else:
                result_content = "Uso: /garden [semente de pensamento]"
            status = "handled"
        elif cmd == "/clima":
            city = args or "São Paulo"
            from tools.weather_api import WeatherAPI
            result_content = WeatherAPI.get_weather(city)
            status = "handled"
        elif cmd == "/bolsa":
            ticker = args.upper()
            if ticker:
                from tools.market_api import MarketAPI
                result_content = MarketAPI.get_stock_price(ticker)
            else:
                result_content = "Uso: /bolsa [ticker]"
            status = "handled"
        elif cmd == "/crypto":
            coin = args.lower() or "bitcoin"
            from tools.market_api import MarketAPI
            result_content = MarketAPI.get_crypto_price(coin)
            status = "handled"
        elif cmd == "/search":
            if args:
                from tools.scout import SoryScout
                result_content = SoryScout.deep_search(args)
            else:
                result_content = "Uso: /search [termo]"
            status = "handled"
        elif cmd == "/wa":
            from tools.ghost_writer import GhostWriter
            result_content = GhostWriter.open_whatsapp()
            status = "handled"
        elif cmd == "/img":
            if args:
                from tools.ghost_writer import GhostWriter
                result_content = GhostWriter.search_images(args)
            else:
                result_content = "Uso: /img [termo]"
            status = "handled"
        elif cmd == "/sound":
            from tools.ghost_writer import GhostWriter
            result_content = GhostWriter.open_soundcloud(args)
            status = "handled"
        elif cmd == "/write":
            if args:
                from tools.ghost_writer import GhostWriter
                result_content = GhostWriter.write_document(args)
            else:
                result_content = "Uso: /write [conteúdo]"
            status = "handled"
        elif cmd == "/arxiv":
            if args:
                from tools.scout import SoryScout
                result_content = SoryScout.search_arxiv(args)
            else:
                result_content = "Uso: /arxiv [termo]"
            status = "handled"
        elif cmd == "/hardware":
            intel = self.ai.os_engine.get_system_intelligence()
            result_content = "\n".join([f"• {k.upper()}: {v}" for k, v in intel.items()])
            status = "handled"
        elif cmd == "/image":
            if args:
                from tools.scout import SoryScout
                result_content = SoryScout.extract_image_intelligence(args)
            else:
                result_content = "Uso: /image [caminho/do/arquivo.jpg]"
            status = "handled"
        elif cmd == "/pulse":
            from tools.scout import SoryScout
            result_content = SoryScout.global_pulse()
            status = "handled"
        elif cmd == "/geo":
            from tools.scout import SoryScout
            result_content = SoryScout.get_geopolitical_pulse()
            status = "handled"
        elif cmd == "/ibge":
            arg = args or "1737"
            from tools.scout import SoryScout
            result_content = SoryScout.get_brazil_socioeconomic(arg)
            status = "handled"
        elif cmd == "/wayback":
            if args:
                from tools.scout import SoryScout
                result_content = SoryScout.recover_wayback(args)
            else:
                result_content = "Uso: /wayback [url]"
            status = "handled"
        elif cmd == "/scholar":
            if args:
                from tools.scout import SoryScout
                result_content = SoryScout.get_academic_brain(args)
            else:
                result_content = "Uso: /scholar [termo]"
            status = "handled"
        elif cmd == "/cyber":
            from tools.scout import SoryScout
            result_content = SoryScout.get_cyber_threats()
            status = "handled"
        elif cmd == "/play":
            if args:
                from tools.media_commander import MediaCommander
                result_content = MediaCommander.play_media(args)
            else:
                result_content = "Uso: /play [nome da música/vídeo]"
            status = "handled"
        elif cmd == "/whereami":
            from tools.geo_intel import GeoIntel
            result_content = GeoIntel.get_network_intel()
            status = "handled"
        elif cmd == "/loc":
            if args:
                from tools.geo_intel import GeoIntel
                result_content = GeoIntel.search_location(args, open_browser=True)
            else:
                result_content = "Uso: /loc [cidade/endereço]"
            status = "handled"
        elif cmd == "/qr":
            if args:
                from tools.qr_generator import QRGenerator
                result_content = QRGenerator.generate_qr(args)
            else:
                result_content = "Uso: /qr [texto ou url]"
            status = "handled"
        elif cmd == "/crypt":
            from tools.crypt_commander import CryptCommander
            result_content = CryptCommander.run_crypt_action("encrypt")
            status = "handled"
        elif cmd == "/decrypt":
            from tools.crypt_commander import CryptCommander
            result_content = CryptCommander.run_crypt_action("decrypt")
            status = "handled"
        elif cmd == "/world":
            if args:
                from tools.world_intel import WorldIntel
                result_content = WorldIntel.get_country_info(args)
            else:
                result_content = "Uso: /world [nome do país]"
            status = "handled"
        elif cmd == "/hn":
            from tools.world_intel import WorldIntel
            result_content = WorldIntel.get_tech_intelligence()
            status = "handled"
        
        if not silent and status == "handled":
            console.print(Panel(result_content, title=f"Sory Tool: {cmd}", border_style="bright_blue"))

        return status, result_content
        
        return "not_handled"

    def run(self):
        # Suporte para execução direta via terminal (One-shot / Bridge mode)
        if len(sys.argv) > 1:
            user_input = " ".join(sys.argv[1:]).strip()
            self._execute_single_command(user_input)
            return

        self.boot()
        
        while True:
            try:
                # Live Dashboard antes de cada input
                with Live(self._get_header(), refresh_per_second=4, transient=True) as live:
                     live.update(self._get_header())
                
                console.print(self._get_status_panel())
                user_input = Prompt.ask(f"\n[bold {Settings.THEME_COLORS['secondary']}]>>>[/bold {Settings.THEME_COLORS['secondary']}]").strip()

                if not user_input: continue

                # Roteamento centralizado
                if user_input.startswith("/"):
                    status, content = self.handle_command(user_input)
                    if status == "exit": break
                    if status == "handled": continue

                # Processamento IA (Caso não seja comando ou comando desconhecido)
                with console.status("[bold blue]Processando na Matriz...[/bold blue]", spinner="dots"):
                    response = self.ai.ask(user_input)

                md = Markdown(response, code_theme="monokai")
                console.print(Panel(md, title="[bold cyan]SORY[/bold cyan]", border_style="bright_blue"))
                
                if self.ai.last_rag_results and "Memória vazia" not in self.ai.last_rag_results:
                    console.print(f"[dim white]🔭 Sory recuperou contextos: {self.ai.last_rag_results[:200]}...[/dim white]")
                
                console.print("")

            except KeyboardInterrupt:
                console.print("\n[red]Sessão encerrada.[/red]")
                break
            except Exception as e:
                sory_logger.error(f"Erro main: {e}")
                console.print(f"[red]Erro crítico: {e}[/red]")

    def _execute_single_command(self, user_input: str):
        """Executa um único comando via CLI (Bridge Mode do Gateway)."""
        global SoryCore
        try:
            # 1. Tenta tratar como comando de ferramenta primeiro
            status, content = self.handle_command(user_input, silent=True)
            if status == "handled":
                # No Bridge Mode, imprimimos apenas o conteúdo bruto para o Go Gateway
                print(content)
                return

            # 2. Se não for comando ou não for tratado, cai na IA
            if SoryCore is None:
                from brain.core import SoryCore
            ai = SoryCore()
            response = ai.ask(user_input)
            
            # Imprime apenas o SORY: <resposta> para o gateway capturar
            print(f"SORY:\n{response}")
        except Exception as e:
            print(f"Erro CLI: {e}")

    def boot(self):
        console.clear()
        self.glitch_transition()
        self._check_system_health()
        banner = Text(f"\n {Settings.APP_NAME} - SISTEMA OPERACIONAL COGNITIVO\n", style="bold cyan")
        console.print(Panel(banner, border_style="bright_blue", expand=False))
        # Sinal para o Gateway/Electron que o Python está Online
        print("PYTHON_CORE_ONLINE")

if __name__ == "__main__":
    orchestrator = SoryOrchestrator()
    orchestrator.run()
