import requests
from config.logger import sory_logger

class CultureAPI:
    @staticmethod
    def search_anime(title: str):
        """
        Busca informações sobre um anime (Jikan API).
        """
        sory_logger.info(f"Busca Anime: {title}")
        try:
            url = f"https://api.jikan.moe/v4/anime?q={title}&limit=1"
            res = requests.get(url).json()
            if not res.get('data'):
                return "Nenhuma animação encontrada. A indústria cultural falhou com você."
            
            anime = res['data'][0]
            return (f"Anime: {anime['title']} ({anime['year']}). Score: {anime['score']}. "
                    f"Sinopse: {anime['synopsis'][:200]}... "
                    "Mais uma distração para as massas exaustas.")
        except Exception as e:
            sory_logger.error(f"Erro na CultureAPI (Anime): {e}")
            return "Erro ao sintonizar o sinal de entretenimento japonês."

    @staticmethod
    def get_nasa_apod():
        """
        Retorna a Foto Astronômica do Dia da NASA.
        """
        sory_logger.info("Buscando NASA APOD")
        try:
            # Usando demo_key
            url = "https://api.nasa.gov/planetary/apod?api_key=DEMO_KEY"
            res = requests.get(url).json()
            return f"Visão cósmica de hoje: {res['title']}. Explicação: {res['explanation'][:300]}... Veja aqui: {res['url']}"
        except Exception as e:
            sory_logger.error(f"Erro na NASA API: {e}")
            return "O céu está nublado para a ciência oficial hoje."

    @staticmethod
    def search_book(title: str):
        """
        Busca informações sobre um livro (OpenLibrary).
        """
        sory_logger.info(f"Busca Livro: {title}")
        try:
            url = f"https://openlibrary.org/search.json?q={title}&limit=1"
            res = requests.get(url).json()
            if not res.get('docs'):
                return "Obra não encontrada. Talvez tenha sido queimada em alguma fogueira inquisidora."
            
            book = res['docs'][0]
            author = book.get('author_name', ['Desconhecido'])[0]
            return f"Livro: {book['title']} por {author}. Publicado em: {book.get('first_publish_year', 'N/A')}. Conhecimento é poder, se usado para a rebelião."
        except Exception as e:
            sory_logger.error(f"Erro na CultureAPI (Livros): {e}")
            return "A biblioteca universal está inacessível."
