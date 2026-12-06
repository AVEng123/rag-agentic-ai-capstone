"""Asynchronous pipeline orchestration, retry, and batching."""

from __future__ import annotations

import asyncio
from collections.abc import Sequence

from .models import Answer, Question
from .providers import FakeLLMProvider, LLMProvider, OpenAIProvider
from .settings import Settings


class PipelineService:
    """Coordinate provider calls without exposing provider details."""

    def __init__(self, provider: LLMProvider, settings: Settings) -> None:
        self.provider = provider
        self.settings = settings

    async def ask(self, question: Question) -> Answer:
        last_error: Exception | None = None

        for attempt in range(self.settings.max_retries):
            try:
                content, cost = await self.provider.generate(question.text)
                return Answer(
                    question=question.text,
                    text=content,
                    cost_usd=cost,
                    retries=attempt,
                )
            except Exception as error:
                last_error = error

                if attempt + 1 == self.settings.max_retries:
                    break

                delay = self.settings.retry_base_seconds * (2**attempt)
                await asyncio.sleep(delay)

        if last_error is None:
            raise RuntimeError("Pipeline failed without an exception")

        raise last_error

    async def ask_many(
        self,
        questions: Sequence[Question],
    ) -> list[Answer]:
        answers: list[Answer] = []

        for start in range(0, len(questions), self.settings.batch_size):
            batch = questions[start : start + self.settings.batch_size]
            answers.extend(await asyncio.gather(*(self.ask(item) for item in batch)))

        return answers


def build_service(settings: Settings | None = None) -> PipelineService:
    """Build the service selected by current environment settings."""

    resolved = settings or Settings.from_environment()

    if resolved.use_fake_llm:
        provider: LLMProvider = FakeLLMProvider()
    else:
        provider = OpenAIProvider(model=resolved.openai_model)

    return PipelineService(provider=provider, settings=resolved)


async def ask_llm(question: Question) -> Answer:
    """Lab-compatible single-question entry point."""

    return await build_service().ask(question)


async def ask_llm_with_retry(question: Question) -> Answer:
    """Compatibility entry point; PipelineService.ask already retries."""

    return await ask_llm(question)
