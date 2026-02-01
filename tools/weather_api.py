import httpx
from config.logger import sory_logger

class WeatherAPI:
    @staticmethod
    def get_weather(city: str):
        """
        Consulta o clima atual e a previsão para uma cidade.
        """
        sory_logger.info(f"Consultando clima para: {city}")
        try:
            # Primeiro, geocodificação simples para pegar lat/lon
            geo_url = f"https://geocoding-api.open-meteo.com/v1/search?name={city}&count=1&language=pt&format=json"
            with httpx.Client(timeout=10.0) as client:
                geo_res = client.get(geo_url).json()
            
            if not geo_res.get('results'):
                return f"Não encontrei a localização de {city}. Talvez tenha sido apagada do mapa."
            
            loc = geo_res['results'][0]
            lat, lon = loc['latitude'], loc['longitude']
            
            # Agora busca o clima
            weather_url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true&timezone=auto"
            with httpx.Client(timeout=10.0) as client:
                weather_res = client.get(weather_url).json()
            
            current = weather_res['current_weather']
            temp = current['temperature']
            wind = current['windspeed']
            
            return (f"🌡️ Clima em {loc['name']}: {temp}°C | Vento: {wind} km/h.\n"
                    "O clima é o que temos, a consciência é o que construímos.")
        except Exception as e:
            sory_logger.error(f"Erro na WeatherAPI: {e}")
            return "Falha ao consultar os satélites meteorológicos."
