import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from app.database import init_db, async_session_maker
from app.api import api_router
from app.admin import admin_router
from app.bot import bot, start_bot, stop_bot
from app.config import settings
from app.services.user import UserService
from app.schemas.user import UserCreate
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Initializing database...")
    await init_db()
    logger.info("Database initialized")
    
    # Start bot in background
    bot_task = asyncio.create_task(start_bot())
    logger.info("Bot started")
    
    yield
    
    # Shutdown
    logger.info("Shutting down...")
    await stop_bot()
    bot_task.cancel()
    try:
        await bot_task
    except asyncio.CancelledError:
        pass


app = FastAPI(title="Telegram Shop", lifespan=lifespan)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Static files
app.mount("/static", StaticFiles(directory="app/webapp/static"), name="static")

# WebApp route
@app.get("/webapp")
async def webapp():
    return FileResponse("app/webapp/index.html")


# API routes
app.include_router(api_router, prefix="/api")

# Admin routes
app.include_router(admin_router, prefix="/admin")


# Middleware to create/update user from Telegram
@app.middleware("http")
async def create_user_middleware(request: Request, call_next):
    telegram_id = request.headers.get("X-Telegram-ID")
    
    if telegram_id and request.url.path.startswith("/api/"):
        async with async_session_maker() as db:
            user_service = UserService(db)
            user = await user_service.get_by_telegram_id(telegram_id)
            
            if not user:
                # Create new user
                telegram_user = request.headers.get("X-Telegram-User", "{}")
                import json
                try:
                    user_data = json.loads(telegram_user)
                except:
                    user_data = {}
                
                await user_service.create(UserCreate(
                    telegram_id=telegram_id,
                    name=user_data.get("first_name", "") + " " + user_data.get("last_name", ""),
                ))
    
    return await call_next(request)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
