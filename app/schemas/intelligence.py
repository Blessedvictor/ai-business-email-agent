from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class EmailAnalysisPayload(BaseModel):
    intent: str
    sentiment: Literal[
        "positive", "negative", "neutral", "mixed"
    ]
    urgency: Literal[
        "low", "normal", "high", "critical"
    ]
    requires_response: bool
    confidence: float = Field(ge=0, le=1)
    summary: str
    key_points: list[str] = Field(default_factory=list)
    extracted_entities: dict[str, Any] = Field(
        default_factory=dict
    )


class EmailAnalysisResponse(BaseModel):
    id: int
    email_id: int
    intent: str
    sentiment: str
    urgency: str
    requires_response: bool
    confidence: float
    summary: str
    key_points: list[str]
    extracted_entities: dict[str, Any]
    analyzed_at: Any

    model_config = ConfigDict(from_attributes=True)
