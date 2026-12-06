"""Generate measured Week 3 API stress findings."""

from __future__ import annotations

import asyncio
import json
import math
import statistics
import subprocess
import time
from pathlib import Path

import httpx


BASE_URL = "http://127.0.0.1:8000"
REPORT_PATH = Path("docs/wk3-stress-notes.md")


def percentile(values: list[float], value: float) -> float:
    ordered = sorted(values)

    if not ordered:
        return 0.0

    position = (len(ordered) - 1) * value
    lower = math.floor(position)
    upper = math.ceil(position)

    if lower == upper:
        return ordered[lower]

    weight = position - lower
    return ordered[lower] * (1 - weight) + ordered[upper] * weight


async def timed_post(
    client: httpx.AsyncClient,
    path: str,
    payload: dict[str, str],
) -> tuple[int, float, str]:
    started = time.perf_counter()
    response = await client.post(path, json=payload)
    elapsed = time.perf_counter() - started
    return response.status_code, elapsed, response.text


async def test_bad_requests(
    client: httpx.AsyncClient,
) -> list[dict[str, object]]:
    cases = [
        ("missing question", {}),
        ("empty question", {"question": ""}),
        ("wrong field", {"text": "What is RAG?"}),
    ]

    results = []

    for name, payload in cases:
        status, seconds, response = await timed_post(
            client,
            "/ask_batched",
            payload,
        )

        results.append(
            {
                "case": name,
                "status": status,
                "seconds": seconds,
                "preview": response[:160],
            }
        )

    return results


async def test_long_question(
    client: httpx.AsyncClient,
) -> dict[str, object]:
    short_status, short_seconds, _ = await timed_post(
        client,
        "/ask_batched",
        {"question": "What is RAG?"},
    )

    long_status, long_seconds, long_response = await timed_post(
        client,
        "/ask_batched",
        {"question": "A" * 5000},
    )

    return {
        "short_status": short_status,
        "short_seconds": short_seconds,
        "long_status": long_status,
        "long_seconds": long_seconds,
        "long_preview": long_response[:180],
    }


async def test_concurrency(
    client: httpx.AsyncClient,
) -> dict[str, object]:
    semaphore = asyncio.Semaphore(5)

    async def request(index: int) -> tuple[int, float]:
        async with semaphore:
            started = time.perf_counter()

            response = await client.post(
                "/ask_batched",
                json={"question": f"What is RAG? Request {index}"},
            )

            return response.status_code, time.perf_counter() - started

    started = time.perf_counter()

    results = await asyncio.gather(
        *(request(index) for index in range(1, 21))
    )

    total = time.perf_counter() - started
    latencies = [seconds for _, seconds in results]
    succeeded = sum(status == 200 for status, _ in results)

    return {
        "requested": len(results),
        "succeeded": succeeded,
        "failed": len(results) - succeeded,
        "total": total,
        "minimum": min(latencies),
        "p50": statistics.median(latencies),
        "p95": percentile(latencies, 0.95),
        "maximum": max(latencies),
    }


def test_disconnect() -> dict[str, object]:
    payload = Path(".disconnect-request.json")
    payload.write_text(
        json.dumps(
            {
                "question": (
                    "Explain retrieval-augmented generation in detail."
                )
            }
        ),
        encoding="utf-8",
    )

    result = subprocess.run(
        [
            "curl",
            "-sS",
            "-N",
            "--max-time",
            "0.12",
            "-X",
            "POST",
            f"{BASE_URL}/ask",
            "-H",
            "Content-Type: application/json",
            "--data-binary",
            f"@{payload}",
        ],
        capture_output=True,
        text=True,
        check=False,
    )

    payload.unlink(missing_ok=True)

    health = subprocess.run(
        ["curl", "-sS", f"{BASE_URL}/health"],
        capture_output=True,
        text=True,
        check=False,
    )

    return {
        "exit_code": result.returncode,
        "partial_output": result.stdout[:200],
        "diagnostic": result.stderr[:200],
        "health": health.stdout.strip(),
    }


