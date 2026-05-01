from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
import asyncio
from contextlib import asynccontextmanager
from app.bot import router as bot_router, bot_instance

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Setup resources on startup
    print("Project Echo backend is starting...")
    await bot_instance.initialize()
    # asyncio.create_task(start_scheduler()) # Replaced by Celery
    yield
    # Clean up resources on shutdown
    print("Project Echo backend is shutting down...")
    if bot_instance.app.updater and bot_instance.app.updater.running:
        await bot_instance.app.updater.stop()
    await bot_instance.app.stop()

from app.core.security import get_current_user
from app.api.auth import router as auth_router
from app.db.database import engine, Base

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Project Echo", lifespan=lifespan)

from app.core.config import settings

origins = [
    "http://localhost:5173",
    "https://localhost:5173",
]
if settings.frontend_url:
    origins.append(settings.frontend_url)

# Setup CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_origin_regex=r"https://.*\.vercel\.app",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Public Auth Routes
app.include_router(auth_router, prefix="/api")

# Protected Routes (Require Login)
# The bot router must be public so Telegram servers can hit the webhook endpoint
app.include_router(bot_router)

@app.get("/", dependencies=[Depends(get_current_user)])
async def root():
    return {"status": "ok", "message": "Project Echo is running for authenticated users"}
# trigger reload
