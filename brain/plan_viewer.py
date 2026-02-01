import sys
import os
import time
import json
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.tree import Tree

# Alinha o path para encontrar os módulos do projeto
sys.path.append(os.getcwd())
from config.settings import Settings

console = Console()

def load_latest_plan(storage_path="storage/plans/"):
    if not os.path.exists(storage_path):
        return None
    files = [f for f in os.listdir(storage_path) if f.endswith(".json")]
    if not files: return None
    
    latest_file = sorted(files)[-1]
    with open(os.path.join(storage_path, latest_file), 'r', encoding='utf-8') as f:
        return json.load(f)

def visualize_plan(plan_data):
    if not plan_data:
        return Panel("[red]Nenhum plano ativo encontrado no nexo.[/red]", border_style="red")

    tree = Tree(f"[bold cyan]🎯 ARQUITETURA ESTRATÉGICA: {plan_data['goal']}[/bold cyan]")
    nodes_map = {}

    for node in plan_data["nodes"]:
        status_style = "green" if node["status"] == "done" else "yellow"
        node_text = f"[{status_style}]#{node['id']} {node['label']}[/{status_style}]\n[dim]{node['description']}[/dim]"
        
        if node["parent"] is None:
            branch = tree.add(node_text)
            nodes_map[node["id"]] = branch
        else:
            parent_branch = nodes_map.get(node["parent"], tree)
            branch = parent_branch.add(node_text)
            nodes_map[node["id"]] = branch

    return Panel(tree, border_style="bright_blue", title=f"[bold cyan]SORY PLANNER - ID: {plan_data['id']}[/bold cyan]", padding=(1, 2))

def run():
    os.system("color 03") # Estética Ciano
    while True:
        console.clear()
        plan = load_latest_plan()
        console.print(visualize_plan(plan))
        console.print("\n[dim]Pressione CTRL+C para fechar o monitor ou aguarde a atualização...[/dim]")
        time.sleep(10) # Atualiza a cada 10 segundos

if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        console.print("\n[red]Monitor encerrado.[/red]")
