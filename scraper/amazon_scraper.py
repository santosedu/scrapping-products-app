import asyncio
import re
from datetime import datetime, timezone
from typing import Dict, Any, Optional
from urllib.parse import quote_plus
from .base import BaseScraper
from .exceptions import ProductNotFoundError, ScraperTimeoutError


class AmazonScraper(BaseScraper):
    """Scraper específico para extração na Amazon Brasileira."""

    def __init__(self, page):
        super().__init__(page)
        self.store_name = "Amazon"

    def _extract_search_terms(self, product_name: str) -> list[str]:
        """
        Extrai termos de busca significativos, removendo conectivos comuns.
        Ex: 'RTX 4090' -> ['rtx', '4090']
        """
        stop_words = {
            "de",
            "da",
            "do",
            "em",
            "para",
            "com",
            "e",
            "a",
            "o",
            "um",
            "uma",
            "un",
        }
        tokens = re.findall(r"[A-Za-z0-9]+", product_name.lower())
        return [t for t in tokens if t not in stop_words and len(t) > 1]

    def _calculate_relevance(self, title: str, search_terms: list[str]) -> float:
        """
        Calcula score de relevância do título em relação aos termos de busca.
        Retorna valor entre 0.0 e 1.0.
        """
        if not search_terms:
            return 0.5
        title_lower = title.lower()
        matched = sum(1 for term in search_terms if term in title_lower)
        return matched / len(search_terms)

    async def extract_product(self, product_name: str) -> Dict[str, Any]:
        """
        Navega e extrai as informações do primeiro produto válido correspondente na Amazon.
        Usa tempos de pausa/delay durante digitação para simular comportamento humano
        e bypass das deteccoes de bot.
        """
        try:
            # Indo p página inicial da Amazon BR primeiro para criar contexto orgânico
            await self.page.goto(
                "https://www.amazon.com.br/",
                wait_until="domcontentloaded",
                timeout=15000,
            )

            # Pausa humana
            await asyncio.sleep(1.5)

            # Simular digitação realista
            search_input = self.page.locator("input#twotabsearchtextbox")
            if await search_input.count() > 0:
                await search_input.click()
                await search_input.fill("")
                await search_input.press_sequentially(
                    product_name, delay=100
                )  # delay sutil para typing humano
                await asyncio.sleep(0.5)
                await self.page.keyboard.press("Enter")
            else:
                # Fallback para direct url
                query = quote_plus(product_name)
                url = f"https://www.amazon.com.br/s?k={query}"
                await self.page.goto(url, wait_until="domcontentloaded")

            # Esperar carregar a box de resultados primária
            await self.page.wait_for_selector(
                "div[data-component-type='s-search-result']", timeout=15000
            )
            await asyncio.sleep(1.0)  # estabilizar visualmente

        except Exception as e:
            try:
                await self.page.screenshot(path="amazon_timeout.png")
            except:
                pass
            raise ScraperTimeoutError(
                f"Timeout ao carregar ou buscar resultados na Amazon: {str(e)}"
            )

        try:
            # Pegar todos os cards de resultado
            items = self.page.locator("div[data-component-type='s-search-result']")
            count = await items.count()
            if count == 0:
                raise ProductNotFoundError(product_name, self.store_name)

            search_terms = self._extract_search_terms(product_name)

            best_item = None
            best_relevance = 0.0

            for i in range(count):
                item_loc = items.nth(i)

                class_name = await item_loc.get_attribute("class") or ""
                if "AdHolder" in class_name:
                    continue

                sponsored_text = item_loc.locator(
                    ".puis-sponsored-label-text, .puis-sponsored-label-info-icon"
                )
                if await sponsored_text.count() > 0:
                    continue

                price_whole_loc = item_loc.locator(".a-price-whole")
                if await price_whole_loc.count() == 0:
                    continue

                title_loc = item_loc.locator("h2 a span, h2 span, h2")
                item_title = ""
                if await title_loc.count() > 0:
                    for j in range(await title_loc.count()):
                        t = await title_loc.nth(j).inner_text()
                        if t.strip():
                            item_title = t.strip()
                            break

                relevance = self._calculate_relevance(item_title, search_terms)

                if relevance > best_relevance:
                    best_relevance = relevance
                    best_item = item_loc

                if relevance >= 0.8:
                    break

            valid_item = best_item
            if not valid_item:
                raise ProductNotFoundError(product_name, self.store_name)

            # 1. Extração do Titulo
            title_loc = valid_item.locator("h2 a span, h2 span, h2")
            if await title_loc.count() == 0:
                html = await valid_item.inner_html()
                raise Exception(f"No title found in item. HTML: {html[:500]}")

            # Pega o primeiro texto válido do titulo
            for j in range(await title_loc.count()):
                t = await title_loc.nth(j).inner_text()
                if t.strip():
                    title_text = t.strip()
                    break
            else:
                title_text = ""

            if not title_text:
                raise Exception("Empty title text")

            # 2. Extração do Link
            link_loc = valid_item.locator("h2 a, a.a-link-normal.s-no-outline")
            if await link_loc.count() == 0:
                raise Exception("No link found")
            href = await link_loc.first.get_attribute("href")
            link_href = (
                f"https://www.amazon.com.br{href}"
                if href and href.startswith("/")
                else href
            )

            # 3. Extração do Preço (reunindo a-price-whole e a-price-fraction separados na amazon)
            price_whole_loc = valid_item.locator(".a-price-whole").first
            price_fraction_loc = valid_item.locator(".a-price-fraction").first

            if await price_whole_loc.count() == 0:
                raise Exception("No price_whole found despite valid_item condition")

            whole_text = await price_whole_loc.inner_text()
            fraction_text = "00"

            if await price_fraction_loc.count() > 0:
                fraction_text = await price_fraction_loc.inner_text()

            # 4. Formatação do float
            # a-price-whole as vezes tem virgula ou ponto (ex: 2.399, ou 2.399 ou 2,399)
            clean_whole = re.sub(
                r"[^\d]", "", whole_text
            )  # Filtra so digitos, "2.399," -> "2399"
            clean_fraction = re.sub(r"[^\d]", "", fraction_text)

            final_price_str = f"{clean_whole}.{clean_fraction}"
            try:
                price_float = float(final_price_str)
            except ValueError:
                price_float = 0.0

            return {
                "url": link_href,
                "product_name": title_text,
                "price": price_float,
                "currency": "BRL",
                "scraped_at": datetime.now(timezone.utc),
            }
        except ProductNotFoundError:
            try:
                await self.page.screenshot(path="amazon_error_pnf.png")
            except:
                pass
            raise
