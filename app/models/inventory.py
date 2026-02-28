from sqlalchemy import Column, Integer, ForeignKey, Boolean, Numeric
from sqlalchemy.orm import relationship
from app.database import Base


class Inventory(Base):
    __tablename__ = "inventories"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), unique=True, nullable=False)
    price = Column(Numeric(10, 2), nullable=False)
    quantity = Column(Integer, default=0, nullable=False)
    is_visible = Column(Boolean, default=True)

    product = relationship("Product", back_populates="inventory")
