from typing import Literal
from pydantic import BaseModel, Field


class EmailIntelligence(BaseModel):
    intent: Literal[
        "customer_enquiry",
        "complaint",
        "sales",
        "payment",
        "meeting",
        "support",
        "follow_up",
        "general"
    ]

    category: str

    priority: Literal[
        "low",
        "normal",
        "high",
        "urgent"
    ]

    sentiment: Literal[
        "positive",
        "negative",
        "neutral",
        "mixed"
    ]

    summary: str

    entities: dict[str, list[str]] = Field(
        default_factory=dict
    )

    action_items: list[str] = Field(
        default_factory=list
    )

    confidence: float = Field(
        ge=0.0,
        le=1.0
    )
