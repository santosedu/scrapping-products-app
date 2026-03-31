import pytest
import asyncio
from unittest.mock import AsyncMock
from playwright.async_api import async_playwright
from scraper.ml_scraper import MLScraper
from scraper.kabum_scraper import KabumScraper
from scraper.amazon_scraper import AmazonScraper
from scraper.exceptions import ProductNotFoundError

mock_ml_dom = """
<html><body>
<div class="ui-search-layout__item">
    <h2 class="poly-component__title"><a href="/produto/ml123">Produto ML Teste</a></h2>
    <span class="andes-money-amount__fraction">2.500</span>
    <span class="andes-money-amount__cents">50</span>
</div>
</body></html>
"""

mock_kabum_dom = """
<html><body>
<a href="/produto/kabum123">
    <span>Produto Kabum Teste Super Longo E Legal</span>
    <div>R$ 3.000,99</div>
    <div>R$ 2.500,00</div>
</a>
</body></html>
"""

mock_amazon_dom = """
<html><body>
<div data-component-type="s-search-result">
    <h2><a class="a-link-normal s-no-outline" href="/produto/amazon123"><span>Produto Amazon Teste</span></a></h2>
    <span class="a-price-whole">4.000</span>
    <span class="a-price-fraction">99</span>
</div>
</body></html>
"""

@pytest.fixture(scope="module")
def event_loop():
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()

@pytest.mark.asyncio
async def test_ml_scraper_mock():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.set_content(mock_ml_dom)
        
        scraper = MLScraper(page)
        scraper.page.goto = AsyncMock() # Evita navegação real
        
        res = await scraper.extract_product("Teste")
        assert res["product_name"] == "Produto ML Teste"
        assert res["price"] == 2500.50
        assert "ml123" in res["url"]
        await browser.close()

@pytest.mark.asyncio
async def test_kabum_scraper_mock():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.set_content(mock_kabum_dom)
        
        scraper = KabumScraper(page)
        scraper.page.goto = AsyncMock()
        
        res = await scraper.extract_product("Teste")
        assert res["product_name"] == "Produto Kabum Teste Super Longo E Legal"
        assert res["price"] == 3000.99
        assert "kabum" in res["url"]
        await browser.close()

@pytest.mark.asyncio
async def test_amazon_scraper_mock():
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        await page.set_content(mock_amazon_dom)
        
        scraper = AmazonScraper(page)
        scraper.page.goto = AsyncMock()
        scraper.page.keyboard.press = AsyncMock()
        
        async def mock_count(): return 0
        input_loc = AsyncMock()
        input_loc.count = mock_count
        
        orig_locator = page.locator
        scraper.page.locator = lambda selector: input_loc if "twotabsearchtextbox" in selector else orig_locator(selector)
        
        res = await scraper.extract_product("Teste")
        assert "Produto Amazon Teste" in res["product_name"]
        assert res["price"] == 4000.99
        await browser.close()
