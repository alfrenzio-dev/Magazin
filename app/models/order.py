from sqlalchemy import Column, Integer, String, ForeignKey, Numeric, DateTime, Enum as SQLEnum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from app.database import Base


class OrderStatus(str, enum.Enum):
    # For CASH orders
    REVIEWING = "reviewing"
    PREPARING = "preparing"
    READY = "ready"
    COMPLETED = "completed"
    # For MANUAL_TRANSFER orders
    WAITING_PAYMENT = "waiting_payment"
    SHIPPING = "shipping"


class PaymentType(str, enum.Enum):
    CASH = "cash"
    MANUAL_TRANSFER = "manual_transfer"


class Order(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    status = Column(SQLEnum(OrderStatus), default=OrderStatus.REVIEWING, nullable=False)
    payment_type = Column(SQLEnum(PaymentType), nullable=False)
    address = Column(String, nullable=True)
    total_price = Column(Numeric(10, 2), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order")
