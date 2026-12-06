# Week 3 participant exercise

## What was implemented

- A FastAPI application with health, non-streaming, and streaming endpoints
- Separate public API and internal pipeline models
- A deterministic fake LLM provider
- Retry behavior with configurable attempts and exponential backoff
- A Streamlit interface
- API and pipeline tests
- A repeatable stress-test utility

## API endpoints

- GET /health
- POST /ask_batched
- POST /ask

## Automated test results

The following four tests passed in Vocareum:

1. Missing-question requests return an HTTP 422 validation response.
2. The health endpoint returns an OK status.
3. A successful pipeline request calls the fake provider once.
4. A failing provider is attempted three times.

## Stress exercise

The stress exercise covered:

- Missing and malformed request payloads
- An empty question
- A 5,000-character question
- A client disconnect during streaming
- Twenty requests with a concurrency limit of five

## Measured concurrency results

- Requests: 20
- Concurrency limit: 5
- Successful requests: 20
- Failed requests: 0
- Median latency, p50: 0.0145 seconds
- p95 latency: 0.0208 seconds

The measurements used the fake provider. They represent local API and pipeline
behavior in Vocareum, not OpenAI network latency or production model throughput.

## Evidence

Detailed observations and dynamically measured values are recorded in:

docs/wk3-stress-notes.md

## Design differences from the reference repository

- Provider implementations are separated from pipeline orchestration.
- Internal and public API models are stored in separate modules.
- Provider selection occurs at runtime rather than module import time.
- TLS certificate verification is not disabled by default.
- Automated tests use fake mode and do not require a real API key.
