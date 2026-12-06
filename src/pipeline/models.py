"""Validated internal models for the LLM pipeline."""

from pydantic import BaseModel, Field


class Question(BaseModel):
    """Question used inside the pipeline."""

    text: str = Field(min_length=1, max_length=4000)


class Answer(BaseModel):
    """Answer returned by the pipeline."""

    question: str
    text: str
    cost_usd: float = Field(default=0.0, ge=0.0)
    retries: int = Field(default=0, ge=0)
