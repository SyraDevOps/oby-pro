from config.settings import Settings

class PromptTemplates:
    SYSTEM_CORE = Settings.PERSONA

    @staticmethod
    def get_optimized_prompt(user_input, context, system_info=None):
        """Constrói um prompt conciso para economizar tokens."""
        prompt = f"{PromptTemplates.SYSTEM_CORE}\n\n"
        
        if system_info:
            prompt += f"INFO_SISTEMA: {system_info}\n"
        
        if context:
            prompt += f"EXTRATO_MEMORIA:\n{context}\n"
            
        prompt += f"INPUT_ATUAL: {user_input}\n"
        prompt += "RESPOSTA_SORY:"
        
        return prompt
