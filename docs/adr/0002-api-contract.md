# ADR 0002: Public API Contract

## Status

Accepted

## Context

The Week 2 pipeline uses internal models with a text field. External clients
need a stable HTTP contract that can evolve independently of pipeline internals.

## Decision

The public API uses question for requests and content for responses.

Endpoints:

- GET /health
- POST /ask_batched
- POST /ask

The API translates public models into internal pipeline models. The streaming
endpoint initially streams a completed response word by word. A future
provider-native stream can replace the source without changing the route.

## Consequences

- Internal pipeline models can evolve without breaking clients.
- Validation errors use FastAPI's standard HTTP 422 response.
- Fake mode enables local and automated testing without an API key.
- Real provider calls require an externally supplied OPENAI_API_KEY.
