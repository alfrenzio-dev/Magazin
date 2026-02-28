# Telegram Shop System

A minimal but structurally correct monolithic Telegram shop system with:
- Telegram Bot
- Telegram WebApp (frontend)
- Admin panel
- REST API
- PostgreSQL (dev mode may use SQLite)

## Tech Stack

**Backend:**
- FastAPI
- SQLAlchemy
- Pydantic
- Alembic (migrations)
- aiogram (long polling)

**Database:**
- PostgreSQL (default)
- SQLite fallback in development

**Frontend:**
- Simple HTML + CSS + Vanilla JS
- No React, no frameworks

## Project Structure

```
app/
  main.py
  config.py
  database.py
  models/
  schemas/
  api/
  services/
  bot/
  admin/
  webapp/
alembic/
.env
requirements.txt
```

## Setup Commands

### 1. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

### 2. Install requirements

```bash
pip install -r requirements.txt
```

### 3. Configure environment

Edit `.env` file with your settings:

```
BOT_TOKEN=your_bot_token_here
DATABASE_URL=sqlite+aiosqlite:///./dev.db
BASE_WEBAPP_URL=https://your-ngrok-url.ngrok.io
ADMIN_IDS=123456789,987654321
```

For PostgreSQL:
```
DATABASE_URL=postgresql+asyncpg://user:password@localhost:5432/telegram_shop
```

### 4. Run migrations

```bash
alembic upgrade head
```

### 5. Run backend

```bash
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 6. Run bot (separate terminal)

The bot starts automatically with the backend. If you need to run it separately:

```bash
python -c "import asyncio; from app.bot import start_bot; asyncio.run(start_bot())"
```

## API Endpoints

### Public API
- `GET /api/categories` - List categories
- `GET /api/products` - List all visible products
- `GET /api/products/category/{category_id}` - List products by category
- `GET /api/products/{product_id}` - Get product details
- `POST /api/orders/` - Create order (requires X-Telegram-ID header)
- `GET /api/orders/my` - Get user's orders (requires X-Telegram-ID header)
- `GET /api/orders/{order_id}` - Get order details
- `POST /api/reviews/` - Create review (requires X-Telegram-ID header)
- `GET /api/reviews/product/{product_id}` - Get product reviews

### Admin API (requires admin authentication)
- `POST /admin/categories` - Create category
- `PUT /admin/categories/{category_id}/toggle` - Toggle category active status
- `POST /admin/products` - Create product
- `PUT /admin/products/{product_id}` - Update product
- `POST /admin/inventory` - Create inventory
- `PUT /admin/inventory/{product_id}` - Update inventory
- `POST /admin/inventory/bulk-enable` - Bulk enable all inventory
- `GET /admin/orders` - Get all orders
- `PUT /admin/orders/{order_id}/status` - Update order status

## Order Statuses

**For CASH orders:**
- reviewing → preparing → ready → completed

**For MANUAL_TRANSFER orders:**
- reviewing → waiting_payment → preparing → shipping → completed

## Features

- View categories and products
- Add to cart (localStorage)
- Checkout with CASH or MANUAL_TRANSFER payment
- Enter name, phone, and address (required for MANUAL_TRANSFER)
- Create orders
- View "My Orders"
- Leave reviews (only for completed orders with purchased products)
- Admin panel for managing categories, products, inventory, and orders
- Telegram bot with WebApp button

## Important Logic Rules

- Never trust frontend price - recalculated at checkout
- Save price_at_purchase for each order item
- Reduce inventory quantity when order is created
- Prevent negative stock
- Enforce review permission via completed orders
