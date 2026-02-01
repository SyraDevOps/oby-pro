import sys
import subprocess
from brain.plan_engine import PlanEngine
from rich.panel import Panel
from rich.console import Console

console = Console()
plan_engine = PlanEngine()

def start_strategic_plan(goal: str):
    """
    Cria um novo plano de ação estratégico. 
    Use quando o usuário quiser 'planejar', 'projetar' ou 'organizar' algo complexo.
    """
    res = plan_engine.create_plan(goal)
    # Ao criar um plano, também abrimos o terminal visual se o usuário desejar ou automaticamente
    open_plan_terminal()
    return res

def open_plan_terminal():
    """Abre um terminal externo para monitoramento visual do plano estratégico."""
    try:
        import os
        project_root = os.getcwd()
        python_exe = sys.executable
        script_path = os.path.join(project_root, "brain", "plan_viewer.py")
        
        # start /d [diretorio] altera o CWD do novo processo
        # As aspas extras no início do comando 'start' são para o título da janela (truque do CMD)
        cmd = f'start "Sory Planner" /d \u0022{project_root}\u0022 \u0022{python_exe}\u0022 \u0022{script_path}\u0022'
        subprocess.Popen(cmd, shell=True)
        return "Terminal de monitoramento do plano ativado."
    except Exception as e:
        return f"Falha ao abrir terminal do plano: {e}"

def add_plan_step(label: str, description: str, parent_id: int = None):
    """
    Adiciona um passo técnico ao plano ativo. 
    O label deve ser curto (2-3 palavras), a descrição deve ser técnica e rebelde.
    """
    return plan_engine.add_step(label, description, parent_id)

def show_active_plan():
    """Exibe a árvore estrutural do plano atual no terminal ou abre o monitor externo."""
    tree = plan_engine.visualize_plan()
    if isinstance(tree, str): return tree
    
    # Tenta abrir o terminal externo como monitor persistente
    open_plan_terminal()
    
    console.print(Panel(tree, border_style="bright_blue", title="[bold cyan]SORY PLAN ARCHITECTURE[/bold cyan]"))
    return "Arquitetura do plano projetada no terminal secundário."

def update_step_status(node_id: int, status: str = "done"):
    """
    Atualiza o estado de execução de um passo (pendente, concluído).
    """
    return plan_engine.set_step_status(node_id, status)

def export_plan_blueprint():
    """
    Gera um arquivo Markdown exportável do plano estratégico.
    """
    return plan_engine.export_markdown()

def open_garden_of_ideas(seed: str):
    """
    Abre um novo terminal dedicado ao Jardim de Ideias para debater um tema profundamente.
    """
    try:
        import os
        project_root = os.getcwd()
        python_exe = sys.executable
        script_path = os.path.join(project_root, "brain", "garden_loop.py")
        
        # start /d para diretório e quotes reforçadas
        cmd = f'start "Sory Garden" /d \u0022{project_root}\u0022 \u0022{python_exe}\u0022 \u0022{script_path}\u0022 \u0022{seed}\u0022'
        subprocess.Popen(cmd, shell=True)
        return f"Jardim semeado com '{seed}'. O subconsciente está ativo em uma nova instância luxo."
    except Exception as e:
        return f"Falha ao abrir o Jardim: {e}"

