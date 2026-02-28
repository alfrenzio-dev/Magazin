from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.product import Product
from app.models.inventory import Inventory
from app.schemas.product import ProductCreate, ProductUpdate


class ProductService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_category(self, category_id: int, active_only: bool = True) -> list[Product]:
        query = select(Product).where(Product.category_id == category_id)
        if active_only:
            query = query.where(Product.is_active == True)
        result = await self.db.execute(query)
        return list(result.scalars().all())

    async def get_by_id(self, product_id: int) -> Product | None:
        result = await self.db.execute(
            select(Product).where(Product.id == product_id)
        )
        return result.scalar_one_or_none()

    async def get_with_inventory(self, product_id: int) -> Product | None:
        result = await self.db.execute(
            select(Product)
            .where(Product.id == product_id)
        )
        product = result.scalar_one_or_none()
        if product:
            await self.db.refresh(product, attribute_names=["inventory"])
        return product

    async def get_all_visible(self) -> list[Product]:
        result = await self.db.execute(
            select(Product)
            .join(Inventory)
            .where(Product.is_active == True)
            .where(Inventory.is_visible == True)
            .where(Inventory.quantity > 0)
        )
        return list(result.scalars().unique().all())

    async def create(self, product_data: ProductCreate) -> Product:
        product = Product(**product_data.model_dump())
        self.db.add(product)
        await self.db.flush()
        await self.db.refresh(product)
        return product

    async def update(self, product: Product, update_data: ProductUpdate) -> Product:
        for field, value in update_data.model_dump(exclude_unset=True).items():
            setattr(product, field, value)
        await self.db.flush()
        await self.db.refresh(product)
        return product
