from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.inventory import Inventory
from app.schemas.inventory import InventoryCreate, InventoryUpdate


class InventoryService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_product(self, product_id: int) -> Inventory | None:
        result = await self.db.execute(
            select(Inventory).where(Inventory.product_id == product_id)
        )
        return result.scalar_one_or_none()

    async def create(self, inventory_data: InventoryCreate) -> Inventory:
        inventory = Inventory(**inventory_data.model_dump())
        self.db.add(inventory)
        await self.db.flush()
        await self.db.refresh(inventory)
        return inventory

    async def update(self, inventory: Inventory, update_data: InventoryUpdate) -> Inventory:
        for field, value in update_data.model_dump(exclude_unset=True).items():
            setattr(inventory, field, value)
        await self.db.flush()
        await self.db.refresh(inventory)
        return inventory

    async def reduce_stock(self, inventory: Inventory, quantity: int) -> bool:
        if inventory.quantity < quantity:
            return False
        inventory.quantity -= quantity
        await self.db.flush()
        return True

    async def bulk_enable_all(self) -> int:
        result = await self.db.execute(
            select(Inventory)
        )
        inventories = result.scalars().all()
        count = 0
        for inv in inventories:
            inv.is_visible = True
            count += 1
        await self.db.flush()
        return count
