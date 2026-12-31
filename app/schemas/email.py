from datetime import datetime
from pydantic import BaseModel, ConfigDict

from app.schemas.intelligence import EmailAnalysisResponse


class EmailCreate(BaseModel):
    sender: str
    recipient: str
    subject: str
    body: str
    approval_id: str | None = None


class EmailResponse(BaseModel):
    id: int
    sender: str
    recipient: str
    subject: str
    body: str
    direction: str
    is_read: bool
    received_at: datetime
    conversation_id: int | None = None
    contact_id: int | None = None
    analysis: EmailAnalysisResponse | None = None

    model_config = ConfigDict(from_attributes=True)
