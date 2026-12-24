from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.email import EmailCreate, EmailResponse
from app.services import email_service


router = APIRouter(
    prefix="/api/v1",
    tags=["Email Management"]
)


@router.post("/send", response_model=EmailResponse)
def send_email(
    data: EmailCreate,
    db: Session = Depends(get_db)
):
    return email_service.send_email(db, data)


@router.get("/emails", response_model=list[EmailResponse])
def list_emails(db: Session = Depends(get_db)):
    return email_service.get_all_emails(db)


@router.get("/emails/unread", response_model=list[EmailResponse])
def unread_emails(db: Session = Depends(get_db)):
    return email_service.get_unread_emails(db)


@router.get("/emails/search", response_model=list[EmailResponse])
def search_emails(
    q: str = Query(min_length=1),
    db: Session = Depends(get_db)
):
    return email_service.search_emails(db, q)


@router.get("/emails/filter", response_model=list[EmailResponse])
def filter_emails(
    recipient: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None,
    db: Session = Depends(get_db)
):
    return email_service.filter_emails(
        db, recipient, start_date, end_date
    )


@router.get("/emails/{email_id}", response_model=EmailResponse)
def retrieve_email(
    email_id: int,
    db: Session = Depends(get_db)
):
    email = email_service.get_email(db, email_id)

    if not email:
        raise HTTPException(404, "Email not found")

    return email


@router.patch("/emails/{email_id}/read")
def mark_read(
    email_id: int,
    db: Session = Depends(get_db)
):
    email = email_service.mark_as_read(db, email_id)

    if not email:
        raise HTTPException(404, "Email not found")

    return {"message": "Email marked as read"}


@router.patch("/emails/{email_id}/unread")
def mark_unread(
    email_id: int,
    db: Session = Depends(get_db)
):
    email = email_service.mark_as_unread(db, email_id)

    if not email:
        raise HTTPException(404, "Email not found")

    return {"message": "Email marked as unread"}


@router.delete("/emails/{email_id}")
def delete_email(
    email_id: int,
    db: Session = Depends(get_db)
):
    email = email_service.delete_email(db, email_id)

    if not email:
        raise HTTPException(404, "Email not found")

    return {"message": "Email deleted successfully"}
