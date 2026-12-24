from datetime import datetime
from pydantic import BaseModel, ConfigDict


class EmailCreate(BaseModel):
    sender: str
    recipient: str
    subject: str
    body: str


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

    model_config = ConfigDict(from_attributes=True)
