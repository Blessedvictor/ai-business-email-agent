from sqlalchemy import select, or_
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.entities import EmailMessage
from app.schemas.email import EmailCreate


def send_email(db: Session, data: EmailCreate):

    email = EmailMessage(
        sender=data.sender,
        recipient=data.recipient,
        subject=data.subject,
        body=data.body,
        direction="outbound",
        is_read=True
    )

    db.add(email)
    db.commit()
    db.refresh(email)

    return email


def get_all_emails(db: Session):

    statement = select(EmailMessage).order_by(
        EmailMessage.received_at.desc()
    )

    return db.scalars(statement).all()


def get_unread_emails(db: Session):

    statement = select(EmailMessage).where(
        EmailMessage.is_read.is_(False)
    )

    return db.scalars(statement).all()


def get_email(db: Session, email_id: int):

    return db.get(EmailMessage, email_id)


def search_emails(db: Session, query: str):

    term = f"%{query}%"

    statement = select(EmailMessage).where(
        or_(
            EmailMessage.subject.ilike(term),
            EmailMessage.body.ilike(term),
            EmailMessage.sender.ilike(term),
            EmailMessage.recipient.ilike(term)
        )
    )

    return db.scalars(statement).all()


def filter_emails(
    db: Session,
    recipient: str | None = None,
    start_date: datetime | None = None,
    end_date: datetime | None = None
):

    statement = select(EmailMessage)

    if recipient:
        statement = statement.where(
            EmailMessage.recipient == recipient
        )

    if start_date:
        statement = statement.where(
            EmailMessage.received_at >= start_date
        )

    if end_date:
        statement = statement.where(
            EmailMessage.received_at <= end_date
        )

    return db.scalars(statement).all()


def mark_as_read(db: Session, email_id: int):

    email = get_email(db, email_id)

    if email:
        email.is_read = True
        db.commit()
        db.refresh(email)

    return email


def mark_as_unread(db: Session, email_id: int):

    email = get_email(db, email_id)

    if email:
        email.is_read = False
        db.commit()
        db.refresh(email)

    return email


def delete_email(db: Session, email_id: int):

    email = get_email(db, email_id)

    if email:
        db.delete(email)
        db.commit()

    return email
