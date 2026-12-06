"""FastAPI delivery layer for the capstone pipeline."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from api.models import AskRequest, AskResponse
from src.pipeline import Question, ask_llm
from src.pipeline.settings import Settings


app = FastAPI(
    title="RAG Capstone API",
    description="Async question-answering API with fake and OpenAI providers.",
    version="1.0.0",
)


@app.get("/health")
async def health() -> dict[str, str]:
    settings = Settings.from_environment()
    provider = "fake" if settings.use_fake_llm else "openai"
    return {"status": "ok", "provider": provider}


@app.post("/ask_batched", response_model=AskResponse)
async def ask_batched(request: AskRequest) -> AskResponse:
    result = await ask_llm(Question(text=request.question))

    return AskResponse(
        content=result.text,
        cost_usd=result.cost_usd,
        retries=result.retries,
    )


async def stream_answer(question_text: str) -> AsyncIterator[str]:
    result = await ask_llm(Question(text=question_text))

    for word in result.text.split():
        yield f"{word} "
        await asyncio.sleep(0.02)


@app.post("/ask")
async def ask(request: AskRequest) -> StreamingResponse:
    return StreamingResponse(
        stream_answer(request.question),
        media_type="text/plain",
    )
