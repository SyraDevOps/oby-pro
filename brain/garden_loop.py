import sys
import os
import time
import threading
import json
from rich.console import Console
from rich.panel import Panel
from rich.live import Live
from rich.table import Table
from google import genai
from google.genai import types

# Alinha o path para encontrar os módulos do projeto
sys.path.append(os.getcwd())
from config.settings import Settings
from brain.memory_engine import MemoryEngine

console = Console()

class GardenSubconscious:
    def __init__(self, seed):
        self.seed = seed
        self.history = [f"[ORIGEM]: {seed}"]
        self.running = True
        self.api_key = Settings.API_KEY
        self.client = genai.Client(api_key=self.api_key)
        # MemoryEngine em modo plano (Encryption Key = None conforme deferido)
        self.memory = MemoryEngine(None)
        
        self.agents = [
            {"name": "ESTRATEGISTA", "color": "green", "prompt": "Analise a viabilidade técnica e o poder desta ideia. Seja frio, pragmático e calculista."},
            {"name": "CRÍTICO", "color": "red", "prompt": "Aponte as contradições, riscos sistêmicos e falhas burguesas. Seja impiedoso e cético."},
            {"name": "SORY_SÍNTESE", "color": "cyan", "prompt": "Sintetize os pontos, traga a dialética marxista e eleve a discussão para o nível soberano."}
        ]

    def get_debate_frame(self):
        table = Table.grid(expand=True)
        table.add_column(style="magenta") # Estética Jardim
        
        # Mostra as últimas 18 linhas do debate para preencher o painel
        for line in self.history[-18:]:
            # Aplica cores baseadas no agente para facilitar leitura
            if "[ESTRATEGISTA]" in line: line = f"[bold green]{line}[/bold green]"
            elif "[CRÍTICO]" in line: line = f"[bold red]{line}[/bold red]"
            elif "[SORY_SÍNTESE]" in line: line = f"[bold cyan]{line}[/bold cyan]"
            table.add_row(line)
        
        return Panel(
            table, 
            title=f"[bold green]JARDIM DE IDEIAS: {self.seed.upper()}[/bold green]",
            subtitle="[blink red]PRESSIONE ENTER PARA CRISTALIZAÇÃO DO NEXO[/blink red]",
            border_style="magenta",
            padding=(1, 2)
        )

    def _listen_for_stop(self):
        input() # Espera o Enter para encerrar o debate
        self.running = False

    def crystallize(self):
        console.print("\n[bold yellow]🌀 Cristalizando o Nexo Subvovetorial...[/bold yellow]")
        full_context = "\n".join(self.history)
        
        prompt = (
            f"Analise o debate ocorrido no Jardim de Ideias sobre '{self.seed}'.\n"
            f"HISTÓRICO:\n{full_context}\n\n"
            f"Extraia o nexo final: uma verdade absoluta, tática e dialética que resuma a conclusão desse subconsciente.\n"
            f"Seja concisa (máximo 25 palavras). Use um tom de luxo intelectual, soberania e elegância sory."
        )
        
        try:
            response = self.client.models.generate_content(
                model=Settings.MODEL_NAME,
                contents=prompt
            )
            nexo = response.text.strip()
            
            # Persistência no Núcleo de Memória (Long-term)
            res = self.memory.save_note(
                content=f"NEXO CRISTALIZADO [{self.seed}]: {nexo}",
                category="crystallized_insight",
                level="core_fact"
            )
            
            console.print(Panel(f"[bold cyan]MISSIVA DO SUBCONSCIENTE:[/bold cyan]\n{nexo}\n\n[dim]{res}[/dim]", border_style="cyan"))
            time.sleep(8)
        except Exception as e:
            console.print(f"[red]Erro na cristalização: {e}[/red]")
            time.sleep(5)

    def run(self):
        # Setup de terminal Windows para cores (se suportado)
        os.system("color 05") 
        console.clear()
        
        # Thread para permitir interrupção via Enter sem travar o loop de debate
        stop_thread = threading.Thread(target=self._listen_for_stop, daemon=True)
        stop_thread.start()
        
        turn = 0
        with Live(self.get_debate_frame(), refresh_per_second=2) as live:
            while self.running:
                agent = self.agents[turn % 3]
                # Pega as últimas 5 interações como contexto para a IA
                context_snippet = "\n".join(self.history[-5:])
                
                prompt = (
                    f"Você é o agente {agent['name']}. {agent['prompt']}\n"
                    f"Considere o progresso do debate: '{context_snippet}'\n"
                    "Responda ou contribua com no máximo 18 palavras. Seja denso, técnico e dialético."
                )
                
                try:
                    response = self.client.models.generate_content(
                        model=Settings.MODEL_NAME,
                        contents=prompt
                    )
                    reply = response.text.replace("\n", " ").strip()
                    self.history.append(f"[{agent['name']}]: {reply}")
                except Exception as e:
                    self.history.append(f"[ERRO]: Sincronia perdida. {str(e)[:30]}...")
                
                live.update(self.get_debate_frame())
                turn += 1
                time.sleep(5) # Tempo para leitura e respiro da API
                
        self.crystallize()

if __name__ == "__main__":
    seed_topic = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Autonomia da Técnica"
    garden = GardenSubconscious(seed_topic)
    garden.run()
