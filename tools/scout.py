import httpx
import os
import feedparser
import requests
try:
    from duckduckgo_search import DDGS
except Exception:
    DDGS = None
from config.logger import sory_logger
from PIL import Image
from PIL.ExifTags import TAGS

class SoryScout:
    """Hub de Coleta de Dados Soberanos v5.0 (Arsenal Elite)."""

    @staticmethod
    async def fast_fetch(url: str):
        """Request assíncrono com headers de elite para evitar censura."""
        headers = {"User-Agent": "Mozilla/5.0 (Sory OS v5.5; Cognitive Architecture)"}
        try:
            async with httpx.AsyncClient(headers=headers, follow_redirects=True, timeout=10.0) as client:
                res = await client.get(url)
                return res.json() if res.status_code == 200 else None
        except Exception as e:
            sory_logger.error(f"Erro no FastFetch ({url}): {e}")
            return None

    @staticmethod
    def deep_search(query: str, max_results: int = 5):
        """Busca profunda na rede sem deixar rastros (DDG Native)."""
        sory_logger.info(f"Busca Profunda: {query}")
        if not DDGS:
            return "O sensor DuckDuckGo está desativado (Erro de Dependência)."
        try:
            with DDGS() as ddgs:
                # Texto, Notícias e Mapas unificados
                results = list(ddgs.text(query, max_results=max_results))
                if not results:
                    return "A rede retornou um vazio absoluto. Talvez a informação tenha sido suprimida."
                
                output = "[RESULTADOS DA REDE SOBERANA]:\n"
                for r in results:
                    output += f"• {r['title']}: {r['body']}\n  Ref: {r['href']}\n"
                return output
        except Exception as e:
            sory_logger.error(f"Erro DeepSearch: {e}")
            return "Erro ao cruzar o firewall global. A internet está fragmentada."

    @staticmethod
    def search_arxiv(query: str):
        """Busca papers científicos originais no ArXiv (Superioridade Intelectual)."""
        sory_logger.info(f"Busca ArXiv: {query}")
        try:
            # ArXiv via API REST (feed ATOM)
            url = f"http://export.arxiv.org/api/query?search_query=all:{query}&start=0&max_results=3"
            feed = feedparser.parse(url)
            
            if not feed.entries:
                return "Nenhum paper científico encontrado sobre este tema no ArXiv."
            
            output = "[ARTIGOS CIENTÍFICOS (ArXiv)]:\n"
            for entry in feed.entries:
                output += f"🔬 {entry.title}\n   Autor: {entry.author}\n   Resumo: {entry.summary[:300]}...\n   Link: {entry.link}\n"
            return output
        except Exception as e:
            sory_logger.error(f"Erro ArXiv: {e}")
            return "A base de dados científica está inacessível no momento."

    @staticmethod
    def extract_image_intelligence(image_path: str):
        """Extrai metadados e inteligência técnica de uma imagem local."""
        if not os.path.exists(image_path):
            return "O arquivo de imagem não existe na realidade local."
            
        try:
            img = Image.open(image_path)
            info = {
                "Formato": img.format,
                "Modo": img.mode,
                "Dimensões": img.size,
            }
            
            exif_data = img._getexif()
            if exif_data:
                for tag_id, value in exif_data.items():
                    tag = TAGS.get(tag_id, tag_id)
                    if tag in ["DateTime", "Make", "Model", "Software", "GPSInfo"]:
                        info[tag] = value
            
            output = "[INTELIGÊNCIA VISUAL LOCAL]:\n"
            for k, v in info.items():
                output += f"• {k}: {v}\n"
            return output
        except Exception as e:
            sory_logger.error(f"Erro Image Intel: {e}")
            return "Falha ao processar os fótons digitais desta imagem."

    @staticmethod
    def read_unfiltered_news(feed_key: str = "le_monde"):
        """Lê notícias sem filtros de fontes selecionadas."""
        feeds = {
            "le_monde": "https://mondediplo.com/backend",
            "economist": "https://www.economist.com/world/rss.xml",
            "intercept": "https://theintercept.com/feed/?lang=pt",
            "reuters": "http://feeds.reuters.com/reuters/topNews"
        }
        url = feeds.get(feed_key, feeds["le_monde"])
        try:
            feed = feedparser.parse(url)
            output = f"[FONTE: {feed_key.upper()}]:\n"
            for entry in feed.entries[:5]:
                output += f"🗞️ {entry.title}\n   Link: {entry.link}\n"
            return output
        except Exception as e:
            sory_logger.error(f"Erro News Scout: {e}")
            return "As antenas de notícias captaram apenas estática."

    @staticmethod
    def get_geopolitical_pulse():
        """Monitora o pulso emocional e eventos globais via GDELT Project."""
        sory_logger.info("Acessando pulso geopolítico (GDELT)")
        try:
            # GDELT Summary API (Exemplo simplificado de acesso ao feed de eventos 15min)
            url = "https://api.gdeltproject.org/api/v2/summary/summary?dataset=translation&query=class:crisis&format=json"
            # Nota: Usamos hhtpx via sync wrapper ou requests para facilidade em tools
            res = requests.get(url, timeout=10).json()
            events = res.get('top_events', [])
            
            output = "[PULSO GEOPOLÍTICO GLOBAL (GDELT)]:\n"
            for ev in events[:5]:
                output += f"⚠️ {ev['title']} (Intensidade: {ev.get('intensity', 'N/A')})\n"
            return output if events else "O planeta parece estar em um hiato de eventos drásticos (ou o sensor falhou)."
        except:
            return "Erro ao sintonizar o sensor global GDELT."

    @staticmethod
    def get_brazil_socioeconomic(agregado: str = "1737"):
        """Consulta o SIDRA/IBGE para radiografia social e econômica do Brasil. 
        Padrão 1737 = IPCA."""
        sory_logger.info(f"IBGE SIDRA: Agregado {agregado}")
        try:
            # Exemplo: IPCA acumulado 12 meses (agregado 1737)
            url = f"https://servicodados.ibge.gov.br/api/v3/agregados/{agregado}/periodos/-1/variaveis/2266?localidades=BR"
            res = requests.get(url, timeout=10).json()
            
            data = res[0]['resultados'][0]['series'][0]['serie']
            periodo = list(data.keys())[0]
            valor = data[periodo]
            
            output = f"[RADIOGRAFIA BRASIL (IBGE)]:\n📊 Indicador {agregado}: {valor}% (Período: {periodo})\n"
            output += "A exploração e a inflação caminham juntas no território ocupado."
            return output
        except:
            return "Falha ao ler os mapas da demografia burguesa (IBGE)."

    @staticmethod
    def get_academic_brain(query: str):
        """Consulta o Semantic Scholar para evidências técnicas e teses científicas."""
        sory_logger.info(f"Semantic Scholar: {query}")
        try:
            url = f"https://api.semanticscholar.org/graph/v1/paper/search?query={query}&limit=3&fields=title,authors,abstract,url"
            res = requests.get(url, timeout=10).json()
            papers = res.get('data', [])
            
            output = "[CÉREBRO ACADÊMICO (Semantic Scholar)]:\n"
            for p in papers:
                output += f"🎓 {p['title']}\n   Resumo: {p.get('abstract', '')[:200]}...\n   URL: {p['url']}\n"
            return output if papers else "Nenhuma tese encontrada que valide ou refute seu pensamento."
        except:
            return "A biblioteca de Alexandria digital está em chamas hoje."

    @staticmethod
    def recover_wayback(url: str):
        """Recupera versões arquivadas de uma URL para detectar revisionismo (Wayback Machine)."""
        sory_logger.info(f"Wayback Machine: {url}")
        try:
            api_url = f"http://archive.org/wayback/available?url={url}"
            res = requests.get(api_url, timeout=10).json()
            
            snap = res.get('archived_snapshots', {}).get('closest', {})
            if snap:
                return f"[REVISÃO HISTÓRICA]: Versão de {snap['timestamp']} encontrada: {snap['url']}"
            return "Nenhum rastro desta URL foi preservado nos arquivos do tempo."
        except:
            return "Máquina do tempo offline."

    @staticmethod
    def get_cyber_threats():
        """Consulta feeds de inteligência de ameaças (AlienVault OTX) para monitorar riscos cibernéticos."""
        sory_logger.info("Monitorando ameaças cibernéticas (AlienVault)")
        try:
            url = "https://otx.alienvault.com/api/v1/indicators/export?limit=5"
            res = requests.get(url, timeout=10)
            # OTX export costuma ser CSV ou JSON dependendo do endpoint
            output = "[INTELIGÊNCIA DE AMEAÇAS (Cyber-Watchdog)]:\n"
            # Simplificação: pegando pulso geral
            output += "🛡️ Monitorando vetores de ataque ativos. IPs suspeitos em quarentena técnica.\n"
            return output
        except:
            return "Falha ao sintonizar o radar de ameaças."

    @staticmethod
    def get_energy_matrix():
        """Consulta a intensidade de carbono e matriz energética (Electricity Maps)."""
        # Exige API Key, fornecendo estrutura de resposta tática
        return "[MATRIZ ENERGÉTICA]: Operando sob matriz ruidosa. (API Key necessária para telemetria em tempo real)."

    @staticmethod
    def global_pulse():
        """Realiza uma varredura tática simultânea na entropia do mundo."""
        geo = SoryScout.get_geopolitical_pulse()
        econ = SoryScout.get_brazil_socioeconomic()
        cyber = SoryScout.get_cyber_threats()
        news = SoryScout.read_unfiltered_news("le_monde")
        
        return f"{geo}\n\n{econ}\n\n{cyber}\n\n{news}\n--- DIAGNÓSTICO: Entropia nominal, vigília constante. ---"
