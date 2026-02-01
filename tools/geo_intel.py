import httpx
import webbrowser
from config.logger import sory_logger
from rich.panel import Panel
from rich.console import Console

console = Console()

class GeoIntel:
    """
    Inteligência de Rede e Localização Tática (Sem Token).
    Mapeia a posição do nexo no mundo físico.
    """

    @staticmethod
    def get_network_intel():
        """
        Descobre a geolocalização do IP atual, ISP e coordenadas.
        """
        sory_logger.info("Coletando inteligência de rede (IP-API)")
        try:
            with httpx.Client(timeout=10.0) as client:
                res = client.get("http://ip-api.com/json/").json()
            
            if res.get('status') == 'fail':
                return "Falha ao rastrear o IP. O nexo está camuflado."
            
            intel = (
                f"🌐 [SINAL DE REDE]: {res.get('query')}\n"
                f"📍 [LOCAL]: {res.get('city')}, {res.get('regionName')}, {res.get('country')}\n"
                f"📡 [PROVEDOR]: {res.get('isp')}\n"
                f"🧭 [COORD]: {res.get('lat')}, {res.get('lon')}\n"
                "A infraestrutura burguesa nos rastreia através deste nó."
            )
            return intel
        except Exception as e:
            sory_logger.error(f"Erro no GeoIntel (Network): {e}")
            return "Erro ao interceptar dados de geolocalização."

    @staticmethod
    def search_location(query: str, open_browser: bool = False):
        """
        Pesquisa uma localização via Nominatim (OpenStreetMap).
        Se open_browser for True, abre no mapa.
        """
        sory_logger.info(f"Pesquisando localização: {query}")
        try:
            headers = {"User-Agent": "SoryOS/1.0 (Cognitive Architecture)"}
            url = f"https://nominatim.openstreetmap.org/search?q={query}&format=json&limit=1"
            
            with httpx.Client(timeout=10.0, headers=headers) as client:
                res = client.get(url).json()
            
            if not res:
                return f"Nenhum rastro geográfico de '{query}' encontrado nos mapas soberanos."
            
            loc = res[0]
            display_name = loc.get('display_name')
            lat, lon = loc.get('lat'), loc.get('lon')
            
            if open_browser:
                maps_url = f"https://www.google.com/maps/search/?api=1&query={lat},{lon}"
                webbrowser.open(maps_url)
            
            output = (
                f"📍 [LOCAL ENCONTRADO]: {display_name}\n"
                f"🧭 [COORDENADAS]: {lat}, {lon}\n"
                "Localização triangulada. O mapa não é o território, mas é um guia útil."
            )
            return output
        except Exception as e:
            sory_logger.error(f"Erro no GeoIntel (Search): {e}")
            return "Falha ao processar as coordenadas do território."

    @staticmethod
    def open_current_location():
        """
        Triangula a posição atual e abre no navegador.
        """
        intel = GeoIntel.get_network_intel()
        if "COORD" in intel:
            # Extrai coordenadas de forma simples (lat, lon)
            try:
                coords = intel.split("🧭 [COORD]: ")[1].split("\n")[0]
                maps_url = f"https://www.google.com/maps/search/?api=1&query={coords.replace(' ', '')}"
                webbrowser.open(maps_url)
                return f"Projetando posição {coords} nos mapas globais."
            except:
                pass
        return "Não foi possível abrir o mapa da posição atual."
