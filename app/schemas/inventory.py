from pydantic import BaseModel, ConfigDict
from decimal import Decimal
from typing import Optional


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
