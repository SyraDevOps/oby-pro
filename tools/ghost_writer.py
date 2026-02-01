import os
import subprocess
import webbrowser
from datetime import datetime
from config.logger import sory_logger
from rich.console import Console

console = Console()

class GhostWriter:
    """
    Motor de Cristalização de Documentos e Automação de Interface.
    Focado em transformar ideias em registros físicos e gerenciar janelas de trabalho.
    """
    
    STORAGE_PATH = "storage/documents/"
    
    def __init__(self):
        os.makedirs(self.STORAGE_PATH, exist_ok=True)

    @staticmethod
    def write_document(content: str, title: str = None, format: str = "md"):
        """
        Gera um documento tático (Markdown ou DOCX) e o abre instantaneamente.
        """
        if not title:
            title = f"Documento_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        filename = f"{title}.{format}"
        file_path = os.path.join(GhostWriter.STORAGE_PATH, filename)
        
        try:
            if format.lower() == "md":
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write(f"# {title.upper()}\n")
                    f.write(f"*Gerado pela Sory em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}*\n\n")
                    f.write(content)
            
            elif format.lower() == "docx":
                try:
                    from docx import Document
                    doc = Document()
                    doc.add_heading(title.upper(), 0)
                    doc.add_paragraph(f"Gerado pela Sory em {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
                    doc.add_paragraph(content)
                    doc.save(file_path)
                except ImportError:
                    sory_logger.error("python-docx não instalado. Fallback para MD.")
                    return GhostWriter.write_document(content, title, "md")

            # Abre o arquivo no sistema operacional
            os.startfile(file_path)
            sory_logger.info(f"Documento cristalizado e aberto: {file_path}")
            return f"Documento '{filename}' registrado na matriz e projetado na tela."
        
        except Exception as e:
            sory_logger.error(f"Erro no GhostWriter: {e}")
            return f"Falha na cristalização do documento: {e}"

    @staticmethod
    def open_whatsapp():
        """Abre o WhatsApp Web no navegador padrão."""
        url = "https://web.whatsapp.com/"
        webbrowser.open(url)
        return "Conexão estabelecida. Interface do WhatsApp projetada no navegador."

    @staticmethod
    def search_images(query: str):
        """Busca imagens relacionadas e abre no navegador (Google Images/Bing)."""
        url = f"https://www.google.com/search?tbm=isch&q={query}"
        webbrowser.open(url)
        return f"Sincronizando banco de imagens para: {query}."

    @staticmethod
    def open_soundcloud(query: str = None):
        """Abre o SoundCloud. Se houver query, busca pela música."""
        if query:
            url = f"https://soundcloud.com/search?q={query}"
        else:
            url = "https://soundcloud.com/discover"
        webbrowser.open(url)
        return f"Sintonizando frequências sonoras: {query if query else 'Discover'}."
