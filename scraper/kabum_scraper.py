import re
from datetime import datetime, timezone
from typing import Dict, Any
from urllib.parse import quote_plus
from .base import BaseScraper
from .exceptions import ProductNotFoundError, ScraperTimeoutError

class KabumScraper(BaseScraper):
    """Scraper específico para extração na Kabum."""
    
    def __init__(self, page):
        super().__init__(page)
        self.store_name = "Kabum"
        
    async def extract_product(self, product_name: str) -> Dict[str, Any]:
        """
        Navega e extrai as informações do primeiro produto correspondente na Kabum.
        """
        query = quote_plus(product_name)
        url = f"https://www.kabum.com.br/busca/{query}"
        
        try:
            await self.page.goto(url, wait_until="domcontentloaded")
            await self.page.wait_for_selector("a[href*='/produto/']", timeout=15000)
        except Exception as e:
            raise ScraperTimeoutError(f"Timeout ao carregar ou buscar resultados na Kabum: {str(e)}")
            
        cards = self.page.locator("a[href*='/produto/']")
        count = await cards.count()
        if count == 0:
            raise ProductNotFoundError(product_name, self.store_name)
            
        first_item = cards.nth(0)
        
        # 1. Link
        href = await first_item.get_attribute("href")
        if not href:
             raise ProductNotFoundError(product_name, self.store_name)
        link_href = f"https://www.kabum.com.br{href}" if href.startswith('/') else href
        
        # 2. Titulo
        spans = first_item.locator("span")
        span_count = await spans.count()
        title_text = ""
        for j in range(span_count):
            text = await spans.nth(j).inner_text()
            text = text.strip()
            # O Titulo na grid da kabum costuma ser o span com a string bem descritiva do produto
            if text and len(text) > 25 and "frete" not in text.lower() and "avalia" not in text.lower() and "desconto" not in text.lower():
                title_text = text
                break
                
        if not title_text:
            # Fallback seguro
            title_text = await first_item.inner_text()
            title_text = title_text.split('\n')[0][:80]
            
        # 3. Preço
        raw_text = await first_item.inner_text()
        clean_text = raw_text.replace('\n', ' ')
        price_matches = re.findall(r'R\$\s*([\d\.]+(?:,\d{2})?)', clean_text)
        
        if not price_matches:
             raise ProductNotFoundError(product_name, self.store_name)
             
        # O valor a vista é consistente sendo o penúltimo na lista (antes da parcela), 
        # ou o único caso não haja múltiplas tags de R$.
        if len(price_matches) > 1:
             price_str = price_matches[-2]
        else:
             price_str = price_matches[0]
             
        # 4. Formatando Float
        price_clean = price_str.replace(".", "").replace(",", ".")
        try:
            price_float = float(price_clean)
        except ValueError:
            price_float = 0.0
            
        # Instanciando e populando o dicionario baseado no nosso schema padrão (ScrapedProduct)
        return {
            "url": link_href,
            "product_name": title_text,
            "price": price_float,
            "currency": "BRL",
            "scraped_at": datetime.now(timezone.utc)
        }
