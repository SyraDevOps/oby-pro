import httpx
from config.logger import sory_logger
from rich.table import Table
from rich.console import Console

console = Console()

class WorldIntel:
    """
    Inteligência Geopolítica e Econômica Global (REST Puro).
    Analisa nações, capital e fluxo de informação tecnológica.
    """

    @staticmethod
    def get_country_info(country_name: str):
        """
        Retorna dados macro de uma nação: moeda, fronteiras, capital e população.
        Use para contextualizar colapsos econômicos ou tensões regionais.
        """
        sory_logger.info(f"Buscando geopolítica: {country_name}")
        try:
            url = f"https://restcountries.com/v3.1/name/{country_name}"
            with httpx.Client(timeout=10.0) as client:
                res = client.get(url).json()
            
            if not res or isinstance(res, dict) and res.get('status') == 404:
                return f"Nação '{country_name}' não localizada nos registros soberanos. Talvez seja um território em disputa."
            
            data = res[0]
            common_name = data.get('name', {}).get('common')
            capital = ", ".join(data.get('capital', ["N/A"]))
            pop = data.get('population', 0)
            currencies = data.get('currencies', {})
            curr_info = [f"{v['name']} ({k})" for k, v in currencies.items()]
            borders = ", ".join(data.get('borders', ["Nenhuma (Ilha/Isolada)"]))
            
            intel = (
                f"🌍 [NAÇÃO]: {common_name}\n"
                f"🏛️ [CAPITAL]: {capital}\n"
                f"👥 [POPULAÇÃO]: {pop:,}\n"
                f"💰 [MOEDAS]: {', '.join(curr_info)}\n"
                f"🛡️ [FRONTEIRAS]: {borders}\n"
                "O capital foge para o centro quando a periferia se torna instável."
            )
            return intel
        except Exception as e:
            sory_logger.error(f"Erro no WorldIntel (Country): {e}")
            return "Falha ao interceptar dados da nação."

    @staticmethod
    def get_tech_intelligence():
        """
        Extrai as principais tendências e vulnerabilidades do Hacker News.
        Acesso direto ao pulso da vanguarda técnica.
        """
        sory_logger.info("Coletando Hacker News Intelligence")
        try:
            with httpx.Client(timeout=10.0) as client:
                top_ids = client.get("https://hacker-news.firebaseio.com/v0/topstories.json").json()[:5]
                news = []
                for id_ in top_ids:
                    item = client.get(f"https://hacker-news.firebaseio.com/v0/item/{id_}.json").json()
                    news.append(f"🔥 {item.get('title')} ({item.get('url', 'Sem Link')})")
            
            return "\n".join(news) if news else "O silêncio tecnológico impera no momento."
        except Exception as e:
            sory_logger.error(f"Erro no WorldIntel (HN): {e}")
            return "Erro ao interceptar o feed do Hacker News."

    @staticmethod
    def currency_conversion(amount: float, from_curr: str = "USD", to_curr: str = "BRL"):
        """
        Calcula a paridade cambial em tempo real.
        Crucial para avaliar o preço da técnica e a exploração do trabalho.
        """
        sory_logger.info(f"Convertendo {amount} {from_curr} -> {to_curr}")
        try:
            url = f"https://open.er-api.com/v6/latest/{from_curr.upper()}"
            with httpx.Client(timeout=10.0) as client:
                res = client.get(url).json()
            
            if res.get('result') != 'success':
                return "Falha na sincronia cambial. O câmbio negro é o único refúgio."
            
            rate = res.get('rates', {}).get(to_curr.upper())
            if not rate:
                return f"Moeda '{to_curr}' não encontrada na matriz de câmbio."
            
            total = amount * rate
            return f"💰 {amount} {from_curr.upper()} equivale a {total:,.2f} {to_curr.upper()} (Taxa: {rate:.4f})."
        except Exception as e:
            sory_logger.error(f"Erro no WorldIntel (Currency): {e}")
            return "Erro ao calcular conversão cambial."
