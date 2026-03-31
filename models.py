from sqlalchemy import Column, Integer, String, Float, DateTime
from database import Base
import datetime

class ProductItem(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    source_store = Column(String, index=True)
    product_name = Column(String, index=True)
    url = Column(String)
    price = Column(Float)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
