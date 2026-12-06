"""Public HTTP models, intentionally separate from pipeline models."""

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    question: str = Field(min_length=1, max_length=4000)


class AskResponse(BaseModel):
    content: str
    cost_usd: float
    retries: int
