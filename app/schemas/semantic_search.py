from pydantic import BaseModel

from app.schemas.email import EmailResponse


class SemanticSearchHit(BaseModel):
    email: EmailResponse
    # Lower cosine distance indicates greater similarity.
    distance: float


class SemanticSearchResponse(BaseModel):
    query: str
    count: int
    results: list[SemanticSearchHit]


class SemanticIndexResponse(BaseModel):
    status: str
    indexed: int
    vector_database_total: int
