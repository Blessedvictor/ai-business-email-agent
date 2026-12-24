from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes.email import router as email_router
from app.api.routes.intelligence import router as intelligence_router
from app.api.routes.semantic_search import (
    router as semantic_search_router,
)
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.models import entities  # noqa: F401 - register ORM models before create_all


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize database tables on application startup."""
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)


@app.get("/health", tags=["Health"])
def health_check():
    """Return service health status."""
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
    }


app.include_router(email_router)
app.include_router(intelligence_router)
app.include_router(semantic_search_router)
