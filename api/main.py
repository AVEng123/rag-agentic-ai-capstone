"""FastAPI delivery layer, preserving Week 3 public routes."""
from __future__ import annotations
import asyncio
import json
from collections.abc import AsyncIterator
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from openai import AsyncOpenAI
from api.models import AskRequest, AskResponse
from src.pipeline import Question, ask_llm as pipeline_ask_llm
from src.pipeline.cost import cost_from_usage
from src.pipeline.settings import Settings
from src.pipeline.store import save_answer

app = FastAPI(title="RAG Capstone API", description="Async question-answering API with fake and OpenAI providers.", version="1.0.0")

TOOLS = [{"type": "function", "function": {
    "name": "answer_question", "description": "Answer the question; do not invent sources.",
    "parameters": {"type": "object", "properties": {
        "content": {"type": "string"},
        "confidence": {"type": "number", "minimum": 0, "maximum": 1},
        "sources": {"type": "array", "items": {"type": "string"}},
    }, "required": ["content", "confidence", "sources"]}
}}]

@app.get("/health")
async def health() -> dict[str, str]:
    settings = Settings.from_environment()
    return {"status": "ok", "provider": "fake" if settings.use_fake_llm else "openai"}

async def ask_llm(question: str) -> AskResponse:
    settings = Settings.from_environment()
    if settings.use_fake_llm:
        result = await pipeline_ask_llm(Question(text=question))
        answer = AskResponse(content=result.text, cost_usd=result.cost_usd, retries=result.retries)
        save_answer(question, answer.content, answer.cost_usd, "fake")
        return answer
    client = AsyncOpenAI()
    for attempt in range(settings.max_retries):
        try:
            response = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[{"role": "user", "content": question}],
                tools=TOOLS,
                tool_choice={"type": "function", "function": {"name": "answer_question"}},
            )
            calls = response.choices[0].message.tool_calls or []
            if not calls:
                raise ValueError("Model returned no answer_question tool call")
            args = json.loads(calls[0].function.arguments)
            answer = AskResponse(
                content=args["content"], confidence=args["confidence"], sources=args["sources"],
                cost_usd=cost_from_usage(settings.openai_model, response.usage),
                retries=attempt,
            )
            save_answer(question, answer.content, answer.cost_usd, settings.openai_model)
            return answer
        except Exception:
            if attempt + 1 == settings.max_retries:
                raise
            await asyncio.sleep(settings.retry_base_seconds * (2 ** attempt))
    raise RuntimeError("unreachable")

@app.post("/ask_batched", response_model=AskResponse)
async def ask_batched(request: AskRequest) -> AskResponse:
    return await ask_llm(request.question)

async def stream_answer(question_text: str) -> AsyncIterator[str]:
    settings = Settings.from_environment()
    if settings.use_fake_llm:
        result = await pipeline_ask_llm(Question(text=question_text))
        for word in result.text.split():
            yield f"{word} "
            await asyncio.sleep(0.02)
        save_answer(question_text, result.text, result.cost_usd, "fake")
        return
    client = AsyncOpenAI()
    stream = await client.chat.completions.create(
        model=settings.openai_model,
        messages=[{"role": "user", "content": question_text}],
        stream=True, stream_options={"include_usage": True},
    )
    parts: list[str] = []
    usage = None
    async for chunk in stream:
        if chunk.usage is not None:
            usage = chunk.usage
        if chunk.choices and chunk.choices[0].delta.content:
            text = chunk.choices[0].delta.content
            parts.append(text)
            yield text
    if usage is not None:
        save_answer(question_text, "".join(parts), cost_from_usage(settings.openai_model, usage), settings.openai_model)

@app.post("/ask")
async def ask(request: AskRequest) -> StreamingResponse:
    return StreamingResponse(stream_answer(request.question), media_type="text/plain")
