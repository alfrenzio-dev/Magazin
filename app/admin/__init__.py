from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.category import CategoryService
from app.services.product import ProductService
from app.services.inventory import InventoryService
from app.services.order import OrderService
from app.services.user import UserService
from app.schemas.category import CategoryCreate, CategoryResponse, CategoryUpdate
from app.schemas.product import ProductCreate, ProductResponse, ProductUpdate
from app.schemas.inventory import InventoryCreate, InventoryResponse, InventoryUpdate
from app.schemas.order import OrderResponse
from app.models.order import OrderStatus
from app.config import settings

admin_router = APIRouter()


async def verify_admin(x_telegram_id: str = Header(..., alias="X-Telegram-ID")):
    if int(x_telegram_id) not in settings.admin_ids:
        raise HTTPException(status_code=403, detail="Admin access required")
    return x_telegram_id


# Category endpoints
@admin_router.post("/categories", response_model=CategoryResponse)
async def admin_create_category(
    category_data: CategoryCreate,
    telegram_id: str = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    service = CategoryService(db)
    return await service.create(category_data)


@admin_router.put("/categories/{category_id}/toggle", response_model=CategoryResponse)
async def admin_toggle_category(
    category_id: int,
    telegram_id: str = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    service = CategoryService(db)
    category = await service.get_by_id(category_id)
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
    return await service.update(category, CategoryUpdate(is_active=not category.is_active))


# Product endpoints
@admin_router.post("/products", response_model=ProductResponse)
async def admin_create_product(
    product_data: ProductCreate,
    telegram_id: str = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    service = ProductService(db)
    return await service.create(product_data)


@admin_router.put("/products/{product_id}", response_model=ProductResponse)
async def admin_update_product(
    product_id: int,
    product_data: ProductUpdate,
    telegram_id: str = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    service = ProductService(db)
    product = await service.get_by_id(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return await service.update(product, product_data)


# Inventory endpoints
@admin_router.post("/inventory", response_model=InventoryResponse)
async def admin_create_inventory(
    inventory_data: InventoryCreate,
    telegram_id: str = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    service = InventoryService(db)
    return await service.create(inventory_data)


@admin_router.put("/inventory/{product_id}", response_model=InventoryResponse)
async def admin_update_inventory(
    product_id: int,
    inventory_data: InventoryUpdate,
    telegram_id: str = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    service = InventoryService(db)
    inventory = await service.get_by_product(product_id)
    if not inventory:
        raise HTTPException(status_code=404, detail="Inventory not found")
    return await service.update(inventory, inventory_data)


@admin_router.post("/inventory/bulk-enable", response_model=dict)
async def admin_bulk_enable_inventory(
    telegram_id: str = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    service = InventoryService(db)
    count = await service.bulk_enable_all()
    return {"enabled_count": count}


# Order endpoints
@admin_router.get("/orders", response_model=list[OrderResponse])
async def admin_get_all_orders(
    telegram_id: str = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    service = OrderService(db)
    return await service.get_all()


@admin_router.put("/orders/{order_id}/status", response_model=OrderResponse)
async def admin_update_order_status(
    order_id: int,
    new_status: OrderStatus,
    telegram_id: str = Depends(verify_admin),
    db: AsyncSession = Depends(get_db),
):
    service = OrderService(db)
    order = await service.get_by_id(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return await service.update_status(order, new_status)
