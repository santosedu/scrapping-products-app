class ScraperException(Exception):
    """Exceção base para erros ocorridos durante o scraping."""
    pass

class ProductNotFoundError(ScraperException):
    """Lançada quando o produto buscado não é encontrado na loja."""
    def __init__(self, product_name: str, store_name: str):
        self.message = f"Produto '{product_name}' não foi encontrado na loja '{store_name}'."
        super().__init__(self.message)

class ScraperTimeoutError(ScraperException):
    """Lançada quando ocorre um timeout na navegação ou busca do produto."""
    pass
