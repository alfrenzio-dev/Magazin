from app.api.routes.users import router as users
from app.api.routes.categories import router as categories
from app.api.routes.products import router as products
from app.api.routes.orders import router as orders
from app.api.routes.reviews import router as reviews

__all__ = ["users", "categories", "products", "orders", "reviews"]
