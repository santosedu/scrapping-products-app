from pydantic import BaseModel, ConfigDict
from datetime import datetime


class ScrapeRequest(BaseModel):
    store: str
    product: str


class ScrapedProduct(BaseModel):
    id: int | None = None
    url: str
    product_name: str
    price: float
    currency: str = "BRL"
    scraped_at: datetime

    model_config = ConfigDict(from_attributes=True)
