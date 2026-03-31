import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from database import get_db
import models
from main import app
from unittest.mock import patch, AsyncMock

# SQLite in-memory para testes
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

models.Base.metadata.create_all(bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)

@patch("scraper.engine.ScraperEngine.run", new_callable=AsyncMock)
def test_scrape_endpoint_success(mock_run):
    # Setup the mock to return data
    mock_run.return_value = {
        "url": "https://mercadolivre.com.br/produto",
        "product_name": "Produto Teste",
        "price": 99.99,
        "currency": "BRL"
    }

    response = client.post(
        "/api/v1/scrape",
        json={"store": "mercadolivre", "product": "Produto Teste"}
    )
    
    assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.json()}"
    data = response.json()
    assert data["product_name"] == "Produto Teste"
    assert data["price"] == 99.99
    assert data["currency"] == "BRL"
    assert "url" in data
    assert "scraped_at" in data

    # Verify if it was saved in DB
    db = TestingSessionLocal()
    item = db.query(models.ProductItem).first()
    assert item is not None
    assert item.product_name == "Produto Teste"
    assert item.price == 99.99
    db.close()

def test_scrape_endpoint_unsupported_store():
    response = client.post(
        "/api/v1/scrape",
        json={"store": "loja-invalida", "product": "Produto"}
    )
    assert response.status_code == 400
    assert "Loja não suportada" in response.json()["detail"]

@patch("scraper.engine.ScraperEngine.run", new_callable=AsyncMock)
def test_scrape_endpoint_product_not_found(mock_run):
    from scraper.exceptions import ProductNotFoundError
    # Raise exception
    mock_run.side_effect = ProductNotFoundError("Produto", "Mercado Livre")

    response = client.post(
        "/api/v1/scrape",
        json={"store": "mercadolivre", "product": "Produto"}
    )
    
    # Needs to return 404 according to requirements
    assert response.status_code == 404
    assert "não foi encontrado" in response.json()["detail"]
