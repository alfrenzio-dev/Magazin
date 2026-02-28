from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from app.database import get_db
from app.services.product import ProductService
from app.schemas.product import ProductResponse


router = APIRouter()


def get_product_service(db: AsyncSession = Depends(get_db)) -> ProductService:
    return ProductService(db)


@router.get("/", response_model=list[ProductResponse])
async def get_products(
    service: ProductService = Depends(get_product_service),
):
    return await service.get_all_visible()


@router.get("/category/{category_id}", response_model=list[ProductResponse])
async def get_products_by_category(
    category_id: int,
    service: ProductService = Depends(get_product_service),
):
    return await service.get_by_category(category_id, active_only=True)


@router.get("/{product_id}", response_model=ProductResponse)
async def get_product(
    product_id: int,
    service: ProductService = Depends(get_product_service),
):
    product = await service.get_with_inventory(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")
    return product
