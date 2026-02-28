from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.order import OrderService
from app.services.user import UserService
from app.schemas.order import OrderCreate, OrderResponse
from app.models.user import User

router = APIRouter()


def get_order_service(db: AsyncSession = Depends(get_db)) -> OrderService:
    return OrderService(db)


def get_user_service(db: AsyncSession = Depends(get_db)) -> UserService:
    return UserService(db)


async def get_current_user(
    x_telegram_id: str | None = Header(None, alias="X-Telegram-ID"),
    user_service: UserService = Depends(get_user_service),
) -> User:
    if not x_telegram_id:
        raise HTTPException(status_code=401, detail="Unauthorized")
    user = await user_service.get_by_telegram_id(x_telegram_id)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")
    return user


@router.post("/", response_model=OrderResponse)
async def create_order(
    order_data: OrderCreate,
    user: User = Depends(get_current_user),
    service: OrderService = Depends(get_order_service),
):
    order = await service.create(user.id, order_data)
    if not order:
        raise HTTPException(status_code=400, detail="Failed to create order (invalid products or insufficient stock)")
    return order


@router.get("/my", response_model=list[OrderResponse])
async def get_my_orders(
    user: User = Depends(get_current_user),
    service: OrderService = Depends(get_order_service),
):
    return await service.get_by_user(user.id)


@router.get("/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    user: User = Depends(get_current_user),
    service: OrderService = Depends(get_order_service),
):
    order = await service.get_by_id(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    if order.user_id != user.id and not user.is_admin:
        raise HTTPException(status_code=403, detail="Access denied")
    return order
