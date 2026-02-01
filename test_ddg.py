try:
    from duckduckgo_search import DDGS
    print("Importação bem-sucedida.")
    with DDGS() as ddgs:
        results = list(ddgs.text("Sory AI", max_results=1))
        print("Busca bem-sucedida:", results)
except Exception as e:
    import traceback
    print("ERRO DETECTADO:")
    traceback.print_exc()
