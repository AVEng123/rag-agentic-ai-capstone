"""Exercise the real-provider API path without spending tokens."""
import json
from types import SimpleNamespace
from unittest.mock import AsyncMock
import pytest
from api import main
from src.pipeline.settings import Settings

@pytest.mark.asyncio
async def test_tool_call_real_path(monkeypatch):
    settings = Settings(use_fake_llm=False, openai_model="gpt-4o-mini", max_retries=3, retry_base_seconds=0, batch_size=5)
    monkeypatch.setattr(main.Settings, "from_environment", lambda: settings)
    response = SimpleNamespace(
        choices=[SimpleNamespace(message=SimpleNamespace(tool_calls=[SimpleNamespace(function=SimpleNamespace(arguments=json.dumps({"content":"Grounded answer", "confidence":0.9, "sources":["doc-1"]})))]))],
        usage=SimpleNamespace(prompt_tokens=1000, completion_tokens=500),
    )
    create = AsyncMock(return_value=response)
    monkeypatch.setattr(main, "AsyncOpenAI", lambda: SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create))))
    saved = []
    monkeypatch.setattr(main, "save_answer", lambda *args: saved.append(args))
    answer = await main.ask_llm("Test question")
    assert answer.content == "Grounded answer"
    assert answer.confidence == 0.9
    assert answer.sources == ["doc-1"]
    assert answer.cost_usd == 0.00045
    assert answer.retries == 0
    assert answer.schema_version == "v1"
    assert saved and saved[0][3] == "gpt-4o-mini"
    assert create.await_args.kwargs["tool_choice"]["function"]["name"] == "answer_question"

@pytest.mark.asyncio
async def test_real_stream_usage_and_persistence(monkeypatch):
    settings = Settings(use_fake_llm=False, openai_model="gpt-4o-mini", max_retries=3, retry_base_seconds=0, batch_size=5)
    monkeypatch.setattr(main.Settings, "from_environment", lambda: settings)
    async def chunks():
        yield SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content="Hello "))], usage=None)
        yield SimpleNamespace(choices=[SimpleNamespace(delta=SimpleNamespace(content="world"))], usage=None)
        yield SimpleNamespace(choices=[], usage=SimpleNamespace(prompt_tokens=1000, completion_tokens=500))
    create = AsyncMock(return_value=chunks())
    monkeypatch.setattr(main, "AsyncOpenAI", lambda: SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create))))
    saved = []
    monkeypatch.setattr(main, "save_answer", lambda *args: saved.append(args))
    result = [part async for part in main.stream_answer("Test stream")]
    assert result == ["Hello ", "world"]
    assert saved[0][1] == "Hello world"
    assert saved[0][2] == 0.00045
    assert create.await_args.kwargs["stream_options"] == {"include_usage": True}
