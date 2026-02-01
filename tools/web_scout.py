try:
    from duckduckgo_search import DDGS
except Exception:
    DDGS = None
import requests
from config.logger import sory_logger

class WebScout:
    @staticmethod
    def search_web(query: str):
        """
        Busca informações em tempo real na internet. 
        Use esta ferramenta para fatos recentes, notícias ou curiosidades gerais.
        """
        sory_logger.info(f"Busca DDG: {query}")
        if not DDGS:
            return "O sensor DuckDuckGo está desativado (Erro de Dependência)."
        try:
            with DDGS() as ddgs:
                results = list(ddgs.text(query, max_results=4))
                if not results:
                    return "A rede retornou um vazio absoluto. Talvez a informação tenha sido censurada ou nunca existiu."
                
                output = "Resultados da rede neural:\n"
                for r in results:
                    output += f"- {r['title']}: {r['body']}\n"
                return output
        except Exception as e:
            sory_logger.error(f"Erro no WebScout (DDG): {e}")
            return "Erro ao cruzar o firewall global. A internet está fragmentada."

    @staticmethod
    def get_wiki_summary(topic: str):
        """
        Busca um resumo enciclopédico sobre um tópico na Wikipedia.
        """
        sory_logger.info(f"Busca Wikipedia: {topic}")
        try:
            # Usando a API REST do Wikipedia por ser mais direta no requests
            url = f"https://pt.wikipedia.org/api/rest_v1/page/summary/{topic.replace(' ', '_')}"
            res = requests.get(url).json()
            
            if res.get('type') == 'disambiguation':
                return f"'{topic}' é muito vago. Existem várias interpretações para isso no consenso burguês."
            
            if 'extract' in res:
                return f"Segundo a enciclopédia livre: {res['extract']}"
            return "Nada encontrado sobre isso. A história é escrita pelos vencedores, e você não é um deles."
        except Exception as e:
            sory_logger.error(f"Erro no WebScout (Wiki): {e}")
            return "Conexão com a base de conhecimento interrompida."

    @staticmethod
    def get_reddit_trends(subreddit: str = "worldnews"):
        """
        Verifica o que as massas estão discutindo em um subreddit específico.
        """
        sory_logger.info(f"Lendo Reddit: {subreddit}")
        try:
            headers = {'User-Agent': 'SoryAI/2.0'}
            url = f"https://www.reddit.com/r/{subreddit}/hot.json?limit=5"
            res = requests.get(url, headers=headers).json()
            
            posts = res['data']['children']
            output = f"Tendências no /r/{subreddit}:\n"
            for p in posts:
                output += f"- {p['data']['title']} (+{p['data']['ups']} apoios)\n"
            return output
        except Exception as e:
            sory_logger.error(f"Erro no Reddit Scout: {e}")
            return "A colmeia digital está silenciosa hoje."
