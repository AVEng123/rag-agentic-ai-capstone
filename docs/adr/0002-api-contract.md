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

## Week 4: versioning and cost budget
Every public answer carries `schema_version`; the current response shape is `v1`.
Adding optional fields with defaults, adding independent endpoints, and swapping internal
models are additive changes and do not require a version bump. Removing or renaming
fields or changing their types is breaking and requires `v2`, served in parallel with
`v1` for at least two weeks. Clients may request a version using a header or query
parameter once version negotiation is implemented; until then, only `v1` is served.
When negotiation is available, the default is the oldest supported version.
The capstone targets average model cost at or below USD 0.01 per answer.
Week 4 added optional fields without removing the Week 3 `content`, `cost_usd`,
and `retries` contract.
