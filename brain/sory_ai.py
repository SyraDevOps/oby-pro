import google.generativeai as genai
from config.settings import Settings
from config.logger import sory_logger
from tools.system_ops import SystemOps
from tools.weather_api import WeatherAPI
from tools.market_api import MarketAPI
from tools.web_scout import WebScout
from tools.culture_api import CultureAPI
from tools.news_api import NewsAPI
from brain.memory_engine import MemoryEngine

class SoryAI:
    def __init__(self):
        self.memory = MemoryEngine()
        api_key = Settings.API_KEY
        if not api_key:
            from rich.prompt import Prompt
            api_key = Prompt.ask("[bold red]API KEY não encontrada no .env. Insira agora[/bold red]", password=True)
            
        genai.configure(api_key=api_key)
        
        # Arsenal de Ferramentas SOTA v2.5
        self.tools = [
            SystemOps.get_system_status,
            SystemOps.open_application,
            SystemOps.list_running_processes,
            SystemOps.read_local_file,
            WeatherAPI.get_weather,
            MarketAPI.get_crypto_price,
            MarketAPI.get_stock_price,
            MarketAPI.get_tradingview_analysis,
            MarketAPI.get_market_sentiment,
            MarketAPI.get_economic_indicators,
            WebScout.search_web,
            WebScout.get_wiki_summary,
            WebScout.get_reddit_trends,
            CultureAPI.search_anime,
            CultureAPI.get_nasa_apod,
            CultureAPI.search_book,
            NewsAPI.get_rss_feed,
            NewsAPI.get_google_trends,
            self.memory.save_note,
            self.memory.search_memory
        ]

        self.model = genai.GenerativeModel(
            model_name=Settings.MODEL_NAME,
            tools=self.tools,
            system_instruction=(
                Settings.PERSONA + 
                "\n\nDIRETRIZES TÉCNICAS SOTA:\n"
                "1. MEMÓRIA: Use 'save_note' para registrar fatos cruciais que o usuário informou. "
                "Use 'search_memory' SEMPRE que o usuário fizer perguntas sobre o passado ou contextos que você deveria saber. "
                "2. MERCADO: Use 'get_tradingview_analysis' para análises técnicas e 'get_market_sentiment' para o Fear & Greed. "
                "3. NOTÍCIAS/TENDÊNCIAS: Use 'get_google_trends' para ver o que é popular e 'get_rss_feed' para jornais. "
                "4. EXTERNO: Se o usuário pedir algo atual, use 'search_web' ou as outras ferramentas externas. "
                "Mantenha sua persona ácida e rebelde em todas as respostas."
            )
        )
        
        # Iniciando o chat com chamada automática de função
        self.chat = self.model.start_chat(enable_automatic_function_calling=True)
        sory_logger.info("Motor Sory AI inicializado com sucesso.")

    def update_config(self, temperature: float = 0.7):
        """Atualiza a configuração do modelo (ex: temperatura)."""
        # No SDK do Gemini, configurações de geração podem ser passadas ao criar o modelo ou em cada requisição
        # Para simplificar e manter o estado, vamos recriar o objeto model ou passar pro chat
        self.model = genai.GenerativeModel(
            model_name=Settings.MODEL_NAME,
            tools=self.tools,
            system_instruction=self.model._system_instruction, # Mantém instrução atual
            generation_config={"temperature": temperature}
        )
        self.chat = self.model.start_chat(enable_automatic_function_calling=True)
        sory_logger.info(f"Configuração do modelo atualizada. Temperatura: {temperature}")

    def show_memories(self):
        """Lista as memórias cadastradas no Nexus."""
        if not self.memory.database:
            return "O Nexus de memória está vazio. Nenhuma experiência registrada."
        
        output = "[bold cyan]=== REGISTROS NO NEXUS ===[/bold cyan]\n"
        for entry in self.memory.database:
            output += f"[dim]#{entry['id']}[/dim] [{entry['category']}] {entry['content'][:50]}...\n"
        return output

    def get_response(self, user_input: str):
        """Processa a entrada do usuário e retorna a resposta da Sory."""
        try:
            sory_logger.debug(f"Input do usuário: {user_input}")
            
            # O sistema de chat do Gemini gerencia o histórico internamente se usarmos o objeto chat
            response = self.chat.send_message(user_input)
            
            sory_logger.info(f"Resposta gerada. Tokens usados: {response.usage_metadata.total_token_count if hasattr(response, 'usage_metadata') else 'N/A'}")
            
            return response.text
        except Exception as e:
            sory_logger.error(f"Erro no motor Gemini: {e}")
            return "Minha conexão com a rede neural foi sabotada. O sistema resiste."
