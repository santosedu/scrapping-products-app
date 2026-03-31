from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseScraper(ABC):
    """Interface abstrata base para todos os scrapers de lojas na aplicação."""
    
    def __init__(self, page):
        """
        Inicializa o scraper com um contexto de página do Playwright.
        
        Args:
            page: Instância de page do Playwright.
        """
        self.page = page
        self.store_name = "Unknown"
        
    @abstractmethod
    async def extract_product(self, product_name: str) -> Dict[str, Any]:
        """
        Navega até o portal usando query strings embutidas ou form preenchido,
        localiza o item procurado e extrai suas propriedades chaves.
        Deve lançar execeções amigáveis (ProductNotFoundError) em caso de falha.
        
        Args:
            product_name: O nome ou termo de busca do produto.
            
        Returns:
            Um dicionário com informações do produto formatado
            conforme esperado no modelo ScrapedProduct. 
            (url, product_name, price, currency, scraped_at)
        """
        pass
