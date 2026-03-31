import asyncio
import json
from scraper.engine import ScraperEngine
from scraper.amazon_scraper import AmazonScraper
from scraper.exceptions import ProductNotFoundError, ScraperTimeoutError

async def test_amazon():
    print("Iniciando scraping da Amazon...")
    try:
        # Run in headless mode so it doesn't open the UI locally in test
        # Note: if it fails with captcha headless, we can retry with non-headless later, but usually human typing delay helps
        result = await ScraperEngine.run(AmazonScraper, "Echo Dot", headless=True)
        # convert datetime string
        result["scraped_at"] = result["scraped_at"].isoformat()
        print("Scrape Sucesso!")
        print(json.dumps(result, indent=2))
    except (ProductNotFoundError, ScraperTimeoutError) as e:
        print(f"Erro esperado de scraping: {e}")
    except Exception as e:
        print(f"Erro inesperado: {e}")

if __name__ == "__main__":
    asyncio.run(test_amazon())
