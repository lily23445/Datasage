from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.analyze.routes import router as analyze_router
from app.auth.routes import router as auth_router
from app.chat.routes import router as chat_router
from app.config import settings
from app.datasets.routes import router as datasets_router
from app.db.database import SessionLocal, init_db
from app.datasets.manager import dataset_manager


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db()
    db = SessionLocal()
    try:
        dataset_manager.ensure_demo(db)
    finally:
        db.close()
    yield


app = FastAPI(
    title="DataSage API",
    description="AI-powered enterprise analytics with deterministic Pandas execution",
    version="2.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(datasets_router)
app.include_router(analyze_router)
app.include_router(chat_router)


@app.get("/api/health")
def health() -> dict:
    return {
        "status": "ok",
        "groq_configured": bool(settings.groq_api_key),
        "google_configured": bool(settings.google_client_id),
        "model": settings.groq_model,
        "database": settings.database_url.split("@")[-1]
        if "@" in settings.database_url
        else settings.database_url,
    }
