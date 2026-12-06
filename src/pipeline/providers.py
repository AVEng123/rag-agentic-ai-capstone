"""LLM provider boundary and implementations."""

from __future__ import annotations

import asyncio
from typing import Protocol

from openai import AsyncOpenAI


class LLMProvider(Protocol):
    """Interface implemented by fake and real providers."""

    async def generate(self, question: str) -> tuple[str, float]:
        """Return response text and estimated cost in US dollars."""


class FakeLLMProvider:
    """Deterministic provider for local development and tests."""

    def __init__(self, *, delay_seconds: float = 0.01) -> None:
        self.delay_seconds = delay_seconds
        self.call_count = 0

    async def generate(self, question: str) -> tuple[str, float]:
        self.call_count += 1
        await asyncio.sleep(self.delay_seconds)

        response = (
            "RAG stands for retrieval-augmented generation. "
            "It retrieves relevant information before generating an answer, "
            f"which helps ground the response to the question: {question}"
        )
        return response, 0.0


class OpenAIProvider:
    """OpenAI-backed provider used only when explicitly selected."""

    def __init__(self, *, model: str) -> None:
        self.model = model
        self.client = AsyncOpenAI()

    async def generate(self, question: str) -> tuple[str, float]:
        response = await self.client.chat.completions.create(
            model=self.model,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are a concise technical documentation assistant. "
                        "State uncertainty instead of inventing facts."
                    ),
                },
                {"role": "user", "content": question},
            ],
        )

        content = response.choices[0].message.content or ""
        return content, 0.0
