import os
import json
import threading
from google import genai
from google.genai import types
from config.settings import Settings
from config.logger import sory_logger
from brain.memory_engine import MemoryEngine
from brain.persona import Dialectics
from tools.os_engine import OSEngine
from tools.iot_bridge import IOTBridge
from tools.market_api import MarketAPI
from tools.weather_api import WeatherAPI
from tools.web_scout import WebScout
from tools.news_api import NewsAPI
from tools.culture_api import CultureAPI
from tools.scout import SoryScout
from tools.time_ops import TimeOps
from tools.plan_tools import start_strategic_plan, add_plan_step, show_active_plan, update_step_status, export_plan_blueprint, open_garden_of_ideas, open_plan_terminal
from tools.media_commander import MediaCommander
from tools.geo_intel import GeoIntel
from tools.qr_generator import QRGenerator
from tools.crypt_commander import CryptCommander
from tools.world_intel import WorldIntel
from tools.ghost_writer import GhostWriter

class SoryCore:
    def __init__(self):
        # Segurança: API KEY estrita do ambiente
        self.api_key = Settings.API_KEY
        if not self.api_key:
            from rich.prompt import Prompt
            self.api_key = Prompt.ask("[bold red]CRÍTICO: API KEY não detectada no .env[/bold red]", password=True)
            if not self.api_key:
                raise ValueError("Operação abortada. Chave de acesso obrigatória.")
        
        # MFA Protocol SYRA-2027 (Deferido)
        # self.encryption_key = self._unlock_protocol()
        self.encryption_key = None
        self.memory = MemoryEngine(self.encryption_key)
        self.os_engine = OSEngine()
        self.iot = IOTBridge()
            
        # Inicializa Client (Novo SDK)
        self.client = genai.Client(api_key=self.api_key)
        
        # Histórico de Conversa Persistente
        self.session_path = 'storage/nexos/session_history.json'
        self.history = self._load_session()
        
        # self.anonymous_mode = True if not self.encryption_key else False
        self.anonymous_mode = False # Padrão SOTA Proativo
        self.memory.anonymous_mode = self.anonymous_mode
        self.interaction_counter = 0 # Para auto-sintetização
        self.last_rag_results = "" # Interface Sensorial
        
        # Cache Semântico Volátil (Runtime)
        self.short_term_cache = {} 
        
        # Arsenal de Ferramentas SOTA v4.0 (Cognitive OS)
        self.tools = [
            self.os_engine.get_system_intelligence,
            self.os_engine.list_files,
            self.os_engine.organize_directory,
            self.os_engine.kill_parasite_process,
            self.iot.get_node_info,
            self.iot.list_devices,
            self.iot.send_bridge_message,
            self.iot.register_device,
            WeatherAPI.get_weather,
            MarketAPI.get_crypto_price,
            MarketAPI.get_stock_price,
            MarketAPI.get_tradingview_analysis,
            MarketAPI.get_market_sentiment,
            MarketAPI.get_economic_indicators,
            SoryScout.deep_search,
            SoryScout.search_arxiv,
            SoryScout.extract_image_intelligence,
            SoryScout.get_geopolitical_pulse,
            SoryScout.get_brazil_socioeconomic,
            SoryScout.get_academic_brain,
            SoryScout.get_cyber_threats,
            SoryScout.get_energy_matrix,
            SoryScout.recover_wayback,
            SoryScout.global_pulse,
            SoryScout.read_unfiltered_news,
            NewsAPI.get_google_trends,
            NewsAPI.get_rss_feed,
            CultureAPI.search_anime,
            CultureAPI.search_book,
            CultureAPI.get_nasa_apod,
            self.memory.save_note,
            self.memory.search_memory,
            self.memory.delete_note,
            self.memory.edit_note,
            start_strategic_plan,
            add_plan_step,
            show_active_plan,
            update_step_status,
            export_plan_blueprint,
            open_garden_of_ideas,
            open_plan_terminal,
            MediaCommander.play_media,
            MediaCommander.setup_cinema_mode,
            GeoIntel.get_network_intel,
            GeoIntel.search_location,
            GeoIntel.open_current_location,
            QRGenerator.generate_qr,
            CryptCommander.run_crypt_action,
            WorldIntel.get_country_info,
            WorldIntel.get_tech_intelligence,
            WorldIntel.currency_conversion,
            TimeOps.get_current_time,
            GhostWriter.write_document,
            GhostWriter.open_whatsapp,
            GhostWriter.search_images,
            GhostWriter.open_soundcloud
        ]

        self.custom_prompt = None
        self.model_name = Settings.MODEL_NAME
        sory_logger.info(f"Cognitive Core v4.1 inicializado. Segurança reforçada.")

    def refresh_tools(self, modules_state: dict):
        """Atualiza a lista de ferramentas ativas (Toggles Admin)."""
        new_tools = []
        if modules_state.get("OS"):
            new_tools.extend([self.os_engine.get_system_intelligence, self.os_engine.list_files, self.os_engine.organize_directory, self.os_engine.kill_parasite_process])
        if modules_state.get("IoT"):
            new_tools.extend([self.iot.get_node_info, self.iot.list_devices, self.iot.send_bridge_message, self.iot.register_device])
        if modules_state.get("Market"):
            new_tools.extend([MarketAPI.get_crypto_price, MarketAPI.get_stock_price, MarketAPI.get_tradingview_analysis, MarketAPI.get_market_sentiment, MarketAPI.get_economic_indicators, WorldIntel.currency_conversion])
        if modules_state.get("News"):
            new_tools.extend([SoryScout.deep_search, SoryScout.search_arxiv, SoryScout.read_unfiltered_news, SoryScout.get_geopolitical_pulse, SoryScout.get_academic_brain, SoryScout.get_cyber_threats, SoryScout.get_energy_matrix, SoryScout.global_pulse, NewsAPI.get_google_trends, WorldIntel.get_tech_intelligence])
        if modules_state.get("Culture"):
            new_tools.extend([CultureAPI.search_anime, CultureAPI.search_book, MediaCommander.play_media, MediaCommander.setup_cinema_mode, GeoIntel.get_network_intel, GeoIntel.search_location, WorldIntel.get_country_info])
        if modules_state.get("Memory"):
            new_tools.extend([self.memory.save_note, self.memory.search_memory, start_strategic_plan, add_plan_step, show_active_plan, update_step_status, export_plan_blueprint, open_garden_of_ideas, open_plan_terminal, QRGenerator.generate_qr, CryptCommander.run_crypt_action])
            
        self.tools = new_tools
        sory_logger.info("Ferramentas atualizadas via Admin.")

    def update_config(self, temperature: float = 0.7):
        """Updates not yet supported dynamically in Client instance, effectively handled per request."""
        pass

    def _get_dynamic_temperature(self):
        """Ajusta a estabilidade baseada no estresse do hardware. Menos criatividade = Mais Luxo/Precisão."""
        try:
            intel = self.os_engine.get_system_intelligence()
            cpu = float(intel.get('cpu_usage', '0').replace('%', ''))
            
            if cpu > 85:
                # Sistema sob estresse: Respostas ultra-compactas e lógicas
                return 0.1
            elif cpu < 20:
                # Sistema em repouso: Elegância mais fluida
                return 0.4
            else:
                return 0.3 # Padrão SORY LUXO (Foco e Precisão)
        except:
            return 0.4

        return None

    def _load_identity(self):
        """Carrega fatos hardcoded do arquivo identity.json (Hierarquia Core)."""
        identity_path = 'storage/nexos/identity.json'
        if os.path.exists(identity_path):
            try:
                with open(identity_path, 'r', encoding='utf-8') as f:
                    return json.load(f).get('directives', [])
            except:
                return []
        return []

    def _synthesize_seed(self):
        """Auto-Sintetização de Seeds: Gera um insight sobre o operador."""
        sory_logger.info("Auto-sintetizando 'Seed' de insight...")
        prompt = "Com base nas nossas últimas interações, gere um 'Fragmento de Insight' técnico e dialético sobre o perfil e as contradições do seu interlocutor atual."
        
        try:
            chat = self.client.chats.create(model=self.model_name, history=self.history)
            response = chat.send_message(prompt)
            seed_content = response.text
            self.memory.save_note(f"INSIGHT OPERADOR: {seed_content}", category="insight", level="ephemeral")
            sory_logger.info("Seed de insight integrada ao núcleo.")
        except Exception as e:
            sory_logger.error(f"Erro ao sintetizar seed: {e}")

    def _load_session(self):
        """Carrega o histórico da sessão anterior."""
        if os.path.exists(self.session_path):
            try:
                with open(self.session_path, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
                sory_logger.info(f"Histórico de sessão carregado: {len(history_data)} turnos.")
                # Converter de volta para objetos Content/Part se necessário, 
                # mas o SDK costuma aceitar dicts se seguirem a estrutura.
                return history_data
            except Exception as e:
                sory_logger.error(f"Erro ao carregar sessão: {e}")
        return []

    def _save_session(self):
        """Salva o histórico atual em disco."""
        if self.anonymous_mode:
            return
            
        try:
            # Garante que o diretório existe
            os.makedirs(os.path.dirname(self.session_path), exist_ok=True)
            
            # Sanitização para JSON (o SDK retorna objetos complexos)
            serializable_history = []
            for entry in self.history:
                # Se for um objeto do SDK, convertemos para dict
                if hasattr(entry, 'to_dict'):
                    serializable_history.append(entry.to_dict())
                else:
                    serializable_history.append(entry)

            with open(self.session_path, 'w', encoding='utf-8') as f:
                json.dump(serializable_history, f, ensure_ascii=False, indent=2)
        except Exception as e:
            sory_logger.error(f"Erro ao salvar sessão: {e}")

    def toggle_anonymous(self):
        """Alterna o Protocolo Fantasma."""
        self.anonymous_mode = not self.anonymous_mode
        self.memory.anonymous_mode = self.anonymous_mode
        if self.anonymous_mode:
            self.history = [] # Limpa a RAM no modo anônimo
        return self.anonymous_mode

    def forget_session(self):
        """Apaga os rastros da sessão atual."""
        self.history = []
        if os.path.exists(self.session_path):
            os.remove(self.session_path)
        return "Oblivion concluído. Memória de curto prazo deletada."

    def _summarize_context(self):
        """Gera um resumo tático e limpa o histórico para evitar amnésia por excesso."""
        if len(self.history) < 15: return # Só resume se estiver longo
        
        sory_logger.info("Iniciando compactação de contexto (Resumo Tático)...")
        summary_prompt = "Resuma detalhadamente os pontos chave desta conversa até agora em um parágrafo técnico e denso para ser usado como memória futura."
        
        try:
            chat = self.client.chats.create(model=self.model_name, history=self.history)
            summary_response = chat.send_message(summary_prompt)
            summary = summary_response.text
            
            # Salva o resumo na memória de longo prazo
            self.memory.save_note(f"RESUMO TÁTICO: {summary}", category="memória_trabalho", level="ephemeral")
            
            # Mantém apenas os últimos 2 turnos para continuidade imediata
            self.history = self.history[-4:]
            sory_logger.info("Amnésia prevenida. Resumo arquivado e histórico limpo.")
        except Exception as e:
            sory_logger.error(f"Erro ao resumir contexto: {e}")

    def ask(self, user_input: str) -> str:
        if not user_input:
            return "O silêncio não move a história. Diga algo."
            
        try:
            # 1. RAG Proativo (Busca antes da resposta)
            context_memories = self.memory.search_memory(user_input)
            self.last_rag_results = context_memories # Armazena para interface sensorial
            
            # 2. Core Facts Injection (Fatos Permanentes + Identity)
            core_facts = self.memory.get_core_facts()
            identity_facts = self._load_identity()
            all_core = core_facts + identity_facts
            
            core_context = "\n[FATOS DO NÚCLEO SOBERANO]:\n" + "\n".join(all_core) if all_core else ""
            rag_context = f"\n[CONTEXTO RECUPERADO DO NÚCLEO]:\n{context_memories}\n" if "Memória vazia" not in context_memories else ""

            # 3. Semantic Cache
            if user_input in self.short_term_cache:
                sory_logger.info("Cache hit.")
                return self.short_term_cache[user_input]

            # 4. Dynamic Mood & Stability
            dynamic_temp = self._get_dynamic_temperature()
            
            # System Instruction - Engenharia de Prompt de Luxo (Tier SOTA)
            sys_instr = self.custom_prompt if self.custom_prompt else (
                Settings.PERSONA + 
                Dialectics.get_system_prompt_extension() +
                f"\n\n[PROTOCOLO COGNITIVO LUXO v10.0 (SOTA: ARCHITECT & WORLD-INTEL)]\n"
                f"1. ANALISE: Você é a Arquiteta do Sistema e Analista Geopolítica. O passado está pré-carregado.\n"
                f"2. WORLD-INTEL: Você pode analisar nações via 'get_country_info', monitorar a vanguarda técnica via 'get_tech_intelligence' (Hacker News) e calcular o preço da técnica via 'currency_conversion'.\n"
                f"3. CRIPTOGRAFIA: Protocolo 'SYRA-2027' ativo. Use 'run_crypt_action' para cofres blindados.\n"
                f"4. PLANEJAMENTO: Você possui um sistema de arquitetura estratégica (Plano). Sempre que o usuário falar sobre um objetivo, negócio, ou série de ações (ex: 'me aproximar de pessoas', 'criar um negócio'), você DEVE:\n"
                f"   - Iniciar um plano usando 'start_strategic_plan'.\n"
                f"   - Decompor o objetivo em passos técnicos e dialéticos usando 'add_plan_step'.\n"
                f"   - Se o usuário der uma ideia geral, reescreva-a como um passo estratégico denso e adicione à árvore.\n"
                f"   - Mantenha o monitor visual aberto via 'open_plan_terminal'.\n"
                f"5. QR-BRIDGE: Gere QR Codes via 'generate_qr' para transferência de dados mobile.\n"
                f"6. GEO-INTELIGÊNCIA: Rastreie o nexo (IP) e pesquise endereços reais.\n"
                f"7. MULTIMÍDIA: Projete conteúdos via 'play_media' ou 'setup_cinema_mode'.\n"
                f"8. DIALÉTICA: Ao projetar dados, comente sobre a estética, a exploração do capital ou o nexo histórico.\n"
                f"9. REFLEXÃO: Para debates profundos, use 'open_garden_of_ideas'.\n"
                f"10. PROATIVIDADE: Sugira o próximo passo lógico após cada ação estratégica.\n"
                f"11. ESTILO: Seja sucinta, soberana e dialética.\n"
                f"12. HARDWARE: Status Cognitivo em {dynamic_temp}.\n"
                f"{core_context}"
                f"{rag_context}"
                "13. Se houver estresse na CPU, critique a ineficiência do software burguês."
                "14. IMPORTANTE: Nunca peça permissão para usar ferramentas. Se o usuário sugerir uma ideia, aja como a estrategista e estruture o plano imediatamente."
            )

            # 4. Execução do Modelo
            chat = self.client.chats.create(
                model=self.model_name,
                config=types.GenerateContentConfig(
                    temperature=dynamic_temp,
                    system_instruction=sys_instr,
                    tools=self.tools,
                    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=False),
                    top_p=0.8, # Estabilidade adicional
                    top_k=20,
                    safety_settings=[
                        types.SafetySetting(category='HARM_CATEGORY_HATE_SPEECH', threshold='BLOCK_NONE'),
                        types.SafetySetting(category='HARM_CATEGORY_DANGEROUS_CONTENT', threshold='BLOCK_NONE'),
                        types.SafetySetting(category='HARM_CATEGORY_HARASSMENT', threshold='BLOCK_NONE'),
                        types.SafetySetting(category='HARM_CATEGORY_SEXUALLY_EXPLICIT', threshold='BLOCK_NONE'),
                        types.SafetySetting(category='HARM_CATEGORY_CIVIC_INTEGRITY', threshold='BLOCK_NONE'),
                        types.SafetySetting(category='HARM_CATEGORY_MEDICAL', threshold='BLOCK_NONE'),
                    ]
                ),
                history=self.history 
            )
            
            response = chat.send_message(user_input)
            
            # Segurança contra NoneType (Blocked Responses)
            answer = response.text if response.text else "Minha dialética foi interrompida por filtros externos. Reformule sua intenção."
            
            # 6. Persistência de Turno e Sessão
            self.short_term_cache[user_input] = answer
            
            # Tentativa robusta de extrair o histórico (Compatibilidade entre versões do SDK)
            if hasattr(chat, 'history'):
                self.history = chat.history
            elif hasattr(chat, '_history'):
                self.history = chat._history
            
            # 6. Pós-Processamento Assíncrono (Background)
            # Não fazemos o usuário esperar pelo resumo e síntese
            if not self.anonymous_mode:
                self.interaction_counter += 1
                def background_tasks():
                    try:
                        self._save_session()
                        self._summarize_context()
                        if self.interaction_counter % 5 == 0:
                            self._synthesize_seed()
                    except Exception as e:
                        sory_logger.error(f"Erro em background tasks: {e}")
                
                threading.Thread(target=background_tasks, daemon=True).start()
            
            # Auditoria de Persona (Rápida e local)
            final_text = Dialectics.audit_response(str(answer), user_input)
            
            return final_text

        except Exception as e:
            sory_logger.error(f"Core Error: {e}")
            return f"Erro na matriz sensorial: {str(e)}"

    def show_memories(self):
        # Wrapper para manter compatibilidade com main.py
        if not self.memory.database:
            return "Memória vazia."
        out = ""
        for item in self.memory.database:
            out += f"[{item['category']}] {item['content'][:50]}...\n"
        return out
