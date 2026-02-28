from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from app.models.order import Order, OrderStatus, PaymentType
from app.models.order_item import OrderItem
from app.models.inventory import Inventory
from app.models.product import Product
from app.schemas.order import OrderCreate
from decimal import Decimal


class OrderService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_by_id(self, order_id: int) -> Order | None:
        result = await self.db.execute(
            select(Order)
            .options(joinedload(Order.items))
            .where(Order.id == order_id)
        )
        return result.scalar_one_or_none()

    async def get_by_user(self, user_id: int) -> list[Order]:
        result = await self.db.execute(
            select(Order)
            .options(joinedload(Order.items))
            .where(Order.user_id == user_id)
            .order_by(Order.created_at.desc())
        )
        return list(result.scalars().unique().all())

    async def create(self, user_id: int, order_data: OrderCreate) -> Order | None:
        # Recalculate total price from database (never trust frontend)
        total_price = Decimal("0")
        items_to_create = []

        for item_data in order_data.items:
            product = await self.db.get(Product, item_data.product_id)
            if not product or not product.is_active:
                return None

            inventory = await self.db.get(Inventory, product.inventory.id) if product.inventory else None
            if not inventory or not inventory.is_visible or inventory.quantity < item_data.quantity:
                return None

            # Check if reducing stock would go negative
            if inventory.quantity - item_data.quantity < 0:
                return None

            item_total = inventory.price * item_data.quantity
            total_price += item_total
            items_to_create.append({
                "product_id": item_data.product_id,
                "quantity": item_data.quantity,
                "price_at_purchase": inventory.price,
            })

        # Determine initial status based on payment type
        if order_data.payment_type == PaymentType.CASH:
            initial_status = OrderStatus.REVIEWING
        else:
            initial_status = OrderStatus.REVIEWING

        # Create order
        order = Order(
            user_id=user_id,
            status=initial_status,
            payment_type=order_data.payment_type,
            address=order_data.address if order_data.payment_type == PaymentType.MANUAL_TRANSFER else None,
            total_price=total_price,
        )
        self.db.add(order)
        await self.db.flush()

        # Create order items
        for item_data in items_to_create:
            order_item = OrderItem(
                order_id=order.id,
                **item_data,
            )
            self.db.add(order_item)

        # Reduce inventory stock
        for item_data in order_data.items:
            product = await self.db.get(Product, item_data.product_id)
            if product and product.inventory:
                inventory = await self.db.get(Inventory, product.inventory.id)
                if inventory:
                    inventory.quantity -= item_data.quantity

        await self.db.flush()
        await self.db.refresh(order)
        await self.db.refresh(order, attribute_names=["items"])

        return order

    async def update_status(self, order: Order, new_status: OrderStatus) -> Order:
        order.status = new_status
        await self.db.flush()
        await self.db.refresh(order)
        return order

    async def get_all(self) -> list[Order]:
        result = await self.db.execute(
            select(Order)
            .options(joinedload(Order.items))
            .order_by(Order.created_at.desc())
        )
        return list(result.scalars().unique().all())

    async def user_can_review_product(self, user_id: int, product_id: int) -> bool:
        # Check if user has a completed order containing this product
        result = await self.db.execute(
            select(Order)
            .join(OrderItem)
            .where(Order.user_id == user_id)
            .where(Order.status == OrderStatus.COMPLETED)
            .where(OrderItem.product_id == product_id)
        )
        order = result.scalar_one_or_none()
        return order is not None
