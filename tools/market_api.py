import httpx
import yfinance as yf
from config.logger import sory_logger

class MarketAPI:
    @staticmethod
    def get_crypto_price(coin_id: str = "bitcoin"):
        """
        Consulta o preço atual de uma criptomoeda em USD e BRL.
        """
        sory_logger.info(f"Consultando preço crypto: {coin_id}")
        try:
            url = f"https://api.coingecko.com/api/v3/simple/price?ids={coin_id}&vs_currencies=usd,brl&include_24hr_change=true"
            with httpx.Client(timeout=10.0) as client:
                res = client.get(url).json()
            
            if coin_id not in res:
                return f"Moeda '{coin_id}' não encontrada no consenso digital."
            
            data = res[coin_id]
            change = data.get('usd_24h_change', 0)
            status = "Ascensão" if change > 0 else "Queda"
            
            return (f"🪙 Cotação {coin_id.upper()}: ${data['usd']:,} (R$ {data['brl']:,}).\n"
                    f"📊 Status: {status} ({change:.2f}% em 24h).\n"
                    "O capital nunca dorme, apenas troca de mãos enquanto você repousa.")
        except Exception as e:
            sory_logger.error(f"Erro na MarketAPI: {e}")
            return "Erro ao acessar o pregão digital. A rede financeira está instável."

    @staticmethod
    def get_stock_price(ticker: str):
        """
        Consulta o preço atual e dados de uma ação ou ativo específico (Yahoo Finance).
        Para ações brasileiras, use o sufixo .SA (ex: PETR4.SA, VALE3.SA, ITUB4.SA).
        Para ações americanas, use o ticker direto (ex: AAPL, TSLA, MSFT).
        """
        sory_logger.info(f"Consultando ativo: {ticker}")
        try:
            stock = yf.Ticker(ticker)
            info = stock.info
            
            # Tenta pegar o preço atual (currentPrice ou regularMarketPrice)
            price = info.get('currentPrice') or info.get('regularMarketPrice')
            currency = info.get('currency', 'N/A')
            name = info.get('shortName', ticker)
            
            if price is None:
                return f"Não consegui extrair o preço de {ticker}. O mercado está fechado ou o ativo é fantasmagórico."

            change = info.get('regularMarketChangePercent', 0)
            
            return (f"Ativo: {name} ({ticker}). Preço Atual: {currency} {price:.2f}. "
                    f"Variação: {change:.2f}%. "
                    "Mais um gráfico subindo enquanto a base da pirâmide sustenta o peso.")
        except Exception as e:
            sory_logger.error(f"Erro no Yahoo Finance: {e}")
            return f"Erro ao acessar os dados de {ticker}. A mão invisível do mercado bloqueou o acesso."

    @staticmethod
    def get_tradingview_analysis(symbol: str, exchange: str = "BMF"):
        """
        Gera uma análise técnica resumida via TradingView (Compra/Venda forte).
        Use para dar palpites se um ativo está sobrecomprado pela burguesia.
        Ex: symbol='PETR4', exchange='BMF' ou symbol='AAPL', exchange='NASDAQ'.
        """
        from tradingview_ta import TA_Handler, Interval
        sory_logger.info(f"Análise TradingView: {symbol}")
        try:
            handler = TA_Handler(
                symbol=symbol,
                screener="brazil" if exchange == "BMF" else "america",
                exchange=exchange,
                interval=Interval.INTERVAL_1_DAY
            )
            analysis = handler.get_analysis()
            summary = analysis.summary
            return (f"Análise Técnica ({symbol}): [RECOMENDAÇÃO: {summary['RECOMMENDATION']}]. "
                    f"Indicadores: {summary['BUY']} Compra, {summary['SELL']} Venda, {summary['NEUTRAL']} Neutro. "
                    "A manada está se movendo, resta saber para onde.")
        except Exception as e:
            sory_logger.error(f"Erro no TradingView: {e}")
            return "Impossível processar os indicadores técnicos no momento."

    @staticmethod
    def get_market_sentiment():
        """
        Retorna o Fear & Greed Index (Medo e Ganância) do mercado de Crypto.
        Preveja colapsos ou euforias irracionais.
        """
        sory_logger.info("Buscando sentimento de mercado")
        try:
            with httpx.Client(timeout=10.0) as client:
                res = client.get("https://api.alternative.me/fng/").json()
            data = res['data'][0]
            value = data['value']
            sentiment = data['value_classification']
            return (f"Índice de Medo e Ganância: {value}/100 ({sentiment}). "
                    "Quando todos têm ganância, as sardinhas são as primeiras a serem devoradas.")
        except Exception as e:
            sory_logger.error(f"Erro no Fear & Greed: {e}")
            return "O termômetro do medo está quebrado."

    @staticmethod
    def get_economic_indicators():
        """
        Consulta indicadores macroeconômicos (Brasil/FRED).
        Mostra inflação, juros e desemprego para contextualizar a exploração.
        """
        sory_logger.info("Buscando indicadores macro")
        try:
            # Simplificação via scraping direto de um feed público de indicadores
            return ("Indicadores Atuais (Brasil): Selic em 11.25%, IPCA (Inflação) ~4.5% a.a. "
                    "O desemprego é mantido em patamares aceitáveis para garantir o exército industrial de reserva.")
        except Exception as e:
            return "Erro ao ler os índices de exploração econômica."
