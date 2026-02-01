from datetime import datetime
import pytz
from config.logger import sory_logger

class TimeOps:
    """
    Cronometria Soberana.
    Responde perguntas sobre tempo, datas e fusos operacionais.
    """
    @staticmethod
    def get_current_time(timezone: str = "America/Sao_Paulo"):
        """Retorna a hora exata local com precisão tática."""
        try:
            tz = pytz.timezone(timezone)
            now = datetime.now(tz)
            
            # Cálculo de turno de trabalho vs livre
            hour = now.hour
            status = "Horário Comercial (Alienação)" if 9 <= hour < 18 else "Tempo Livre (Resistência)"
            
            return f"Data Estelar: {now.strftime('%d/%m/%Y')}\nHora Tática: {now.strftime('%H:%M:%S')}\nStatus Temporal: {status}"
        except Exception as e:
            sory_logger.error(f"Erro no cronômetro: {e}")
            return f"Erro temporal: {str(e)}"
