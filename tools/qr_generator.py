import qrcode
import io
from rich.console import Console
from rich.panel import Panel
from config.logger import sory_logger

console = Console()

class QRGenerator:
    """
    Motor de Transferência via QR Code.
    Gera códigos no terminal para ponte de dados com dispositivos móveis.
    """

    @staticmethod
    def generate_qr(data: str):
        """
        Gera e exibe um QR Code no terminal para o conteúdo fornecido.
        Use para transferir links, notas ou chaves para o celular do operador.
        """
        sory_logger.info(f"Gerando QR Code para: {data[:30]}...")
        try:
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=1,
                border=2,
            )
            qr.add_data(data)
            qr.make(fit=True)

            # Usar string buffer para capturar o ASCII do QR
            f = io.StringIO()
            qr.print_ascii(out=f, invert=True)
            qr_ascii = f.getvalue()

            console.print(Panel(
                qr_ascii,
                title="[bold cyan]QR_BRIDGE_ACTIVE[/bold cyan]",
                subtitle="[dim]Escaneie para transferir dados[/dim]",
                border_style="bright_blue",
                expand=False
            ))

            return f"QR Code gerado para o nexo: '{data[:50]}...'. Ponte estabelecida."
        except Exception as e:
            sory_logger.error(f"Erro ao gerar QR Code: {e}")
            return "Falha ao codificar o nexo em matriz QR."
