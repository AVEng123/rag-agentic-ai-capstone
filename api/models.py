"""Public HTTP models, independent of internal pipeline models."""
from pydantic import BaseModel, Field

class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)

class AskResponse(BaseModel):
    content: str
    cost_usd: float
    retries: int
    confidence: float = Field(default=0.5, ge=0, le=1)
    sources: list[str] = Field(default_factory=list)
    schema_version: str = "v1"
