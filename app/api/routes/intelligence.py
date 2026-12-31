from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.intelligence import ActionItemToggle, EmailAnalysisResponse
from app.services import email_intelligence

router = APIRouter(
    prefix="/api/v1/intelligence",
    tags=["Email Intelligence"],
)


@router.post(
    "/emails/{email_id}/analyze",
    response_model=EmailAnalysisResponse,
)
def analyze_one_email(
    email_id: int,
    db: Session = Depends(get_db),
):
    result = email_intelligence.analyze_email(db, email_id)
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Email not found",
        )
    return result


@router.get(
    "/emails/{email_id}",
    response_model=EmailAnalysisResponse,
)
def get_analysis(
    email_id: int,
    db: Session = Depends(get_db),
):
    result = email_intelligence.get_email_analysis(db, email_id)
    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Analysis not found",
        )
    return result


@router.patch(
    "/emails/{email_id}/action-items/{item_index}",
    response_model=EmailAnalysisResponse,
)
def toggle_action_item(
    email_id: int,
    item_index: int,
    payload: ActionItemToggle,
    db: Session = Depends(get_db),
):
    try:
        result = email_intelligence.toggle_action_item(
            db, email_id, item_index, payload.done
        )
    except IndexError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    if result is None:
        raise HTTPException(status_code=404, detail="Analysis not found")
    return result


@router.post(
    "/analyze-pending",
    response_model=list[EmailAnalysisResponse],
)
def analyze_pending(
    limit: int = Query(default=50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    return email_intelligence.analyze_pending_emails(db, limit)
