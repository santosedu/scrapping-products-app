import re
from datetime import datetime, timezone
from typing import Dict, Any
from urllib.parse import quote_plus
from .base import BaseScraper
from .exceptions import ProductNotFoundError, ScraperTimeoutError

class MLScraper(BaseScraper):
    """Scraper específico para extração no Mercado Livre."""
    
    def __init__(self, page):
        super().__init__(page)
        self.store_name = "Mercado Livre"
        
    async def extract_product(self, product_name: str) -> Dict[str, Any]:
        """
        Navega e extrai as informações do primeiro produto válido correspondente no ML.
        """
        query = quote_plus(product_name)
        url = f"https://lista.mercadolivre.com.br/{query}"
        
        try:
            await self.page.goto(url, wait_until="domcontentloaded")
            # ML can sometimes delay rendering layout items
            await self.page.wait_for_selector(".ui-search-layout__item", timeout=15000)
        except Exception as e:
            raise ScraperTimeoutError(f"Timeout ao carregar ou buscar resultados no ML: {str(e)}")
            
        items = self.page.locator(".ui-search-layout__item")
        count = await items.count()
        if count == 0:
            raise ProductNotFoundError(product_name, self.store_name)
            
        first_item = items.nth(0)
        
        # 1. Extração do Titulo
        # A nova estrutura polycard do ML coloca o titulo muitas vezes direto num anchor
        title_node = first_item.locator("h2, .poly-component__title")
        if await title_node.count() > 0:
            title_text = await title_node.first.inner_text()
        else:
            # Fallback: pega o inner_text do primeiro anchor
            a_nodes = first_item.locator("a")
            if await a_nodes.count() > 0:
                title_text = await a_nodes.first.inner_text()
            else:
                raise ProductNotFoundError(product_name, self.store_name)
                
        title_text = title_text.strip()
        if not title_text:
             raise ProductNotFoundError(product_name, self.store_name)
             
        # 2. Extração do Link
        a_first = first_item.locator("a").first
        if await a_first.count() > 0:
            link_href = await a_first.get_attribute("href")
        else:
            # Se não tiver anchor tag na estrutura do item? Improvável mas pode acontecer
            raise ProductNotFoundError(product_name, self.store_name)
            
        # 3. Extração do Preço
        # .andes-money-amount__fraction para o principal e .__cents opcional
        price_fraction_loc = first_item.locator(".andes-money-amount__fraction").first
        if await price_fraction_loc.count() == 0:
             raise ProductNotFoundError(product_name, self.store_name)
             
        fraction_text = await price_fraction_loc.inner_text()
        
        # Pode haver os centavos separados (ex: 99)
        cents_loc = first_item.locator(".andes-money-amount__cents").first
        cents_text = "00"
        if await cents_loc.count() > 0:
            cents_text = await cents_loc.inner_text()
            
        # Concatenando (ex: "3.597" e "00")
        # O ML as vezes não exibe os centavos no formato principal se for redondo.
        raw_price = f"{fraction_text},{cents_text}"
        
        # 4. Formatação e conversão do preço em Float
        # Removemos todos os pontos que são de milhar (3.597 -> 3597)
        price_clean = fraction_text.replace(".", "")
        
        # Agora formamos o float usando o centavo como separador decimal
        final_price_str = f"{price_clean}.{cents_text}"
        try:
            price_float = float(final_price_str)
        except ValueError:
            price_float = 0.0
            
        return {
            "url": link_href,
            "product_name": title_text,
            "price": price_float,
            "currency": "BRL",
            "scraped_at": datetime.now(timezone.utc)
        }
