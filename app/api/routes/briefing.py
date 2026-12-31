from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.core.config import settings
from app.db.session import get_db
from app.models.entities import EmailMessage

router = APIRouter(prefix="/api/v1/briefing", tags=["Daily Briefing"])


def _why_it_matters(email: EmailMessage) -> str:
    analysis = email.analysis
    if not analysis:
        return "Not yet analyzed — run intelligence to classify priority and entities."

    entities = analysis.extracted_entities or {}
    if entities.get("injection_detected"):
        return "Security alert: contains untrusted instructions attempting prompt injection."

    amounts = entities.get("amounts") or []
    amount_note = f" Mentions {', '.join(amounts)}." if amounts else ""

    reasons = {
        "payment": f"Money on the line ({analysis.urgency} urgency).{amount_note}",
        "complaint": f"Client satisfaction at risk ({analysis.sentiment} sentiment).{amount_note}",
        "sales_inquiry": f"Revenue opportunity awaiting response.{amount_note}",
        "meeting_request": "Scheduling request that may block partner or client time.",
        "request": f"Direct request requiring follow-through.{amount_note}",
        "feedback": "Customer feedback — good for relationship tracking.",
        "notification": "Automated status update or promotional message.",
    }
    return reasons.get(analysis.intent, f"General correspondence ({analysis.urgency} urgency).")


def _next_step(email: EmailMessage) -> str:
    analysis = email.analysis
    if not analysis:
        return "Analyze email"
    items = analysis.action_items or []
    for item in items:
        if not item.get("done"):
            return item.get("text", "Review email")
    if analysis.requires_response:
        return "Draft and approve a reply"
    return "Mark as read or archive"


@router.get("/today")
def get_today_briefing(db: Session = Depends(get_db)):
    emails = list(
        db.scalars(
            select(EmailMessage)
            .options(joinedload(EmailMessage.analysis))
            .order_by(EmailMessage.received_at.desc())
        ).all()
    )

    urgent_items = []
    today_items = []
    later_items = []

    for email in emails:
        analysis = email.analysis
        urgency = analysis.urgency if analysis else "normal"
        injection = bool(
            analysis
            and (analysis.extracted_entities or {}).get("injection_detected")
        )
        entry = {
            "email_id": email.id,
            "sender": email.sender,
            "subject": email.subject,
            "is_read": email.is_read,
            "received_at": email.received_at.isoformat(),
            "intent": analysis.intent if analysis else "unanalyzed",
            "category": analysis.category if analysis else "general_communication",
            "urgency": urgency,
            "sentiment": analysis.sentiment if analysis else "neutral",
            "requires_response": analysis.requires_response if analysis else False,
            "injection_detected": injection,
            "why": _why_it_matters(email),
            "next_step": _next_step(email),
        }

        if urgency in {"critical", "high"} or injection:
            urgent_items.append(entry)
        elif urgency == "normal" or (analysis and analysis.requires_response and not email.is_read):
            today_items.append(entry)
        else:
            later_items.append(entry)

    return {
        "analysis_mode": "llm" if settings.USE_LLM_ANALYSIS else "rules",
        "counts": {
            "total": len(emails),
            "urgent": len(urgent_items),
            "today": len(today_items),
            "later": len(later_items),
            "unread": sum(1 for e in emails if not e.is_read),
        },
        "urgent": urgent_items,
        "today": today_items,
        "later": later_items,
    }
