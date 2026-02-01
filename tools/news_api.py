import feedparser
import requests
from config.logger import sory_logger

class NewsAPI:
    @staticmethod
    def get_rss_feed(source_name: str = "The Economist"):
        """
        Lê as últimas notícias via RSS de jornais influentes.
        Fontes sugeridas: The Economist, Financial Times, Le Monde Diplomatique.
        """
        urls = {
            "The Economist": "https://www.economist.com/world/rss.xml",
            "Financial Times": "https://www.ft.com/?format=rss",
            "Le Monde Diplomatique": "https://mondediplo.com/backend"
        }
        
        url = urls.get(source_name, urls["The Economist"])
        sory_logger.info(f"Lendo RSS: {source_name}")
        
        try:
            feed = feedparser.parse(url)
            output = f"Manchetes de {source_name} (Narrativa oficial):\n"
            for entry in feed.entries[:5]:
                output += f"- {entry.title}\n"
            return output
        except Exception as e:
            sory_logger.error(f"Erro ao ler RSS {source_name}: {e}")
            return f"O sinal de {source_name} foi bloqueado."

    @staticmethod
    def get_google_trends():
        """
        Verifica os termos mais pesquisados no Google no momento (Brasil).
        Identifica bolhas de consumo e pautas de agitação social.
        """
        sory_logger.info("Buscando Google Trends")
        try:
            # RSS do Google Trends é mais estável que a lib pytrends (que quebra muito por rate limit)
            url = "https://trends.google.com.br/trends/trendingsearches/daily/rss?geo=BR"
            feed = feedparser.parse(url)
            output = "Tendências de busca no território ocupado (Brasil):\n"
            for entry in feed.entries[:8]:
                output += f"- {entry.title} ({entry.get('ht_approx_traffic', 'N/A')} buscas)\n"
            return output
        except Exception as e:
            sory_logger.error(f"Erro no Google Trends: {e}")
            return "O rastro digital das massas está obscurecido."
