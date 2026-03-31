from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from database import engine, get_db
import models
import schemas
from scraper.engine import ScraperEngine
from scraper.ml_scraper import MLScraper
from scraper.kabum_scraper import KabumScraper
from scraper.amazon_scraper import AmazonScraper
from scraper.exceptions import ProductNotFoundError, ScraperTimeoutError
import datetime

# Inicializa as tabelas do SQLite baseados nos Models herdados de Base
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Product Scraper App",
    description="Motor de busca de preços da Amazon, Mercado Livre e Kabum",
)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/health")
def health_check(db: Session = Depends(get_db)):
    return {"status": "ok", "db": "connected"}


@app.post("/api/v1/scrape", response_model=schemas.ScrapedProduct)
async def scrape_endpoint(
    payload: schemas.ScrapeRequest, db: Session = Depends(get_db)
):
    store = payload.store.lower()
    scraper_map = {
        "mercadolivre": MLScraper,
        "kabum": KabumScraper,
        "amazon": AmazonScraper,
    }

    if store not in scraper_map:
        raise HTTPException(status_code=400, detail="Loja não suportada.")

    scraper_class = scraper_map[store]

    try:
        data = await ScraperEngine.run(scraper_class, payload.product, headless=True)

        # Salva no banco de dados
        db_item = models.ProductItem(
            source_store=store,
            product_name=data.get("product_name", payload.product),
            url=data.get("url", ""),
            price=data.get("price", 0.0),
            created_at=datetime.datetime.utcnow(),
        )
        db.add(db_item)
        db.commit()
        db.refresh(db_item)

        # Criação do modelo que será retornado com o ID
        scraped_product = schemas.ScrapedProduct(
            id=db_item.id,
            url=db_item.url,
            product_name=db_item.product_name,
            price=db_item.price,
            currency=data.get("currency", "BRL"),
            scraped_at=db_item.created_at,
        )

        return scraped_product
    except (ProductNotFoundError, ScraperTimeoutError) as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.delete("/api/products/{product_id}")
async def delete_product(product_id: int, db: Session = Depends(get_db)):
    db_item = (
        db.query(models.ProductItem).filter(models.ProductItem.id == product_id).first()
    )
    if not db_item:
        raise HTTPException(status_code=404, detail="Produto não encontrado.")
    db.delete(db_item)
    db.commit()
    return {"status": "deleted", "id": product_id}
