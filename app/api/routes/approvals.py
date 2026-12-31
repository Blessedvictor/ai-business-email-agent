from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.services import approval_service

router = APIRouter(prefix="/api/v1/approvals", tags=["Approvals"])


class ApprovalCreateRequest(BaseModel):
    action: Literal["send_email", "delete_email", "forward_email", "update_customer_record"]
    arguments: dict[str, Any]


class ApprovalDecisionRequest(BaseModel):
    decision: Literal["approved", "rejected"]
    edited_arguments: dict[str, Any] | None = None


class ApprovalResponse(BaseModel):
    id: int
    approval_id: str
    action: str
    arguments: dict[str, Any]
    status: str
    result: dict[str, Any] | None = None
    created_at: Any
    decided_at: Any | None = None

    model_config = ConfigDict(from_attributes=True)


@router.get("", response_model=list[ApprovalResponse])
def list_approvals(
    status: str | None = None,
    db: Session = Depends(get_db),
):
    return approval_service.list_approvals(db, status=status)


@router.post("/request", response_model=ApprovalResponse)
def request_approval(
    payload: ApprovalCreateRequest,
    db: Session = Depends(get_db),
):
    return approval_service.request_approval(db, payload.action, payload.arguments)


@router.post("/{approval_id}/decide", response_model=ApprovalResponse)
def decide_approval(
    approval_id: str,
    payload: ApprovalDecisionRequest,
    db: Session = Depends(get_db),
):
    try:
        return approval_service.decide_approval(
            db,
            approval_id=approval_id,
            decision=payload.decision,
            edited_arguments=payload.edited_arguments,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
