"""Tests for provider calls and retry behavior."""

import pytest

from src.pipeline.models import Question
from src.pipeline.providers import FakeLLMProvider
from src.pipeline.service import PipelineService
from src.pipeline.settings import Settings


def make_settings() -> Settings:
    return Settings(
        use_fake_llm=True,
        openai_model="test-model",
        max_retries=3,
        retry_base_seconds=0,
        batch_size=5,
    )


@pytest.mark.asyncio
async def test_ask_llm_calls_fake_once() -> None:
    provider = FakeLLMProvider(delay_seconds=0)
    service = PipelineService(provider=provider, settings=make_settings())

    answer = await service.ask(Question(text="What is RAG?"))

    assert provider.call_count == 1
    assert "retrieval-augmented generation" in answer.text.lower()
    assert answer.retries == 0


@pytest.mark.asyncio
async def test_retry_three_times_on_failure() -> None:
    class AlwaysFailProvider:
        def __init__(self) -> None:
            self.call_count = 0

        async def generate(self, question: str) -> tuple[str, float]:
            self.call_count += 1
            raise RuntimeError("simulated provider failure")

    provider = AlwaysFailProvider()
    service = PipelineService(provider=provider, settings=make_settings())

    with pytest.raises(RuntimeError, match="simulated provider failure"):
        await service.ask(Question(text="Trigger retry"))

    assert provider.call_count == 3

