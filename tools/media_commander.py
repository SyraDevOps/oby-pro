import webbrowser
from yt_dlp import YoutubeDL
from config.logger import sory_logger
from rich.panel import Panel
from rich.console import Console

console = Console()

class MediaCommander:
    """
    Orquestrador de Mídia Soberano.
    Busca e executa conteúdos audiovisuais no hardware local.
    """
    
    @staticmethod
    def play_media(query: str):
        """
        Busca o vídeo ou música mais relevante no YouTube e o abre instantaneamente no navegador.
        Use quando o usuário quiser 'ver', 'assistir', 'ouvir' ou 'procurar um vídeo/música' sobre algo.
        """
        sory_logger.info(f"Media: Buscando conteúdo para '{query}'")
        
        ydl_opts = {
            'format': 'best',
            'quiet': True,
            'no_warnings': True,
            'default_search': 'ytsearch1', 
            'extract_flat': 'in_playlist', # Acelera drasticamente a busca inicial
            'skip_download': True,
        }
        
        try:
            with YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(f"ytsearch1:{query}", download=False)
                if not info or 'entries' not in info or not info['entries']:
                    return "Nenhum registro visual ou sonoro encontrado na rede."
                
                video_data = info['entries'][0]
                url = video_data['url'] if 'url' in video_data else f"https://www.youtube.com/watch?v={video_data['id']}"
                title = video_data['title']
                duration = video_data.get('duration_string', 'N/A')
                view_count = video_data.get('view_count', 0)
                
                # Abrir no navegador do sistema
                webbrowser.open(url)
                
                # Feedback Visual
                console.print(Panel(
                    f"[bold green]PROJETANDO:[/bold green] {title}\n"
                    f"[cyan]Duração:[/cyan] {duration} | [cyan]Views:[/cyan] {view_count:,}\n"
                    f"[dim]Link: {url}[/dim]",
                    title="[bold cyan]MEDIA_LINK_ESTABLISHED[/bold cyan]",
                    border_style="bright_blue"
                ))
                
                return f"Conteúdo '{title}' localizado e projetado. O sinal está limpo e a reprodução iniciada."
                
        except Exception as e:
            sory_logger.error(f"Erro no MediaCommander: {e}")
            return "Falha ao interceptar o sinal de mídia. A rede está hostil ou o conteúdo foi censurado."

    @staticmethod
    def setup_cinema_mode(query: str):
        """
        Ativa o Modo Cinema: Busca o vídeo, tenta apagar luzes (IoT) e prepara o ambiente.
        """
        # 1. Busca o vídeo
        media_status = MediaCommander.play_media(query)
        
        # 2. Tenta interagir com IoT (Hypothetical integration with existing IOTBridge)
        try:
            from tools.iot_bridge import IOTBridge
            iot = IOTBridge()
            iot.send_bridge_message("all_lights", "off")
            iot_status = "Luzes apagadas via Syra-Home."
        except:
            iot_status = "Sensores IoT não responderam, mas a projeção continua."
            
        return f"{media_status}\n[MODO CINEMA]: {iot_status}\nPrepare seu sistema sensorial."
