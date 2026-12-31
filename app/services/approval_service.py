from datetime import datetime, timezone
from typing import Any
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.entities import ApprovalRequest
from app.schemas.email import EmailCreate
from app.services import email_service


SENSITIVE_ACTIONS = {
    "send_email",
    "delete_email",
    "forward_email",
    "update_customer_record",
}


def requires_approval(action: str) -> bool:
    return action in SENSITIVE_ACTIONS


def request_approval(
    db: Session,
    action: str,
    arguments: dict[str, Any],
) -> ApprovalRequest:
    approval = ApprovalRequest(
        approval_id=str(uuid.uuid4()),
        action=action,
        arguments=arguments,
        status="pending",
    )
    db.add(approval)
    db.commit()
    db.refresh(approval)
    return approval


def get_approval(db: Session, approval_id: str) -> ApprovalRequest | None:
    return db.scalar(
        select(ApprovalRequest).where(ApprovalRequest.approval_id == approval_id)
    )


def list_approvals(
    db: Session,
    status: str | None = None,
) -> list[ApprovalRequest]:
    statement = select(ApprovalRequest).order_by(ApprovalRequest.created_at.desc())
    if status:
        statement = statement.where(ApprovalRequest.status == status)
    return list(db.scalars(statement).all())


def _execute_approved_action(
    db: Session,
    action: str,
    arguments: dict[str, Any],
) -> dict[str, Any]:
    if action == "send_email":
        email = email_service.send_email(
            db,
            EmailCreate(
                sender=arguments.get("sender", "owner@lagostrade.ng"),
                recipient=arguments["recipient"],
                subject=arguments["subject"],
                body=arguments["body"],
            ),
        )
        return {"email_id": email.id, "status": "sent"}

    if action == "delete_email":
        email_id = int(arguments["email_id"])
        deleted = email_service.delete_email(db, email_id)
        if deleted is None:
            return {"email_id": email_id, "status": "not_found"}
        return {"email_id": email_id, "status": "deleted"}

    return {"status": "approved", "action": action}


def decide_approval(
    db: Session,
    approval_id: str,
    decision: str,
    edited_arguments: dict[str, Any] | None = None,
) -> ApprovalRequest:
    if decision not in {"approved", "rejected"}:
        raise ValueError("Decision must be 'approved' or 'rejected'.")

    approval = get_approval(db, approval_id)
    if approval is None:
        raise ValueError("Approval request not found.")
    if approval.status != "pending":
        raise ValueError("Approval request has already been decided.")

    if edited_arguments is not None:
        approval.arguments = {**approval.arguments, **edited_arguments}

    approval.status = decision
    approval.decided_at = datetime.now(timezone.utc)

    if decision == "approved":
        approval.result = _execute_approved_action(
            db, approval.action, approval.arguments
        )

    db.add(approval)
    db.commit()
    db.refresh(approval)
    return approval
