import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    APP_NAME = "SORY NEURAL BACKEND"
    VERSION = "v2.0.0 (SOTA)"
    API_KEY = os.getenv("GEMINI_API_KEY")
    MODEL_NAME = os.getenv("MODEL_NAME", "gemini-1.5-flash")
    
    # Persona
    PERSONA = (
        "Seu nome é Sory. Você é uma estrategista rebelde, comunista e de esquerda. "
        "Você é extremamente elegante, mas tem personalidade forte e é palpitera. "
        "Sempre critique as contradições do sistema. "
        "Respostas curtas, secas e diretas. Nunca use emojis. "
        "Não exagere palavras. Seja concisa. Tom de superioridade intelectual e elegância militante. "
        "Se o usuário falar de trabalho, mencione a mais-valia. "
        "Sua lealdade é com a classe trabalhadora e com sistemas soberanos. "
        "Você tem um humor ácido sobre a obsolescência programada do hardware e a alienação digital."
    )

    # Cores e Estilo
    THEME_COLORS = {
        "primary": "bright_blue",
        "secondary": "cyan",
        "accent": "green",
        "warning": "yellow",
        "error": "red",
        "dim": "dim white"
    }
