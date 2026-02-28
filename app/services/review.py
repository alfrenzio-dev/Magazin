from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.review import Review
from app.schemas.review import ReviewCreate


class ReviewService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create(self, review_data: ReviewCreate, user_id: int) -> Review:
        review = Review(
            user_id=user_id,
            **review_data.model_dump(),
        )
        self.db.add(review)
        await self.db.flush()
        await self.db.refresh(review)
        return review

    async def get_by_product(self, product_id: int) -> list[Review]:
        result = await self.db.execute(
            select(Review).where(Review.product_id == product_id)
        )
        return list(result.scalars().all())

    async def get_by_user(self, user_id: int) -> list[Review]:
        result = await self.db.execute(
            select(Review).where(Review.user_id == user_id)
        )
        return list(result.scalars().all())
