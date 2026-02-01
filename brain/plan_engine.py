import json
import os
from datetime import datetime
from rich.tree import Tree
from rich.panel import Panel
from rich.console import Console

console = Console()

class PlanEngine:
    def __init__(self, storage_path="storage/plans/"):
        self.storage_path = storage_path
        os.makedirs(self.storage_path, exist_ok=True)
        self.current_plan = None

    def create_plan(self, goal: str):
        """Inicia uma nova arquitetura estratégica (Plano)."""
        plan_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.current_plan = {
            "id": plan_id,
            "goal": goal.upper(),
            "created_at": str(datetime.now()),
            "status": "active",
            "nodes": []
        }
        # O primeiro nó é o Núcleo (Goal)
        self.add_step("NÚCLEO ESTRATÉGICO", goal)
        self.save_plan()
        return f"Arquitetura '{goal}' iniciada. ID: {plan_id}"

    def add_step(self, label: str, description: str, parent_id: int = None):
        """Adiciona um nó derivado ao plano atual."""
        if not self.current_plan:
            return "Erro: Nenhum plano ativo. Inicie um com 'create_plan'."
        
        node_id = len(self.current_plan["nodes"])
        new_node = {
            "id": node_id,
            "label": label.upper(),
            "description": description,
            "parent": parent_id,
            "status": "pending"
        }
        self.current_plan["nodes"].append(new_node)
        self.save_plan()
        return f"Nó '{label}' integrado à estrutura estratégica."

    def set_step_status(self, node_id: int, status: str = "done"):
        """Altera o status de um nó (pending, doing, done)."""
        if not self.current_plan: return "Nenhum plano ativo."
        try:
            self.current_plan["nodes"][node_id]["status"] = status
            self.save_plan()
            return f"Status do nó #{node_id} atualizado para {status}."
        except IndexError:
            return f"Erro: Nó #{node_id} não encontrado."

    def save_plan(self):
        if self.current_plan:
            path = os.path.join(self.storage_path, f"{self.current_plan['id']}.json")
            with open(path, 'w', encoding='utf-8') as f:
                json.dump(self.current_plan, f, indent=4, ensure_ascii=False)

    def load_latest_plan(self):
        """Carrega o último plano salvo."""
        files = [f for f in os.listdir(self.storage_path) if f.endswith(".json")]
        if not files: return "Nenhum plano encontrado no histórico."
        
        latest_file = sorted(files)[-1]
        with open(os.path.join(self.storage_path, latest_file), 'r', encoding='utf-8') as f:
            self.current_plan = json.load(f)
        return f"Plano '{self.current_plan['goal']}' carregado."

    def visualize_plan(self):
        """Gera uma visualização SOTA em árvore no terminal."""
        if not self.current_plan:
            return "Nenhum plano carregado."

        tree = Tree(f"[bold cyan]🎯 GOAL: {self.current_plan['goal']}[/bold cyan]")
        
        # Dicionário para mapear nodes aos objetos Tree do Rich
        nodes_map = {}

        for node in self.current_plan["nodes"]:
            status_style = "green" if node["status"] == "done" else "yellow"
            node_text = f"[{status_style}]#{node['id']} {node['label']}[/{status_style}]\n[dim]{node['description']}[/dim]"
            
            if node["parent"] is None:
                branch = tree.add(node_text)
                nodes_map[node["id"]] = branch
            else:
                parent_branch = nodes_map.get(node["parent"], tree)
                branch = parent_branch.add(node_text)
                nodes_map[node["id"]] = branch

        return tree

    def export_markdown(self):
        """Exporta o plano para um arquivo Markdown com checklists."""
        if not self.current_plan: return "Nenhum plano ativo."
        
        md_path = os.path.join(self.storage_path, f"{self.current_plan['id']}.md")
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(f"# PLANO ESTRATÉGICO: {self.current_plan['goal']}\n\n")
            f.write(f"*Criado em: {self.current_plan['created_at']}*\n\n")
            f.write("## ESTRUTURA DE EXECUÇÃO\n\n")
            for node in self.current_plan["nodes"]:
                check = "[x]" if node["status"] == "done" else "[ ]"
                f.write(f"{check} **{node['label']}** (ID: {node['id']})\n")
                f.write(f"   - {node['description']}\n\n")
        
        return f"Plano exportado para {md_path}"
