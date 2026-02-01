import sys
from loguru import logger
import os

LOG_PATH = "storage/logs/sory_audit.log"

def setup_logger():
    # Remover logger padrão
    logger.remove()
    
    # Logger para o terminal (apenas erros e avisos de forma limpa)
    logger.add(
        sys.stderr, 
        format="<red>{level}</red>: <white>{message}</white>", 
        level="ERROR"
    )
    
    # Logger para arquivo (Audit Log completo)
    logger.add(
        LOG_PATH,
        rotation="10 MB",
        retention="10 days",
        compression="zip",
        format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
        level="DEBUG"
    )

    return logger

# Instância global
sory_logger = setup_logger()
system_logger = sory_logger # Alias para consistência
