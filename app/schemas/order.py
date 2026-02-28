from pydantic import BaseModel, ConfigDict, Field
from typing import List, Optional
from decimal import Decimal
from datetime import datetime
from enum import Enum


class OrderStatus(str, Enum):
    REVIEWING = "reviewing"
    PREPARING = "preparing"
    READY = "ready"
    COMPLETED = "completed"
    WAITING_PAYMENT = "waiting_payment"
    SHIPPING = "shipping"


class PaymentType(str, Enum):
    CASH = "cash"
    MANUAL_TRANSFER = "manual_transfer"


class OrderItemBase(BaseModel):
    product_id: int
    quantity: int = Field(ge=1)


class OrderItemCreate(OrderItemBase):
    pass


class OrderItemResponse(OrderItemBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    order_id: int
    price_at_purchase: Decimal


class OrderBase(BaseModel):
    payment_type: PaymentType
    address: Optional[str] = None


class OrderCreate(OrderBase):
    items: List[OrderItemCreate]
    name: str
    phone: str


class OrderResponse(OrderBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    status: OrderStatus
    total_price: Decimal
    created_at: datetime
    items: List[OrderItemResponse]
