from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

from app.api.routes.approvals import router as approvals_router
from app.api.routes.briefing import router as briefing_router
from app.api.routes.demo import router as demo_router
from app.api.routes.email import router as email_router
from app.api.routes.intelligence import router as intelligence_router
from app.api.routes.semantic_search import (
    router as semantic_search_router,
)
from app.core.config import settings
from app.db.base import Base
from app.db.session import engine
from app.models import entities  # noqa: F401 - register ORM models before create_all


def _ensure_sqlite_columns() -> None:
    """Safely add new columns to existing SQLite tables if upgrading in place."""
    if not settings.DATABASE_URL.startswith("sqlite"):
        return
    with engine.begin() as conn:
        cols = {
            row[1]
            for row in conn.execute(text("PRAGMA table_info(email_analyses)")).fetchall()
        }
        if "category" not in cols:
            conn.execute(
                text(
                    "ALTER TABLE email_analyses ADD COLUMN category VARCHAR(100) NOT NULL DEFAULT 'general_communication'"
                )
            )
        if "action_items" not in cols:
            conn.execute(
                text(
                    "ALTER TABLE email_analyses ADD COLUMN action_items JSON NOT NULL DEFAULT '[]'"
                )
            )


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Initialize database tables on application startup."""
    Base.metadata.create_all(bind=engine)
    _ensure_sqlite_columns()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
    lifespan=lifespan,
)

STATIC_DIR = Path(__file__).resolve().parent / "static"
ASSETS_DIR = STATIC_DIR / "assets"
if ASSETS_DIR.exists():
    app.mount("/assets", StaticFiles(directory=ASSETS_DIR), name="assets")


@app.get("/", include_in_schema=False)
def serve_dashboard():
    """Serve the built frontend web application."""
    index_path = STATIC_DIR / "index.html"
    if index_path.exists():
        return FileResponse(index_path)
    return {"message": "Frontend not built yet. Visit /docs for Swagger UI."}


@app.get("/health", tags=["Health"])
def health_check():
    """Return service health status."""
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "analysis_mode": "llm" if settings.USE_LLM_ANALYSIS else "rules",
    }


app.include_router(email_router)
app.include_router(intelligence_router)
app.include_router(semantic_search_router)
app.include_router(briefing_router)
app.include_router(demo_router)
app.include_router(approvals_router)
