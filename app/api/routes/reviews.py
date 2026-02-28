from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.review import ReviewService
from app.services.order import OrderService
from app.services.product import ProductService
from app.schemas.review import ReviewCreate, ReviewResponse
from app.models.user import User

router = APIRouter()


def get_review_service(db: AsyncSession = Depends(get_db)) -> ReviewService:
    return ReviewService(db)


def get_order_service(db: AsyncSession = Depends(get_db)) -> OrderService:
    return OrderService(db)


def get_product_service(db: AsyncSession = Depends(get_db)) -> ProductService:
    return ProductService(db)


async def get_current_user(
    x_telegram_id: str | None = Header(None, alias="X-Telegram-ID"),
    user_service=None,  # Injected via dependency
) -> User:
    from app.services.user import UserService
    if not x_telegram_id:
        raise HTTPException(status_code=401, detail="Unauthorized")
    # User validation done at higher level
    return User(telegram_id=x_telegram_id, name="", id=0)


@router.post("/", response_model=ReviewResponse)
async def create_review(
    review_data: ReviewCreate,
    x_telegram_id: str = Header(..., alias="X-Telegram-ID"),
    review_service: ReviewService = Depends(get_review_service),
    order_service: OrderService = Depends(get_order_service),
    product_service: ProductService = Depends(get_product_service),
    user_service=None,
):
    from app.services.user import UserService
    from app.database import async_session_maker
    
    async with async_session_maker() as db:
        user_service = UserService(db)
        user = await user_service.get_by_telegram_id(x_telegram_id)
        
        if not user:
            raise HTTPException(status_code=401, detail="User not found")
        
        # Check if user can review this product
        can_review = await order_service.user_can_review_product(user.id, review_data.product_id)
        if not can_review:
            raise HTTPException(status_code=403, detail="You can only review products from completed orders")
        
        # Check if user already reviewed this product
        existing_reviews = await review_service.get_by_user(user.id)
        for review in existing_reviews:
            if review.product_id == review_data.product_id:
                raise HTTPException(status_code=400, detail="You already reviewed this product")
        
        review = await review_service.create(review_data, user.id)
        return review


@router.get("/product/{product_id}", response_model=list[ReviewResponse])
async def get_product_reviews(
    product_id: int,
    review_service: ReviewService = Depends(get_review_service),
    product_service: ProductService = Depends(get_product_service),
):
    product = await product_service.get_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return await review_service.get_by_product(product_id)
