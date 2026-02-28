from pydantic import BaseModel, ConfigDict
from typing import Optional
from decimal import Decimal


class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    category_id: int


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    category_id: Optional[int] = None
    is_active: Optional[bool] = None


class ProductResponse(ProductBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    is_active: bool
    inventory: Optional["InventoryResponse"] = None


class InventoryBase(BaseModel):
    price: Decimal
    quantity: int


class InventoryCreate(InventoryBase):
    product_id: int


class InventoryUpdate(BaseModel):
    price: Optional[Decimal] = None
    quantity: Optional[int] = None
    is_visible: Optional[bool] = None


class InventoryResponse(InventoryBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    is_visible: bool
