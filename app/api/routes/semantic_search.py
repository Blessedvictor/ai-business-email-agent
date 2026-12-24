from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.semantic_search import (
    SemanticIndexResponse,
    SemanticSearchResponse,
)
from app.services import semantic_search

router = APIRouter(
    prefix="/api/v1/semantic-search",
    tags=["Semantic Email Search"],
)


# ==========================================
# 1. INDEX ALL EMAILS
# ==========================================


@router.post(
    "/index-all",
    response_model=SemanticIndexResponse,
)
def index_all(db: Session = Depends(get_db)):
    return semantic_search.index_all_emails(db)


# ==========================================
# 2. INDEX ONE EMAIL
# ==========================================


@router.post("/index/{email_id}")
def index_one(
    email_id: int,
    db: Session = Depends(get_db),
):
    result = semantic_search.index_one_email(db, email_id)
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Email not found",
        )
    return result


# ==========================================
# 3. SEARCH BY MEANING
# ==========================================


@router.get(
    "/search",
    response_model=SemanticSearchResponse,
)
def search(
    q: str = Query(min_length=2, max_length=500),
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db),
):
    results = semantic_search.semantic_search_emails(
        db,
        query=q,
        limit=limit,
    )
    return {
        "query": q,
        "count": len(results),
        "results": results,
    }


# ==========================================
# 4. VECTOR DATABASE STATISTICS
# ==========================================


@router.get("/statistics")
def statistics():
    return semantic_search.get_search_statistics()
