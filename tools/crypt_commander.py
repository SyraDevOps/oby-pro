import subprocess
from config.logger import sory_logger

class CryptCommander:
    """
    Orquestrador de Criptografia Tática SYRA-2027.
    Gerencia a encriptação e descriptografia de segredos via MFA Real.
    """

    @staticmethod
    def run_crypt_action(action: str):
        """
        Inicia o protocolo de criptografia ou descriptografia em um novo terminal.
        Ações: 'encrypt' ou 'decrypt'.
        """
        sory_logger.info(f"Iniciando protocolo SyraCript: {action}")
        
        # Mapeia a ação para a opção do menu no script original
        # 1 = Criptografar, 2 = Descriptografar
        choice = "1" if action == "encrypt" else "2"
        
        try:
            # Abre um novo terminal com o script de criptografia
            # Usamos echo para passar a escolha inicial e depois manter o terminal aberto para interação
            cmd = f'python brain/syra_crypt.py'
            subprocess.Popen(['start', 'cmd', '/k', cmd], shell=True)
            
            return (f"Protocolo SYRA-2027 ({action}) ativado em uma nova instância operacional.\n"
                    "O operador deve sincronizar os fatores de conhecimento e posse na janela dedicada.")
        except Exception as e:
            sory_logger.error(f"Erro ao iniciar SyraCript: {e}")
            return f"Falha na ignição do protocolo criptográfico: {e}"