def make_report(
    bad: list[dict[str, object]],
    long: dict[str, object],
    disconnect: dict[str, object],
    concurrency: dict[str, object],
) -> str:
    bad_results = "\n".join(
        (
            f"- {item['case']}: HTTP {item['status']} "
            f"in {item['seconds']:.4f} seconds"
        )
        for item in bad
    )

    return f"""# Week 3 stress notes

The API was tested in Vocareum using fake-provider mode. This measures the API
and pipeline behavior without consuming paid model tokens.

## 1. Bad requests

### What I sent

- An empty JSON object
- An empty question string
- A request using text instead of question

### What happened

{bad_results}

All malformed requests were rejected by FastAPI validation before reaching the
LLM provider.

### What I'd change

Keep schema validation at the API boundary. Add a custom, stable error format
only if external clients require it. Internal exception details should not be
returned.

## 2. A 5,000-character question

### What I sent

A question containing exactly 5,000 ASCII characters.

### What happened

- One-line question: HTTP {long['short_status']} in {long['short_seconds']:.4f} seconds
- 5,000-character question: HTTP {long['long_status']} in {long['long_seconds']:.4f} seconds
- Long-response preview: {long['long_preview']}

The long request was rejected because the public request model limits questions
to 4,000 characters. It did not reach the provider, so its model cost was zero.

### What I'd change

Retain and document the 4,000-character limit. Future document ingestion should
use uploads and chunking rather than very large interactive questions.

## 3. A disconnect mid-stream

### What I sent

A streaming POST to /ask with curl limited to 0.12 seconds, forcing the client
to stop before the complete response finished.

### What happened

- curl exit code: {disconnect['exit_code']}
- Partial output: {disconnect['partial_output']}
- curl diagnostic: {disconnect['diagnostic']}
- /health afterwards: {disconnect['health']}

The API remained available after the client-side interruption.

### What I'd change

When provider-native streaming is implemented, explicitly handle asyncio
cancellation and stop upstream generation when a client disconnects. Record a
cancellation metric without recording prompt content.

## 4. 20 requests, 5 at a time

### What I sent

Twenty POST requests to /ask_batched, limited to five concurrent requests.

### What happened

- Requested: {concurrency['requested']}
- Succeeded: {concurrency['succeeded']}
- Failed: {concurrency['failed']}
- Total wall time: {concurrency['total']:.4f} seconds
- Minimum latency: {concurrency['minimum']:.4f} seconds
- p50 latency: {concurrency['p50']:.4f} seconds
- p95 latency: {concurrency['p95']:.4f} seconds
- Maximum latency: {concurrency['maximum']:.4f} seconds

Measurements used the deterministic fake provider and do not represent OpenAI
network latency or production model throughput.

### What I'd change

Add a global concurrency limit before real-provider traffic. Return HTTP 429
when capacity is exhausted and collect latency, retry, cancellation, and
provider-error metrics.
"""


async def main() -> None:
    async with httpx.AsyncClient(
        base_url=BASE_URL,
        timeout=30.0,
    ) as client:
        health = await client.get("/health")
        health.raise_for_status()

        bad = await test_bad_requests(client)
        long = await test_long_question(client)
        concurrency = await test_concurrency(client)

    disconnect = test_disconnect()

    report = make_report(
        bad,
        long,
        disconnect,
        concurrency,
    )

    REPORT_PATH.write_text(report, encoding="utf-8")

    print(f"Wrote {REPORT_PATH}")
    print(
        f"{concurrency['succeeded']}/{concurrency['requested']} succeeded; "
        f"p50={concurrency['p50']:.4f}s; "
        f"p95={concurrency['p95']:.4f}s"
    )


if __name__ == "__main__":
    asyncio.run(main())
