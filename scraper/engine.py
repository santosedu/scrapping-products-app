from contextlib import asynccontextmanager
from playwright.async_api import async_playwright, Page
from typing import AsyncGenerator, Callable, Any, Type
from .base import BaseScraper

@asynccontextmanager
async def get_browser_page(headless: bool = True) -> AsyncGenerator[Page, None]:
    """
    Gerenciador de contexto assíncrono para o ecossistema do Playwright.
    Garante a abertura e fechamento seguro do navegador e páginas.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            viewport={"width": 1920, "height": 1080}
        )
        page = await context.new_page()
        
        try:
            yield page
        finally:
            await context.close()
            await browser.close()

class ScraperEngine:
    """Módulo de orquestração assíncrona para instanciar contextos de Scraper."""
    
    @staticmethod
    async def run(scraper_class: Type[BaseScraper], product_name: str, headless: bool = True) -> dict[str, Any]:
        """
        Executa a orquestração instanciando o page e o classe concreta do scraper.
        
        Args:
            scraper_class: Tipo do Scraper a ser utilizado
            product_name: Produto pesquisado
            headless: Se deve rodar o browser em headless
            
        Returns:
            Dict com os dados extraidos
        """
        async with get_browser_page(headless=headless) as page:
            scraper_instance = scraper_class(page=page)
            return await scraper_instance.extract_product(product_name=product_name)
